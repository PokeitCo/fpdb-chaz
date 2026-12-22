#!/usr/bin/env python
# -*- coding: utf-8 -*-
#
#    This program is free software; you can redistribute it and/or modify
#    it under the terms of the GNU General Public License as published by
#    the Free Software Foundation; either version 2 of the License, or
#    (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
#    GNU General Public License for more details.
#
#    You should have received a copy of the GNU General Public License
#    along with this program; if not, write to the Free Software
#    Foundation, Inc., 59 Temple Place, Suite 330, Boston, MA 02111-1307 USA
########################################################################

"""Hands that a tracker or converter wrote for a forum, rewritten in the PokerStars layout.

Only for text pasted into the hand converter on pokeit.co: convert/hand.php puts FORUM (see
GeneratedIds) on the first line, and without that line nothing here runs. PokerStarsToFpdb
passes such a file to toStars(), and then reads the result like any other.

The layouts differ in how they list the players; the rest is alike enough for the same code:

  DriveHUD                    UTG_1 ($118534) [VPIP: 24.5% | ...]     HERO Raises To $6, BB Folds
  Upswing, CardsChat, Pokeit  davidlove20 (CO): $5.11  (102 bb)       2 players fold, davidlove20 (CO) bets $1.14
  Hold'em Manager and others  CO: €13.49 (27 bb)                      3 folds, BTN raises to €0.25
  Live Squeezer               BU (hero): 90 (45 bb)                   BB calls
  PokerCopilot, SharkScope    UTG+1 - UTG+1 (T5,371)                  5 folds, Hero raises to T100
  weaktight                   BTN mistake (€9.74)                     1 fold, JoeMitolo raises to €0.15

None of them has a hand number, and most leave something else out: who folded, the small
blind, the ante, the winner. What is missing is worked out by playing the hand. The hand is
only accepted when that agrees with everything the text does say: who acts next, what a call
costs, the pot on each street and what the winner got. Nothing is filled in by guessing.
"""

import re
from decimal import Decimal
from itertools import combinations
import datetime
import GeneratedIds

D0 = Decimal(0)

class NotRead(Exception):
    def __init__(self, why, gap=None):
        Exception.__init__(self, why)
        self.gap = gap      # an amount the text has and the replay doesn't, which can be the ante

# ---------------------------------------------------------------- pieces of text

CUR   = u'[$\u20ac\xa3\u20ae\xa5\u20b9\xa7]'
AMT   = u'(?:' + CUR + u' ?|[Tt](?=\\d))?\\d(?:[\\d.,\u2019\']*\\d)?'
POS   = u'(?:(?:UTG|EP|MP|LP|LJ|HJ|CO|BTN|BU|Button|Dealer|SB|BB)(?:[ ]?[+_]?[ ]?\\d)?|\\+\\d)'
SUIT  = {u'\u2663': 'c', u'\u2666': 'd', u'\u2665': 'h', u'\u2660': 's',
         u'\u2667': 'c', u'\u2662': 'd', u'\u2661': 'h', u'\u2664': 's'}
RANKS = '23456789TJQKA'
BASES = {'SB': 0, 'BB': 1, 'UTG': 2, 'EP': 3, 'MP': 4, 'LJ': 5, 'LP': 6, 'HJ': 6, 'CO': 7, 'BTN': 8}
CARD  = u'(?:[2-9TJQKA][cdhs])'

re_Code     = re.compile(u'\\[/?(?:b|i|u|s|color|url|size|spoiler|spoil|img|quote|font|code|pre|center|h|hr|list)\\b[^\\]\\n]*\\]|</?(?:b|i|u|font|span|br|p|strong|em)\\b[^>\\n]*>', re.I)
re_SuitCode = re.compile(u':(club|diamond|heart|spade)s?:', re.I)
re_CardCode = re.compile(u':(10|[2-9TJQKAtjqka])([cdhsCDHS]):?(?![a-z])')
re_Ten      = re.compile(u'(?<![\\d.,])10(?= ?[cdhs](?![a-z]))')
re_CardGap  = re.compile(u'(?<![A-Za-z0-9])([2-9TJQKA]) ([cdhs])(?![A-Za-z])')
re_Cards    = re.compile(u'(?<![A-Za-z0-9])' + CARD + u'(?:[ ,]*' + CARD + u')*(?![A-Za-z0-9])')

def clean(text):
    """The text without its forum markup, with cards written as 'Ah Td'"""
    text = text.replace('\r\n', '\n').replace(u'\xa0', u' ').replace(u'\ufeff', u'')
    text = re.sub(u'[\ufe0e\ufe0f\u200b-\u200f]', u'', text)
    text = re_Code.sub(u'', text)
    text = re.sub(u'\\*\\*', u'', text)
    # the suit dividers our own converter puts between hands
    text = re.sub(u'(?m)^[ \\t]*(?::\\w+:|[\u2660\u2663\u2665\u2666])(?:[ \\t]*(?::\\w+:|[\u2660\u2663\u2665\u2666])){3}[ \\t]*$', DIVIDER, text)
    text = re_SuitCode.sub(lambda m: m.group(1)[0].lower(), text)
    for sign in SUIT:
        text = text.replace(sign, SUIT[sign])
    text = re_CardCode.sub(lambda m: u' ' + m.group(1).upper() + m.group(2).lower() + u' ', text)
    text = re_Ten.sub(u'T', text)
    text = re_CardGap.sub(u'\\1\\2', text)
    text = re.sub(u'\\[((?: *' + CARD + u' *,?)+)\\]', u' \\1 ', text)
    lines = [re.sub(u'[ \\t]+', u' ', line).strip() for line in text.split(u'\n')]
    return u'\n'.join([line for line in lines if line])

DIVIDER = u'-- next hand --'

def cards(text):
    """Every card in the text, in order"""
    found = []
    for m in re_Cards.finditer(text):
        found += re.findall(CARD, m.group())
    return found

def money(text):
    """(amount, currency sign) of '€1,234.50', '0,05' or 'T5’371'"""
    sign = re.match(CUR, text)
    text = re.sub(u'^\\D+', u'', text)
    if re.match(u"^\\d{1,3}([,\u2019']\\d{3})+(\\.\\d+)?$", text):
        text = re.sub(u"[,\u2019']", u'', text)
    elif re.match(u'^[1-9]\\d{0,2}(\\.\\d{3})+(,\\d+)?$', text):
        text = text.replace(u'.', u'').replace(u',', u'.')
    elif re.match(u'^\\d+,\\d{1,2}$', text):
        text = text.replace(u',', u'.')
    elif not re.match(u'^\\d+(\\.\\d+)?$', text):
        raise NotRead('amount: %s' % text)
    return Decimal(text), (sign.group() if sign else u'')

def position(text):
    """'BU' -> 'BTN', 'UTG_1' and 'UTG +1' -> 'UTG+1'"""
    if text[0] == '+':
        text = 'UTG' + text
    m = re.match(u'^([A-Za-z]+?)[ ]?[+_]?[ ]?(\\d)?$', text.strip())
    base = {'BU': 'BTN', 'BUTTON': 'BTN', 'DEALER': 'BTN'}.get(m.group(1).upper(), m.group(1).upper())
    return base + ('+' + m.group(2) if m.group(2) else '')

def rank(pos):
    base, plus, number = pos.partition('+')
    return 10 * BASES[base] + int(number or 0)

# ---------------------------------------------------------------- the lines of a hand

UNIT = u'(?P<BBS> ?BBs?\\b)?'
re_Players = [re.compile(p, re.I) for p in (
    u'^(?P<NAME>.+?) \\((?P<POS>' + POS + u')\\): (?P<AMT>' + AMT + u')' + UNIT + u'(?:$|[ ,])',
    u'^(?P<POS>' + POS + u')(?P<HERO> ?\\((?:hero|you)\\))? ?: (?P<AMT>' + AMT + u')' + UNIT + u'(?:$|[ ,(])',
    u'^(?P<POS>' + POS + u'): (?P<NAME>[^()]{1,30}?) \\((?P<AMT>' + AMT + u')' + UNIT + u'\\)$',
    u'^(?P<POS>' + POS + u') - (?P<NAME>.+?) \\((?P<AMT>' + AMT + u')' + UNIT + u'\\)$',
    u'^(?:(?P<POS>' + POS + u')|(?P<HERO>HERO))(?: (?!\\()(?P<NAME>[^()]{1,30}?))? \\((?P<AMT>' + AMT + u')' + UNIT + u'\\)(?: ?\\[VPIP.*)?$',
)]
re_PlayerLine = re.compile(u'|'.join(re.sub(u'\\?P<\\w+>', u'?:', p.pattern) for p in re_Players), re.I | re.M)

# 'Pre-Flop: ($0.07)', 'Flop ($5.40) ', 'Turn: 3h ($0.73, 2 players - Hero: $9.13)', 'Flop : (12 BB, 3 players)'
re_Street  = re.compile(u'^(?P<NAME>Pre-? ?Flop|Flop|Turn|River) ?(?P<POT1>\\([^)]*\\))? ?:? ?(?P<REST>.*)$', re.I)
re_Dealt   = re.compile(u'^Dealt to Hero: (?P<CARDS>.*)$', re.I)
re_End     = re.compile(u'^(?:Show ?down|Total pot|Final pot|Results?|Summary)\\b', re.I)
re_Pot     = re.compile(u'^(?:pot:? ?)?(?P<AMT>' + AMT + u')' + UNIT, re.I)
re_Hero    = re.compile(u'^(?:Hero(?: \\((?P<NAME>.+?)\\))?|(?P<NAME2>\\S+)) (?:is (?P<POS>' + POS + u')(?: with|$)|has) ?(?P<CARDS>(?:' + CARD + u'[ ,]*)*)', re.I)

re_Posts   = re.compile(u'^(?P<NAME>.+?) posts? (?P<WHAT>SB|BB|the small blind|the big blind|small blind|big blind|antes?)(?: of)?:? (?P<AMT>' + AMT + u')' + UNIT + u'$', re.I)
re_Folds   = re.compile(u'^(?:(?P<N>\\d+) (?:players? )?)?folds?$', re.I)
re_Action  = re.compile(u'^(?P<NAME>.+?) (?P<VERB>folds?|checks?|calls?|limps?|bets?|raises?|\\d-bets?|goes all-? ?in)(?P<TO> to| for)?'
                        u'(?: (?P<AMT>' + AMT + u')' + UNIT + u')?(?: to (?P<AMT2>' + AMT + u')(?: ?BBs?\\b)?)?'
                        u'(?P<ALLIN>,? ?(?:and is )?\\(?all-? ?in\\)?)?\\.?$', re.I)
re_Wins    = re.compile(u'^(?P<NAME>.+?):? (?:wins?|won|collects|collected):? ?\\(?(?P<AMT>' + AMT + u')?' + UNIT, re.I)
re_Shows   = re.compile(u'^(?P<NAME>.+?):? (?P<VERB>shows?|showed|mucks?|mucked):? \\[?(?P<CARDS>(?:' + CARD + u'[ ,]*)+)', re.I)
# 'PKParKz (BU): $0 (-$5) [Ac Tc]' under Showdown: what each player ended with
re_Net     = re.compile(u'^(?P<NAME>.+? \\(' + POS + u'\\)): (?P<AMT>' + AMT + u') \\(?(?P<SIGN>[-+])(?P<NET>' + AMT + u')\\)?(?: (?P<CARDS>(?:' + CARD + u'[ ,]*)+))?', re.I)
# What our own forum text says about a big blind who wins without acting
re_Flavor  = re.compile(u' (?:has died of dysentery|sips a martini|snaps into a Slim Jim|tips the cocktail waitress|takes a walk|mashes the A button|reticulates splines'
                        u'|ponders the ending to Inception|sips coffee from a glass|thinks about how thinking about an itch makes you have to itch)$')
re_Again   = re.compile(u'^(?:(?P<NTH>First|Second|Third) (?P<NAME>Flop|Turn|River)|(?P<NAME2>Flop|Turn|River) ?#(?P<N>\\d))[ :]*(?:\\([^)]*\\))?:? ?(?P<CARDS>.*)$', re.I)
re_Rake    = re.compile(u'Rake:? (?P<AMT>' + AMT + u')', re.I)
re_Total   = re.compile(u'^(?:Total|Final) pot:? (?P<AMT>' + AMT + u')' + UNIT, re.I)
re_Skip    = re.compile(u'^(?:Hero SPR on|\\(?Equity|\\(Pre|Uncalled bet|Players agreed to run it (?:2 times|twice)|Blinds:|Stacks?:|-+ ?next hand|\\(?Rem\\. Stack|Hand (?:converted|delivered)|Replay this)', re.I)

re_Blinds  = re.compile(u'(?<![\\d.,/])(?P<SB>' + AMT + u') ?/ ?(?P<BB>' + AMT + u')(?![\\d/])')
re_BigOnly = re.compile(u'(?P<BB>\\d[\\d.,]*) ?\\(BB\\)|\\((?P<BB2>\\d[\\d.,]*) ?BB\\)')
re_Ante    = re.compile(u'(?P<AMT>' + AMT + u') ante\\b|ante:? (?:of )?(?P<AMT2>' + AMT + u')', re.I)
re_BuyIn   = re.compile(u'(?P<CUR>' + CUR + u')?(?P<BIAMT>\\d[\\d.,]*) ?\\+ ?' + CUR + u'?(?P<BIRAKE>\\d[\\d.,]*)(?: ?\\+ ?' + CUR + u'?(?P<EXTRA>\\d[\\d.,]*))?')

# (site in the text, name and id in the Sites table)
SITES = [(u'PokerStars|Poker Stars', 'PokerStars', 2), (u'GG ?Poker|GG Network|Natural8', 'GGPoker', 27), (u'iPoker', 'iPoker', 14),
         (u'Winamax', 'Winamax', 15), (u'888 ?poker|PacificPoker', 'PacificPoker', 10), (u'Party ?Poker', 'PartyPoker', 9),
         (u'Winning ?Poker|Americas ?Cardroom|ACR', 'WinningPoker', 24), (u'Unibet', 'Unibet', 30), (u'CoinPoker', 'CoinPoker', 33),
         (u'Ignition|Bovada|Bodog', 'Bovada', 21), (u'Full ?Tilt', 'Full Tilt Poker', 1), (u'BetOnline|Chico', 'BetOnline', 19)]
SITE  = ('Forum', 39)
CODES = {u'$': 'USD', u'\u20ac': 'EUR', u'\xa3': 'GBP', u'\u20ae': 'USD', u'\xa5': 'CNY', u'\u20b9': 'INR'}

# For PokerStarsToFpdb: the names read() puts in the header, and what it knows the text by
NAMES    = u'|'.join([u'Pokeit/' + re.sub(u' ', u'\\\\s', site[-2]) for site in SITES + [SITE]])
IDENTIFY = u'Pokeit/[\\w ]+\\sHand\\s\\#\\d{16}:|' + re.escape(GeneratedIds.FORUM)
BY_NAME  = dict((u'Pokeit/' + site[-2], site[-2:]) for site in SITES + [SITE])

def split(text):
    """The hands in a paste, cleaned. A hand starts with the lines above its list of players"""
    lines = clean(text).split(u'\n')
    listed = [isPlayer(line) for line in lines]
    starts, before, seen = [], 0, True
    for i, line in enumerate(lines):
        if listed[i] and seen:
            first = i
            while first > before and not isOld(lines[first - 1]):
                first -= 1
            starts.append(first)
            seen = False
        if isPreflop(line):
            seen, before = True, i + 1
    return [u'\n'.join(lines[a:b]) for a, b in zip(starts, starts[1:] + [len(lines)])]

def isPlayer(line):
    return bool(re_PlayerLine.match(line) and not re_Net.match(line))

def isPreflop(line):
    m, part = re_Street.match(line), line.split(u', ')[0]
    return bool(re_Dealt.match(line) or (m and m.group('NAME')[:3].lower() == 'pre') or re_Folds.match(part)
                or re.match(u'^(?:' + POS + u'|HERO) (?:folds|calls|raises|limps)\\b', part, re.I))

def isOld(line):
    """Whether this line belongs to the hand above it"""
    return (line == DIVIDER or re_Street.match(line) or re_End.match(line) or re_Wins.match(line) or re_Shows.match(line) or re_Net.match(line)
            or line.startswith(u'(Equity') or re.search(u'\\b(?:folds?|checks|calls|bets|raises|mucks)\\b', line, re.I))

# ---------------------------------------------------------------- reading

class Player(object):
    def __init__(self, name, pos, stack):
        self.name, self.pos, self.stack = name, pos, stack

class Hand(object):
    """What the text of one hand says"""

    def __init__(self, text):
        self.lines = text.split(u'\n')
        self.players, self.hero, self.heroCards = [], None, []
        self.signs, self.units = set(), set()
        self.posted = {}
        self.second = {}        # the cards of the second run
        self.streets = []       # [name, pot or None, cards, [actions]]
        self.shown, self.wins, self.nets = {}, [], {}
        self.rake = self.total = None
        self.read()

    def amount(self, text, bbs):
        value, sign = money(text)
        if sign:
            self.signs.add(sign)
        self.units.add('bb' if bbs else 'money')
        return value * 100 if bbs else value

    def read(self):
        n = 0
        while n < len(self.lines) and not isPlayer(self.lines[n]):
            n += 1
        self.header = u'\n'.join(self.lines[:n])
        while n < len(self.lines) and not isPreflop(self.lines[n]):
            if not self.player(self.lines[n]):
                self.header += u'\n' + self.lines[n]
                for part in self.lines[n].split(u', '):
                    self.post(part)
            n += 1
        if len(self.players) < 2:
            raise NotRead('players not found')
        if n < len(self.lines) and not re_Street.match(self.lines[n]) and not re_Dealt.match(self.lines[n]):
            self.streets.append(['PREFLOP', None, [], []])
        ended = False
        for line in self.lines[n:]:
            if line == DIVIDER:
                break
            m, d = re_Street.match(line), re_Dealt.match(line)
            if d and not self.streets:
                self.heroCards = cards(d.group('CARDS'))
                self.streets.append(['PREFLOP', None, [], []])
            elif re_Again.match(line) and not ended:
                self.again(re_Again.match(line))
            elif m and not ended and not re_Action.match(line):
                self.street(m)
            elif re_End.match(line):
                ended = True
                self.end(line)
            elif ended:
                self.end(line)
            else:
                self.actions(line)
        if not self.streets:
            raise NotRead('no actions')
        self.seats()

    def player(self, line):
        for regex in re_Players:
            m = regex.match(line)
            if m:
                mg = m.groupdict()
                pos = position(mg['POS']) if mg['POS'] else None
                name = (mg.get('NAME') or '').strip()
                stack = self.amount(mg['AMT'], mg['BBS'])
                p = Player(name or ('Hero' if mg.get('HERO') else pos), pos, stack)
                if p.name.lower() == 'hero':
                    p.name = 'Hero'
                    self.hero = p
                elif name.upper() == mg['POS'].upper() if mg['POS'] else False:
                    p.name = pos
                self.players.append(p)
                return True
        return False

    def post(self, part):
        m = re_Posts.match(part)
        if m:
            what = m.group('WHAT').lower()
            key = 'ante' if 'ante' in what else 'sb' if what in ('sb', 'small blind', 'the small blind') else 'bb'
            self.posted[key] = self.amount(m.group('AMT'), m.group('BBS'))
        return m

    def street(self, m):
        name = re.sub(u'\\W', u'', m.group('NAME')).upper()
        pot, rest = None, m.group('REST')
        order = ['PREFLOP', 'FLOP', 'TURN', 'RIVER']
        if name != order[len(self.streets)] if len(self.streets) < 4 else True:
            raise NotRead('street out of order: %s' % name)
        for text in [m.group('POT1') or ''] + re.findall(u'\\([^)]*\\)', rest):
            p = re_Pot.match(text.strip(u'()').strip())
            if p and pot is None and not re.match(u'^\\(\\d+ players?', text):
                pot = self.amount(p.group('AMT'), p.group('BBS'))
        self.streets.append([name, pot, [], []])
        rest = re.sub(u'^\\([^)]*\\) ?', u'', rest).strip()
        h = re_Hero.match(rest)
        if name == 'PREFLOP':
            if h:
                self.heroCards = cards(h.group('CARDS'))
                hero = h.group('NAME') or h.group('NAME2')
                pos = position(h.group('POS')) if h.group('POS') else None
                self.setHero(hero, pos)
                rest = rest[h.end():]
        else:
            rest = rest.replace(u'[', u'').replace(u']', u'')
            m = re.match(u'^(?:' + CARD + u'[ ,]*)+', rest)
            if not m:
                raise NotRead('no cards on the %s' % name)
            self.streets[-1][2] = cards(m.group())
            rest = rest[m.end():]
        rest = re.sub(u'^\\([^)]*\\) ?', u'', rest.strip()).strip()
        if rest:
            self.actions(rest)

    def again(self, m):
        """A street of a hand that was run twice"""
        name = (m.group('NAME') or m.group('NAME2')).upper()
        nth = {'first': 1, 'second': 2, 'third': 3}[m.group('NTH').lower()] if m.group('NTH') else int(m.group('N'))
        size = 3 if name == 'FLOP' else 1
        dealt = cards(m.group('CARDS'))[-size:]
        if nth > 2 or len(dealt) != size or name in (self.second if nth == 2 else [s[0] for s in self.streets]):
            raise NotRead('run it twice')
        if nth == 2:
            self.second[name] = dealt
        else:
            self.streets.append([name, None, dealt, []])

    def setHero(self, name, pos):
        for p in self.players:
            if (pos and p.pos == pos) or (name and p.name == name):
                self.hero = p
                return

    def actions(self, line):
        line = re.sub(u' ?\\((?:Rem\\. Stack|Pot|Equity)[^)]*\\)', u'', line)
        line = re.sub(u'(?<=\\w) \\((?:[^()]*\\bplayers?\\b[^()]*)\\)', u'', line)
        for part in re.split(u'(?:, |; )(?![^()]*\\))', line):
            part = part.strip()
            if not part or re_Skip.match(part) or re_Flavor.search(part) or self.post(part):
                continue
            h = re_Hero.match(part)
            if h and not self.heroCards and h.group('CARDS'):
                self.heroCards = cards(h.group('CARDS'))
                continue
            f = re_Folds.match(part)
            if f:
                self.acts().extend([(None, 'fold', None, False, False)] * int(f.group('N') or 1))
                continue
            m = re_Action.match(part)
            if m:
                verb = m.group('VERB').lower()
                allin = bool(m.group('ALLIN')) or 'in' in verb
                amount = m.group('AMT2') or m.group('AMT')
                amount = self.amount(amount, m.group('BBS')) if amount else None
                verb = ('fold' if verb[:4] == 'fold' else 'check' if verb[:5] == 'check' else
                        'call' if verb[:4] == 'call' or verb[:4] == 'limp' else 'allin' if 'in' in verb else 'bet' if verb[:3] == 'bet' else 'raise')
                self.acts().append((m.group('NAME'), verb, amount, allin, bool(m.group('TO') or m.group('AMT2'))))
                continue
            if not self.end(part):
                raise NotRead('action: %s' % part)

    def acts(self):
        if not self.streets:
            raise NotRead('action before the first street')
        return self.streets[-1][3]

    def end(self, line):
        """Who showed what, and who won"""
        m = re_Total.match(line)
        if m:
            self.total = self.amount(m.group('AMT'), m.group('BBS'))
        r = re_Rake.search(line)
        if r:
            self.rake = self.amount(r.group('AMT'), None)
        if m or r:
            return True
        n = re_Net.match(line)
        if n:
            self.nets[n.group('NAME')] = money(n.group('NET'))[0] * (1 if n.group('SIGN') == '+' else -1)
            if n.group('CARDS'):
                self.shown[n.group('NAME')] = cards(n.group('CARDS'))
            return True
        s = re_Shows.match(line)
        if s:
            self.shown[s.group('NAME')] = cards(s.group('CARDS'))
            w = re.search(u'\\bwon ?\\((?P<AMT>' + AMT + u')\\)', line)
            if w:
                self.wins.append((s.group('NAME'), self.amount(w.group('AMT'), None)))
            return True
        w = re_Wins.match(line)
        if w:
            amount = self.amount(w.group('AMT'), w.group('BBS')) if w.group('AMT') else None
            self.wins.append((w.group('NAME'), amount))
        return bool(w or re_End.match(line) or re_Skip.match(line) or re.search(u'\\b(?:mucks|mucked|lost|returned to)\\b', line))

    def find(self, name, playing=None):
        """The player an action or a result is about"""
        name = name.strip(u' -:')
        m = re.match(u'^(?P<NAME>.*?) ?\\((?P<POS>' + POS + u'|hero|you)\\)$', name, re.I)
        if m:
            if m.group('POS').lower() in ('hero', 'you'):
                return self.hero or self.find(m.group('NAME'))
            pos = position(m.group('POS'))
            for p in self.players:
                if p.pos == pos:
                    return p
            name = m.group('NAME')
        m = re.match(u'^' + POS + u' \\((?P<NAME>.+)\\)$', name, re.I)
        if m:
            name = m.group('NAME')
        if playing and len(playing) == 1 and re.match(u'^' + POS + u'$', name, re.I) and playing[0].pos == position(name):
            return playing[0]
        named = [p for p in self.players if p.name.lower() == name.lower()]
        if len(named) == 1:
            return named[0]
        if name.lower() == 'hero' and self.hero:
            return self.hero
        if re.match(u'^' + POS + u'$', name, re.I):
            there = [p for p in self.players if p.pos == position(name)]
            if len(there) > 1 and playing is not None:
                there = [p for p in there if p in playing]
            if len(there) == 1:
                return there[0]
        raise NotRead('unknown player: %s' % name)

    # ------------------------------------------------ seats, in the order they act after the flop

    def seats(self):
        players = self.players
        if len(players) > 10:
            raise NotRead('players listed twice')
        unknown = [p for p in players if not p.pos]
        if unknown:
            self.place(unknown)
        ranks = [rank(p.pos) for p in players]
        drops = [i for i in range(len(ranks)) if ranks[i] < ranks[i-1]]
        if len(set(p.pos for p in players)) != len(players):
            # DriveHUD calls two seats UTG at a full table. It lists them in seat order
            if len(drops) != 1 or [p for p in players if p.pos in ('SB', 'BB', 'BTN') and ranks.count(rank(p.pos)) > 1]:
                raise NotRead('positions listed twice')
        if len(drops) == 1 and len(players) > 2:
            self.players = players[drops[0]:] + players[:drops[0]]
        else:
            self.players = sorted(players, key=lambda p: rank(p.pos))
        self.nameSeats()
        names = [p.pos for p in self.players]
        if len(players) == 2:
            # Heads-up the button is the small blind. Tools name that seat either way
            if names not in (['SB', 'BB'], ['BB', 'BTN'], ['SB', 'BTN']):
                raise NotRead('heads-up positions')
            if names == ['BB', 'BTN']:
                self.players.reverse()
            self.smallBlind, self.bigBlind, self.button = self.players[0], self.players[1], self.players[0]
            if names == ['SB', 'BTN']:
                self.smallBlind, self.bigBlind = self.headsUp()
                self.players, self.button = [self.smallBlind, self.bigBlind], self.smallBlind
            return
        if 'BB' not in names:
            raise NotRead('no big blind')
        self.smallBlind = self.players[0] if names[0] == 'SB' else None
        self.bigBlind = self.players[names.index('BB')]
        self.button = self.players[-1]

    def nameSeats(self):
        """Every player needs a name of their own"""
        names = [p.name for p in self.players]
        for i, p in enumerate(self.players):
            n = 1
            while p.name.lower() in [q.name.lower() for q in self.players if q is not p]:
                if p.name != p.pos:
                    raise NotRead('players listed twice')
                n += 1
                self.players[i].name = u'%s %d' % (p.pos, n)

    def headsUp(self):
        """Two players called SB and BTN: whoever acts first before the flop has the button"""
        for (name, verb, amount, allin, to) in self.streets[0][3]:
            first = self.find(name) if name else None
            if first:
                return first, [p for p in self.players if p is not first][0]
        raise NotRead('heads-up positions')

    def place(self, unknown):
        """DriveHUD writes HERO in place of the position. The others are listed in seat order,
        so the neighbours tell which one it is"""
        players = self.players
        if len(unknown) > 1:
            raise NotRead('positions missing')
        i, n = players.index(unknown[0]), len(players)
        have = [p.pos for p in players if p.pos]
        if n == 2:
            unknown[0].pos = 'BB' if have[0] in ('BTN', 'SB') else 'SB'
            return
        before, after = rank(players[i - 1].pos), rank(players[(i + 1) % n].pos)
        if 'BB' not in have:
            pos = 'BB'
        elif 'SB' not in have and after == rank('BB'):
            # The button can be next to the big blind too, when nobody is in the small blind
            first = [self.find(s[3][0][0]) for s in self.streets[1:] if s[3] and s[3][0][0] and len(s[3]) > 1]
            pos = 'BTN' if 'BTN' not in have and first and first[0].pos == 'BB' else 'SB'
        elif 'BTN' not in have and after in (rank('SB'), rank('BB')):
            pos = 'BTN'
        else:
            free = [q for q in ['UTG', 'UTG+1', 'UTG+2', 'UTG+3', 'EP', 'EP+1', 'MP', 'MP+1', 'MP+2', 'LJ', 'HJ', 'CO', 'BTN']
                    if q not in have and before < rank(q) and (rank(q) < after or after <= 10)]
            # At a full table two seats have the same name: the hero gets that of the seat before
            pos = free[0] if free else have[have.index(players[i - 1].pos)] if before > 10 else 'UTG'
        unknown[0].pos = pos

# ---------------------------------------------------------------- playing the hand

class Game(object):
    """Plays the hand with these blinds and antes, and complains when the text disagrees"""

    def __init__(self, hand, sb, bb, ante, bbAnte, anteInRaise):
        self.hand, self.sb, self.bb, self.ante, self.bbAnte, self.anteInRaise = hand, sb, bb, ante, bbAnte, anteInRaise
        self.left  = dict((p, p.stack) for p in hand.players)
        self.dead  = dict((p, D0) for p in hand.players)    # antes
        self.put   = dict((p, D0) for p in hand.players)    # everything else
        self.inn   = list(hand.players)
        self.out   = []       # lines of (street, player, verb, amount, to, allin)
        self.off   = None     # first pot that does not fit: (missing amount, street)
        self.slack = Decimal('0.011')
        if 'bb' in hand.units:
            self.slack = Decimal(11) + 5 * len(hand.players)     # rounded to a tenth of a big blind, times 100
        self.play()

    def pot(self):
        return sum(self.put.values()) + sum(self.dead.values())

    def pay(self, p, amount):
        amount = min(amount, self.left[p])
        self.left[p] -= amount
        self.put[p] += amount
        self.street[p] += amount
        return amount

    def checkPot(self, name, stated):
        if stated is None or self.off:
            return
        slack = max(self.slack, stated / 2000)
        # some leave out the part of a bet that nobody called
        puts = sorted(self.put.values(), reverse=True)
        if abs(self.pot() - stated) > slack and abs(self.pot() - (puts[0] - puts[1]) - stated) > slack:
            self.off = (stated - self.pot(), name)

    def play(self):
        hand = self.hand
        for p in hand.players:
            ante = self.ante if not self.bbAnte else self.ante if p is hand.bigBlind else D0
            ante = min(ante, self.left[p])
            self.left[p] -= ante
            self.dead[p] = ante
        for name, stated, board, acts in hand.streets:
            self.street = dict((p, D0) for p in hand.players)
            self.high, self.step = D0, self.bb
            order = list(hand.players)
            if name == 'PREFLOP':
                if hand.smallBlind:
                    self.pay(hand.smallBlind, self.sb)
                self.pay(hand.bigBlind, self.bb)
                self.high = self.bb
                b = order.index(hand.bigBlind) + 1
                order = order[b:] + order[:b]
            elif len(order) == 2:
                order.reverse()
            self.checkPot(name, stated)
            self.order = order
            self.queue = [p for p in order if p in self.inn and self.left[p] > 0]
            if len(self.queue) == 1 and self.street[self.queue[0]] >= max([self.street[p] for p in self.inn]):
                self.queue = []
            if len(self.inn) < 2:
                raise NotRead('%s after everyone folded' % name)
            for act in acts:
                self.act(name, *act)
            if self.queue and len(self.inn) > 1:
                raise NotRead('%s: %s did not act' % (name, self.queue[0].name))
        self.finish()

    def act(self, street, name, verb, amount, allin, to):
        if len(self.inn) < 2 or not self.queue:
            raise NotRead('%s: action after the street was over' % street)
        p = self.queue[0]
        while name is not None and street == 'PREFLOP' and self.hand.find(name, [p]) is not p and self.silent(p):
            # Some tools leave out the players who fold before the flop
            self.inn.remove(p)
            self.queue.pop(0)
            self.out.append((street, p, 'folds', None, None, False))
            if not self.queue:
                raise NotRead('%s: %s acts out of turn' % (street, name))
            p = self.queue[0]
        if name is not None and self.hand.find(name, [p]) is not p:
            raise NotRead('%s: %s acts, not %s' % (street, name, p.name))
        owes = self.high - self.street[p]
        if verb == 'allin':
            amount, to = None, True
            verb = 'call' if self.left[p] <= owes else 'raise' if self.high else 'bet'
            allin = True
        if verb == 'fold':
            self.inn.remove(p)
            self.queue.pop(0)
            self.out.append((street, p, 'folds', None, None, False))
            return
        if verb == 'check' or (verb == 'call' and owes == 0 and amount is None):
            if owes > 0:
                raise NotRead('%s: %s checks facing a bet' % (street, p.name))
            self.queue.pop(0)
            self.out.append((street, p, 'checks', None, None, False))
            return
        extra = self.dead[p] if self.anteInRaise and street == 'PREFLOP' else D0
        if verb == 'call':
            cost = min(owes, self.left[p])
            if owes <= 0:
                raise NotRead('%s: %s calls nothing' % (street, p.name))
            if amount is not None and abs(amount - cost) > self.slack and abs(amount - cost - self.street[p]) > self.slack \
               and not (extra and abs(amount - cost - extra) <= self.slack):
                raise NotRead('%s: %s calls %s, not %s' % (street, p.name, amount, cost), abs(cost - amount))
            self.pay(p, cost)
            self.queue.pop(0)
            self.out.append((street, p, 'calls', cost, None, self.left[p] == 0))
            return
        have = self.left[p] + self.street[p]
        if amount is None:
            if not allin:
                raise NotRead('%s: %s raises without an amount' % (street, p.name))
            amount = have + extra
        amount -= extra
        if abs(amount - have) <= self.slack or (allin and abs(amount - have) <= max(self.slack, self.bb / 5)):
            amount = have
        if amount > have:
            raise NotRead('%s: %s raises to %s with %s' % (street, p.name, amount, have))
        if amount <= self.high:
            raise NotRead('%s: %s raises to %s, not more than %s' % (street, p.name, amount, self.high))
        if self.high == 0:
            self.pay(p, amount)
            self.out.append((street, p, 'bets', amount, None, self.left[p] == 0))
        else:
            by = amount - self.high
            self.pay(p, amount - self.street[p])
            self.out.append((street, p, 'raises', by, amount, self.left[p] == 0))
        self.high = amount
        i = self.order.index(p)
        self.queue = [q for q in self.order[i+1:] + self.order[:i] if q in self.inn and self.left[q] > 0]

    def silent(self, p):
        """Whether the text never says that this player does anything, or that anyone unnamed folds"""
        acts = self.hand.streets[0][3]
        if [a for a in acts if a[0] is None]:
            return False
        names = [a[0] for s in self.hand.streets for a in s[3] if a[0]] + self.hand.shown.keys() + [w[0] for w in self.hand.wins]
        return p not in [self.hand.find(name, [p]) for name in names]

    # ------------------------------------------------ who won what

    def finish(self):
        hand = self.hand
        # the part of the last bet nobody called
        puts = sorted([(self.put[p], i) for i, p in enumerate(hand.players)], reverse=True)
        p = hand.players[puts[0][1]]
        self.uncalled = (p, puts[0][0] - puts[1][0])
        self.put[p] -= self.uncalled[1]
        self.final = self.pot()
        shown = dict((hand.find(name, self.inn), hand.shown[name]) for name in hand.shown)
        if hand.hero and hand.heroCards:
            shown.setdefault(hand.hero, hand.heroCards)
        self.shown = shown
        self.collected = {}
        stated = self.stated()
        if stated:
            self.collected = stated
        elif len(self.inn) == 1:
            self.collected = {self.inn[0]: self.final - self.rakeSaid()}
        else:
            self.showdown()
        for p in self.collected:
            if p not in self.inn:
                raise NotRead('%s folded and won' % p.name)

    def rakeSaid(self):
        rake = self.hand.rake or D0
        if rake < 0 or rake > self.final / 5:
            raise NotRead('rake')
        return rake

    def stated(self):
        """What the text says each winner got, if that fits the pot"""
        hand, wins = self.hand, {}
        for name, amount in hand.wins:
            if name.lower() in ('pokerstars',):
                continue
            p = hand.find(name, self.inn)
            if amount is None:
                amount = self.final - self.rakeSaid()
            wins[p] = wins.get(p, D0) + amount
        if not wins and hand.nets:
            for name in hand.nets:
                p = hand.find(name)
                got = hand.nets[name] + self.put[p] + self.dead[p]
                if got > self.slack:
                    wins[p] = got
        if not wins:
            return None
        total = sum(wins.values())
        rest = self.final - total
        limit = self.final * Decimal('0.2') if not hand.tour else max(self.slack, Decimal(len(wins)))
        if abs(rest - self.uncalled[1] * -1) <= self.slack and len(wins) == 1 and self.uncalled[1]:
            wins = {wins.keys()[0]: self.final}      # the uncalled bet was counted as won
        elif rest < 0 and (-rest <= max(self.slack, self.final / 1000)
                           # Live Squeezer rounds what was won: 63 of a pot of 62.50
                           or (-rest <= Decimal('0.5') and len(wins) == 1 and total == total.to_integral_value() and self.final >= 10)):
            wins[max(wins, key=lambda p: wins[p])] += rest
        elif rest < 0 or rest > limit:
            raise NotRead('won %s of a pot of %s' % (total, self.final), abs(rest))
        return wins

    def showdown(self):
        """The text stops at the last action: with all the cards known, the winner is certain"""
        hand = self.hand
        board = sum([s[2] if s[0] == 'FLOP' else s[2][-1:] for s in hand.streets[1:]], [])
        if len(board) != 5:
            raise NotRead('no winner, and the board is not complete')
        if hand.second:
            raise NotRead('no winner, and run twice')
        if [p for p in self.inn if p not in self.shown]:
            raise NotRead('no winner, and not all the cards were shown')
        value = dict((p, best(self.shown[p], board)) for p in self.inn)
        levels = sorted(set(self.put[p] for p in self.inn))
        low = D0
        for i, level in enumerate(levels):
            pot = sum(min(self.put[p], level) - min(self.put[p], low) for p in hand.players)
            if i == 0:
                pot += sum(self.dead.values())
            if i == len(levels) - 1:
                pot += sum(max(self.put[p] - level, D0) for p in hand.players)
            playing = [p for p in self.inn if self.put[p] >= level]
            top = max(value[p] for p in playing)
            winners = [p for p in playing if value[p] == top]
            for p in winners:
                self.collected[p] = self.collected.get(p, D0) + pot / len(winners)
            low = level
        rake = self.rakeSaid()
        for p in self.collected:
            self.collected[p] = ((self.collected[p] * (self.final - rake) / self.final) if rake else self.collected[p]).quantize(Decimal('0.01'), rounding='ROUND_DOWN')

def best(hole, board):
    if len(hole) == 2:
        return max(value(five) for five in combinations(hole + board, 5))
    return max(value(a + b) for a in combinations(hole, 2) for b in combinations(board, 3))

def value(five):
    """Something that sorts like the poker hand"""
    ranks = sorted([RANKS.index(c[0]) for c in five], reverse=True)
    counts = sorted([(ranks.count(r), r) for r in set(ranks)], reverse=True)
    flush = len(set(c[1] for c in five)) == 1
    straight = len(counts) == 5 and ranks[0] - ranks[4] == 4
    top = ranks[0]
    if ranks == [12, 3, 2, 1, 0]:
        straight, top = True, 3
    shape = [n for (n, r) in counts]
    order = [r for (n, r) in counts]
    if straight and flush: return (8, [top])
    if shape == [4, 1]:    return (7, order)
    if shape == [3, 2]:    return (6, order)
    if flush:              return (5, order)
    if straight:           return (4, [top])
    if shape[0] == 3:      return (3, order)
    if shape == [2, 2, 1]: return (2, order)
    if shape[0] == 2:      return (1, order)
    return (0, order)

# ---------------------------------------------------------------- stakes, and which blinds and antes fit

ROUND = [Decimal(d).scaleb(e) for e in range(-3, 9) for d in (10, 12, 15, 16, 20, 25, 30, 40, 50, 60, 70, 80)]

def bigBlind(hand):
    """The round number that fits every '258,786 (26 bb)'"""
    low, high = D0, Decimal(10) ** 12
    for m in re.finditer(u'(?P<AMT>' + AMT + u') \\((?P<BBS>\\d[\\d.,]*) ?bb\\)', u'\n'.join(hand.lines), re.I):
        stack, bbs = money(m.group('AMT'))[0], money(m.group('BBS'))[0]
        half = Decimal('0.5') if bbs == bbs.to_integral_value() else Decimal('0.05')
        if bbs > 1:
            low, high = max(low, stack / (bbs + half)), min(high, stack / (bbs - half))
    fits = [x for x in ROUND if low <= x <= high]
    return fits[0] if low and len(fits) == 1 else None

def stakes(hand):
    """Everything about the game that the lines above the hand say"""
    head = hand.header
    flat = u' '.join(head.split(u'\n'))
    if re.search(u'fixed limit|limit hold.?em \\(|short ?deck|6\\+|\\bstud\\b|razz|\\bdraw\\b|hi/?-?lo|\\bo8\\b|straddle|bomb pot', flat, re.I) \
       and not re.search(u'no limit|pot limit', flat, re.I):
        raise NotRead('game')
    if re.search(u'short ?deck|6\\+|hi/?-?lo|\\bo8\\b|straddle|bomb pot', flat, re.I):
        raise NotRead('game')
    size = len(hand.heroCards) or max([len(hand.shown[p]) for p in hand.shown] or [0])
    if not size:
        size = 6 if re.search(u'6[ -]?card|PLO-?6', flat, re.I) else 5 if re.search(u'5[ -]?card|PLO-?5', flat, re.I) else \
               4 if re.search(u'omaha|PLO', flat, re.I) else 2
    if size not in (2, 4, 5, 6):
        raise NotRead('%s hole cards' % size)
    hand.game = {2: u"Hold'em No Limit", 4: u'Omaha Pot Limit', 5: u'5 Card Omaha Pot Limit', 6: u'6 Card Omaha Pot Limit'}[size]
    if size == 2 and re.search(u'\\bPL\\b|pot limit', flat, re.I):
        hand.game = u"Hold'em Pot Limit"

    b = re_BuyIn.search(flat)
    hand.tour = bool(b or re.search(u'tournament|\\bT\\d', flat, re.I))
    sign = [s for s in hand.signs]
    if len(sign) > 1:
        raise NotRead('two currencies')
    hand.sign = sign[0] if sign else u''
    hand.buyin = None
    if b and b.group('CUR') in CODES:
        hand.buyin = (b.group('CUR'), money(b.group('BIAMT'))[0] + (money(b.group('EXTRA'))[0] if b.group('EXTRA') else D0), money(b.group('BIRAKE'))[0])

    sb, bb, ante = hand.posted.get('sb'), hand.posted.get('bb'), hand.posted.get('ante')
    if not bb:
        m = re_Blinds.search(re_BuyIn.sub(u'', flat))
        if m:
            sb, bb = money(m.group('SB'))[0], money(m.group('BB'))[0]
        else:
            m = re_BigOnly.search(flat)
            if m:
                bb = money(m.group('BB') or m.group('BB2'))[0]
        if not bb:
            # DriveHUD's 'PL Omaha 200' is the buy-in, 100 big blinds
            m = re.search(u'^(?:NL|PL) [A-Za-z ]+ (\\d+)$', head, re.M)
            bb = Decimal(m.group(1)) / 100 if m else bigBlind(hand)
        if not bb and hand.streets[0][1] and not hand.tour:
            # The pot before the flop is both blinds
            fits = [x for x in ROUND for part in (Decimal('0.5'), Decimal('0.4')) if (x * part).quantize(Decimal('0.01')) + x == hand.streets[0][1]]
            if len(set(fits)) == 1:
                bb = fits[0]
        if not bb:
            raise NotRead('no blinds')
        if 'bb' in hand.units and 'money' not in hand.units:
            # Stacks and bets in big blinds: 100 chips each
            sb, bb = (sb * 100 / bb if sb else None), Decimal(100)
    if ante is None:
        m = re_Ante.search(flat)
        if m:
            ante = money(m.group('AMT') or m.group('AMT2'))[0]
    if len(hand.units) > 1:
        raise NotRead('amounts in money and in big blinds')
    hand.chips = 'bb' in hand.units
    if hand.chips:
        hand.tour = False
    elif not hand.sign or hand.sign == u'\xa7':
        hand.tour = hand.tour or (not hand.sign and bb >= 10)
    return sb, bb, ante

def solve(hand):
    sb, bb, ante = stakes(hand)
    problem = None
    for small in ([sb] if sb is not None else [bb / 2, bb * 2 / 5, bb / 3, bb / 4]):
        small = small.quantize(Decimal('0.01'))
        # What to try: the ante, whether only the big blind pays it, and whether raises include it
        tries = [(ante or D0, False, False)]
        if ante:
            tries += [(ante, False, True), (ante, True, False)]
        done = 0
        while done < len(tries) and done < 60:
            try:
                game = Game(hand, small, bb, *tries[done])
                gap = game.off and game.off[0]
                if not game.off:
                    return game
                problem = problem or NotRead('pot off by %s on the %s' % game.off)
            except NotRead, e:
                problem, gap = problem or e, e.gap
            if ante is None and done == 0:
                tries += [t for t in antes(hand, small, bb, gap) if t not in tries]
            done += 1
    raise problem

def antes(hand, sb, bb, gap):
    """Antes that would explain a pot, a call or a win that is off by this much"""
    n, found = len(hand.players), []
    gaps = [gap] if gap else []
    if hand.streets[0][1] is not None:
        gaps.insert(0, hand.streets[0][1] - sb - bb)
    for gap in gaps:
        for share in [n, 1] + range(2, n):
            each = (gap / share).quantize(Decimal('0.01'))
            if 0 < each * 4 <= bb * 3:
                found += [(each, False, False), (each, False, True)]
        if bb * 9 / 20 <= gap <= bb * 21 / 20:
            found.append((gap, True, False))
    return found

# ---------------------------------------------------------------- writing

def amount(hand, x):
    if hand.tour or hand.chips or not hand.sign:
        return (u'%f' % x).rstrip(u'0').rstrip(u'.') if x != x.to_integral_value() else u'%d' % x
    return u'%s%.2f' % (u'$' if hand.sign == u'\u20ae' else hand.sign if hand.sign != u'\xa7' else u'', x)

def streetLine(name, seen, dealt):
    return u'*** %s ***%s [%s]' % (name, u' [%s]' % u' '.join(seen) if seen else u'', u' '.join(dealt))

def toStars(text):
    """A pasted file in the PokerStars layout. A hand that can't be read stays as it was, below a
    line that says why, and the importer counts it as one it couldn't read"""
    now = datetime.datetime.utcnow().strftime('%Y/%m/%d %H:%M:%S UTC')
    hands = []
    for hand in split(text.replace(GeneratedIds.FORUM, u'')):
        try:
            hands.append(read(hand, now, GeneratedIds.number))
        except NotRead, e:
            hands.append(u'Forum text not read (%s):\n%s\n' % (e, hand))
    return u'\n'.join(hands) or u'Forum text without a hand that can be read'

def read(text, date, number):
    """One hand in the PokerStars layout. number(text) makes the hand and tournament numbers"""
    hand = Hand(text)
    game = solve(hand)
    money_ = lambda x: amount(hand, x)
    site = SITE
    for pattern, name, siteId in SITES:
        if re.search(u'(?<![\\w.])(?:' + pattern + u')(?!\\w|\\.com)', hand.header, re.I):
            site = (name, siteId)
            break
    lines, seen = [], []
    n = len(hand.players)
    lines.append(u"Table '%s' %d-max Seat #%d is the button" % (site[0], 6 if n <= 6 else 9 if n <= 9 else 10, hand.players.index(hand.button) + 1))
    for i, p in enumerate(hand.players):
        lines.append(u'Seat %d: %s (%s in chips)' % (i + 1, p.name, money_(p.stack)))
    for p in hand.players:
        if game.dead[p]:
            lines.append(u'%s: posts the ante %s%s' % (p.name, money_(game.dead[p]), u' and is all-in' if game.dead[p] == p.stack else u''))
    for p, blind, size in ((hand.smallBlind, u'small', game.sb), (hand.bigBlind, u'big', game.bb)):
        if p and p.stack > game.dead[p] and size:
            left = p.stack - game.dead[p]
            lines.append(u'%s: posts %s blind %s%s' % (p.name, blind, money_(min(left, size)), u' and is all-in' if left <= size else u''))
    lines.append(u'*** HOLE CARDS ***')
    if hand.hero and hand.heroCards:
        lines.append(u'Dealt to %s [%s]' % (hand.hero.name, u' '.join(hand.heroCards)))
    for name, pot, board, acts in hand.streets:
        if name != 'PREFLOP':
            first = u'FIRST ' if name in hand.second else u''
            board = board if name == 'FLOP' else board[-1:]
            if len(board) != (3 if name == 'FLOP' else 1):
                raise NotRead('cards on the %s' % name)
            lines.append(streetLine(first + name, seen, board))
            seen = seen + board
        for (street, p, verb, a, to, allin) in game.out:
            if street == name:
                lines.append(u'%s: %s%s%s%s' % (p.name, verb, u' ' + money_(a) if a is not None else u'', u' to ' + money_(to) if to is not None else u'',
                                               u' and is all-in' if allin else u''))
    again = []
    if hand.second:
        names = [s[0] for s in hand.streets[1:]]
        if 'RIVER' not in hand.second or names != ['FLOP', 'TURN', 'RIVER'] or [n for n in names[names.index([n for n in names if n in hand.second][0]):] if n not in hand.second]:
            raise NotRead('run it twice')
        size = {'FLOP': 0, 'TURN': 3, 'RIVER': 4}[[n for n in names if n in hand.second][0]]
        again = seen[:size]
        for name in names:
            if name in hand.second:
                lines.append(streetLine(u'SECOND ' + name, again, hand.second[name]))
                again = again + hand.second[name]
        again = again[size:]
    known = seen + again + sum([game.shown[p] for p in game.shown], [])
    if len(set(known)) != len(known):
        raise NotRead('the same card twice')
    if game.uncalled[1]:
        lines.append(u'Uncalled bet (%s) returned to %s' % (money_(game.uncalled[1]), game.uncalled[0].name))
    if len(game.inn) > 1:
        lines.append(u'*** SHOW DOWN ***')
        for p in game.inn:
            if p in game.shown:
                lines.append(u'%s: shows [%s]' % (p.name, u' '.join(game.shown[p])))
    for p in game.inn:
        if game.collected.get(p):
            lines.append(u'%s collected %s from pot' % (p.name, money_(game.collected[p])))
    lines.append(u'*** SUMMARY ***')
    lines.append(u'Total pot %s | Rake %s' % (money_(game.final), money_(game.final - sum(game.collected.values()))))
    if seen:
        lines.append(u'Board [%s]' % u' '.join(seen))
    for i, p in enumerate(hand.players):
        won = game.collected.get(p)
        lines.append(u'Seat %d: %s %s' % (i + 1, p.name, u'collected (%s)' % money_(won) if won else u'folded' if p not in game.inn else u'mucked'))

    blinds = u'%s/%s' % (money_(game.sb), money_(game.bb))
    head = u''
    if hand.tour:
        buyin = u'Freeroll '
        if hand.buyin and hand.buyin[0] in CODES:
            sign = u'$' if hand.buyin[0] == u'\u20ae' else hand.buyin[0]
            buyin = u'%s%.2f+%s%.2f %s ' % (sign, hand.buyin[1], sign, hand.buyin[2], CODES[hand.buyin[0]])
        head = u'%s%s - Level I (%s)' % (buyin, hand.game, blinds)
    else:
        head = u'%s (%s%s)' % (hand.game, blinds, u' ' + CODES[hand.sign] if hand.sign in CODES else u'')
    body = u'\n'.join(lines)
    key = u'\n'.join([site[0], head, body])
    title = u'Pokeit/%s Hand #%s:  ' % (site[0], number(key))
    if hand.tour:
        title += u'Tournament #%s, ' % number(key, u'tournament')
    return title + head + u' - ' + date + u'\n' + body + u'\n'
