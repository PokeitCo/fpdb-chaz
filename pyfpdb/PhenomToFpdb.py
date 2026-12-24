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

"""Phenom Poker hand histories.

Phenom writes PokerStars-style text with a few differences, so this converter
rewrites each hand into the PokerStars layout and lets PokerStarsToFpdb read it:

- Hand ids are hexadecimal ('#e2ce06cd89ea') and tournament ids are UUIDs.
  fpdb stores both as integers: the hand id is the same number in base 10, and
  the tournament id is the first 15 hex digits of the UUID (60 bits) in base 10.
  Every hand of one tournament carries the same UUID, so it maps to one number.
- Game names: '2-7 Triple Draw' and '2-7 Single Draw' are PokerStars'
  'Triple Draw 2-7 Lowball' and 'Single Draw 2-7 Lowball'.
- A check is sometimes written 'calls $0.00', and a stud bring-in can be
  'brings in for $0.00'.
- In draw games the hero's new cards come as 'X: draws [cards]' after the
  discard line; PokerStars writes 'Dealt to X [kept] [new]'.
- Fixed limit cash games with blinds give the blinds in the header, not the bets:
  '($1000.00/$2000.00)' has a $2000 big blind and $2000/$4000 bets. Stud games and
  tournaments give the bets, like PokerStars.
- A draw tournament can put the limit before the game: 'Pot Limit 2-7 Triple Draw'.
- Hands from before May 2026 write the hero's draws as repeated
  'Dealt to X [whole hand]' lines, and leave out the street markers between the
  draws. Those hands keep their betting on one street.
- 'FLO/DB' and '6 Card PLO/DB' are limit and pot limit Omaha with two boards.
- Super stud games deal five cards, and everybody throws two away after the first
  betting round. Only the three kept are stored, or all five if the hero folded first.
- Dramaha is Omaha with one draw after the flop betting. fpdb keeps that draw on the turn.
- Single draw hands mark the draw '*** FIRST DRAW ***'.
- Some fixed limit cash hands leave out the 'posts' lines. Their header gives the
  bets, the first seat listed is the small blind and the second the big blind, and
  the total pot misses the blinds of players who folded.
"""

import L10n
_ = L10n.get_translation()

import re
from HandHistoryConverter import *
from PokerStarsToFpdb import PokerStars
from decimal_wrapper import Decimal
import DerivedStats


class Phenom(PokerStars):

    sitename = "Phenom"
    filetype = "text"
    codepage = ("utf8", "cp1252")
    siteId   = 31  # Needs to match id entry in Sites database

    games = dict(PokerStars.games)
    games.update({
              '2-7 Triple Draw' : ('draw', '27_3draw'),
              '2-7 Single Draw' : ('draw', '27_1draw'),
              'A-5 Triple Draw' : ('draw', 'a5_3draw'),
                     '2-7 Razz' : ('stud', '27_razz'),
                      'Badeucy' : ('draw', 'badeucey'),
                      'Badacey' : ('draw', 'badacey'),
                  'Dramaha 2-7' : ('draw', 'drawmaha'),
                 'Dramaha High' : ('draw', 'drawmaha'),
               'Dramaha Badugi' : ('draw', 'dramadugi'),
              'Archie 6s Hi/Lo' : ('draw', 'archie'),
    '7 Card Stud Hi/Lo Regular' : ('stud', 'studhlreg'),
      'Super 7 Card Stud Hi/Lo' : ('stud', 'sstudhilo'),
               'Super 2-7 Razz' : ('stud', 's27_razz'),
             })

    re_Identify = re.compile(u'Phenom\sPoker\sHand\s\#[0-9a-f]+:')

    # PokerStars' header regex, for 'Phenom Poker Hand #N:' (after the ids are rewritten)
    re_GameInfo = re.compile(
        PokerStars.re_GameInfo.pattern.replace(
            u'(?P<SITE>PokerStars|', u'(?P<SITE>Phenom\\sPoker|PokerStars|', 1).replace(
            u'(?P<GAME>', u'(?P<GAME>A\\-5\\sTriple\\sDraw|Badeucy|Badacey|2\\-7\\sRazz|Super\\s2\\-7\\sRazz|Super\\s7\\sCard\\sStud\\sHi/Lo|'
                          u'7\\sCard\\sStud\\sHi/Lo\\sRegular|Archie\\s6s\\sHi/Lo|Dramaha\\s(?:2\\-7|High|Badugi)|', 1),
        PokerStars.re_GameInfo.flags)

    re_Header   = re.compile(u'^Phenom\sPoker\sHand\s\#(?P<HID>[0-9a-f]+):\s+'
                             u'(Tournament\s\#(?P<TOURNO>[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}),\s)?')
    re_LimitFirst = re.compile(u'(?P<LIMIT>(No |Pot |Fixed |)Limit) (?P<GAME>(2-7|A-5) (Triple|Single) Draw)(?= - Level)')
    re_ZeroCall = re.compile(u'^(?P<PNAME>.+?): calls (\$|)0(\.00)?\s*$', re.MULTILINE)
    re_Discard  = re.compile(u'^(?P<PNAME>.+?): discards \d+ cards? \[(?P<CARDS>[^\]]+)\]\s*$')
    re_Draws    = re.compile(u'^(?P<PNAME>.+?): draws \[(?P<CARDS>[^\]]+)\]\s*$')
    re_DealtTo  = re.compile(u'^Dealt to (?P<PNAME>.+?) \[(?P<CARDS>[^\]]+)\]\s*$')
    re_DealtStud = re.compile(u'^Dealt to (?P<PNAME>.+?) \[(?P<DOWN>[^\]]+)\] \[(?P<UP>[^\]]+)\]\s*$')
    re_StudGame = re.compile(u'Stud|Razz')
    re_Shows    = re.compile(u'^(?P<PNAME>.+?): shows \\[')

    re_TwoBoards = re.compile(u'(?P<CARDS>[56] Card )?(?P<LIMIT>FL|PL)O/DB(?= \\()')
    re_DrawLine = re.compile(u'^.+?: (discards \\d|stands pat)')
    re_LimitStakes = re.compile(u"^Phenom Poker Hand #\\d+: (Hold'em|([56] Card )?Omaha( Hi/Lo)?) Limit "
                                u"(?P<STAKES>\\(\\$(?P<SB>[,.0-9]+)/\\$(?P<BB>[,.0-9]+))")
    re_Stack    = re.compile(u'^Seat \\d+: (?P<PNAME>.+) \\(\\$[,.0-9]+ in chips\\)', re.MULTILINE)
    re_Posts    = re.compile(u'^.+?: posts ', re.MULTILINE)
    re_Total    = re.compile(u'^Total pot (\$|)(?P<POT>[,.0-9]+)( \| Rake (\$|)(?P<RAKE>[,.0-9]+))?', re.MULTILINE)
    re_ShowdownWinner = re.compile(u'^\*\*\* SHOW DOWN \*\*\*', re.MULTILINE)

    @staticmethod
    def tourneyNo(uuid):
        """The integer fpdb stores for a Phenom tournament UUID."""
        return int(uuid.replace(u'-', u'')[:15], 16)

    def processHand(self, handText):
        return PokerStars.processHand(self, self.toStars(handText))

    def limitBlinds(self, mg, handText):
        """Phenom's header has the blinds themselves (toStars writes them there when it does not)."""
        return mg['SB'], mg['BB']

    def missingBlinds(self, first, rest):
        """Write the blinds of a fixed limit cash hand that has no 'posts' lines. The money
        has to say so: what was collected and the rake are the total pot and the blinds
        of the players who folded without putting anything else in."""
        g = self.re_LimitStakes.search(first)
        seats, total = list(self.re_Stack.finditer(rest)), self.re_Total.search(rest)
        start = rest.find(u'*** HOLE CARDS ***')
        if not g or len(seats) < 3 or not total or not total.group('RAKE') or start < 0 or self.re_Posts.search(rest):
            return first, rest
        amount = lambda text: Decimal(self.clearMoneyString(text))
        bet = amount(g.group('SB'))
        if amount(g.group('BB')) != 2 * bet:
            return first, rest
        blinds = [(seats[0].group('PNAME'), bet / 2), (seats[1].group('PNAME'), bet)]
        play = rest[start:].split(u'*** SUMMARY ***')[0]
        dead = sum([blind for pname, blind in blinds if not re.search(
                    u'^%s: (bets|calls|raises) ' % re.escape(pname), play.split(u'*** FLOP ***')[0], re.MULTILINE)
                    and re.search(u'^%s: folds' % re.escape(pname), play, re.MULTILINE)])
        missing = sum([amount(m.group('POT')) for m in self.re_CollectPot2.finditer(play)]) \
                  + amount(total.group('RAKE')) - amount(total.group('POT'))
        if missing != dead or not dead:
            return first, rest
        first = first[:g.start('STAKES')] + u'($%s/$%s' % (bet / 2, bet) + first[g.end('STAKES'):]
        posts = u''.join([u'%s: posts %s blind $%s\n' % (pname, size, blind)
                          for size, (pname, blind) in zip((u'small', u'big'), blinds)])
        # The first raise is written as a bet
        street, mark, later = rest[start:].partition(u'*** FLOP ***')
        street = re.sub(u'(?m)^(.+?): bets \\$([,.0-9]+)',
                        lambda m: u'%s: raises $%s to $%s' % (m.group(1), amount(m.group(2)) - bet, m.group(2)), street, 1)
        rest = rest[:start] + posts + street + mark + later
        pot = self.re_Total.search(rest)
        return first, rest[:pot.start('POT')] + str(amount(pot.group('POT')) + dead) + rest[pot.end('POT'):]

    def toStars(self, handText):
        """Rewrite one Phenom hand into the PokerStars layout."""
        m = self.re_Header.match(handText)
        if m:
            head = u'Phenom Poker Hand #%d: ' % int(m.group('HID'), 16)
            if m.group('TOURNO'):
                head += u'Tournament #%d, ' % self.tourneyNo(m.group('TOURNO'))
            handText = head + handText[m.end():]
        first, nl, rest = handText.partition(u'\n')
        first = self.re_LimitFirst.sub(u'\\g<GAME> \\g<LIMIT>', first)
        first = first.replace(u'2-7 Triple Draw ', u'Triple Draw 2-7 Lowball ')
        first = first.replace(u'2-7 Single Draw ', u'Single Draw 2-7 Lowball ')
        first = self.re_TwoBoards.sub(lambda m: u'Split %sOmaha %s' % (
            m.group('CARDS') or u'', {u'FL': u'Limit', u'PL': u'Pot Limit'}[m.group('LIMIT')]), first)
        first, rest = self.missingBlinds(first, rest)
        if u' Super ' in first:
            rest = self.superStud(rest)
        elif u'Dramaha' in first:
            rest = self.drawOnTurn(rest)
        if u'Single Draw' in first:
            rest = rest.replace(u'*** FIRST DRAW ***', u'*** DRAW ***')
        handText = first + nl + rest
        handText = self.re_ZeroCall.sub(u'\\g<PNAME>: checks', handText)
        if u'*** DEALING HANDS ***' in handText:
            handText = self.heroDraws(handText)
        if self.re_StudGame.search(first):
            handText = self.heroStud(handText)
        handText = self.lastShows(handText)
        return handText

    def lastShows(self, handText):
        """When an all-in stud hand is dealt out, Phenom shows each hand twice:
        the cards held at the all-in, then all seven. Keep the last one."""
        lines = handText.split(u'\n')
        last = {}
        for i, line in enumerate(lines):
            m = self.re_Shows.match(line)
            if m:
                last[m.group('PNAME')] = i
        return u'\n'.join(line for i, line in enumerate(lines)
                          if not (self.re_Shows.match(line)
                                  and last[self.re_Shows.match(line).group('PNAME')] != i))

    def superStud(self, handText):
        """Third street with the three cards the hero kept, without the discards."""
        lines = handText.split(u'\n')
        dealt = [i for i, line in enumerate(lines) if self.re_DealtTo.match(line)]
        if dealt:
            m = self.re_DealtTo.match(lines[dealt[0]])
            hero, cards = m.group('PNAME'), m.group('CARDS').split(u' ')
            later = [self.re_DealtStud.match(line) for line in lines]
            later = [l.group('DOWN').split(u' ')[:2] + l.group('UP').split(u' ')[:1] for l in later if l]
            thrown = [self.re_Discard.match(line) for line in lines if line.startswith(hero + u': discards ')]
            if thrown:
                kept = [c for c in cards if not thrown[0] or c not in thrown[0].group('CARDS').split(u' ')]
                # The next street says which of the three is face up
                if later and set(later[0]) <= set(kept):
                    kept = later[0]
                lines[dealt[0]] = u'Dealt to %s [%s]' % (hero, u' '.join(kept))
        return u'\n'.join(line for line in lines if not self.re_DrawLine.match(line))

    def drawOnTurn(self, handText):
        """Move the draw from the end of the flop to the start of the turn."""
        head, mark, turn = handText.partition(u'*** TURN ***')
        if not mark:
            return handText
        flop = head.rfind(u'*** FLOP ***')
        lines = head[flop:].split(u'\n')
        draw = [l for l in lines if self.re_DrawLine.match(l) or self.re_DealtTo.match(l)]
        street, nl, play = turn.partition(u'\n')
        return (head[:flop] + u'\n'.join(l for l in lines if l not in draw)
                + mark + street + nl + u''.join(l + u'\n' for l in draw) + play)

    def heroStud(self, handText):
        """Phenom lists all the hero's stud cards on every street, down cards
        then up cards: 'Dealt to X [Td Qd] [Th 2d 4s]', and on 7th street
        'Dealt to X [Td Qd 7h] [Th 2d 4s 7d]'. PokerStars, which fpdb reads,
        gives the cards held before and then the new card:
        'Dealt to X [Td Qd Th 2d] [4s]'.
        When the betting ends in an all-in before 7th street, the hero's later
        cards are only in the hero's last 'shows' line: deal them on the
        streets PokerStars would show, so the hero holds all seven."""
        out, held, hero = [], None, None
        for line in handText.split(u'\n'):
            m = self.re_DealtStud.match(line)
            if m:
                cards = m.group('DOWN').split(u' ') + m.group('UP').split(u' ')
                if held is not None:
                    new = [c for c in cards if c not in held]
                    if not new:   # the hero has folded
                        continue
                    line = u'Dealt to %s [%s] [%s]' % (m.group('PNAME'), u' '.join(held), u' '.join(new))
                    held = held + new
            else:
                m = self.re_DealtTo.match(line)
                if m and held is None:
                    hero, held = m.group('PNAME'), m.group('CARDS').split(u' ')
            if line.startswith(u'*** SHOW DOWN ***') and hero is not None:
                shown = [l for l in handText.split(u'\n') if l.startswith(hero + u': shows [')]
                if shown:
                    cards = shown[-1][len(hero + u': shows ['):].split(u']')[0].split(u' ')
                    if cards[:len(held)] == held:
                        for card in cards[len(held):7]:
                            out.append(u'*** %s ***' % self.studStreets[len(held)])
                            out.append(u'Dealt to %s [%s] [%s]' % (hero, u' '.join(held), card))
                            held = held + [card]
            out.append(line)
        return u'\n'.join(out)

    studStreets = {3: u'4th STREET', 4: u'5th STREET', 5: u'6th STREET', 6: u'RIVER'}

    def heroDraws(self, handText):
        """'X: discards 2 cards [a b]' + 'X: draws [c d]' -> PokerStars' 'Dealt to X [kept] [c d]'."""
        lines, out, hero, held, discarded = handText.split(u'\n'), [], None, None, {}
        for line in lines:
            m = self.re_DealtTo.match(line)
            if m and held is None:
                hero, held = m.group('PNAME'), m.group('CARDS').split(u' ')
                out.append(line)
                continue
            m = self.re_Discard.match(line)
            if m and m.group('PNAME') == hero and held is not None:
                discarded = m.group('CARDS').split(u' ')
                out.append(line)
                continue
            m = self.re_Draws.match(line)
            if m and m.group('PNAME') == hero and held is not None:
                new = m.group('CARDS').split(u' ')
                kept = [c for c in held if c not in discarded]
                out.append(u'Dealt to %s [%s] [%s]' % (hero, u' '.join(kept), u' '.join(new)))
                held, discarded = kept + new, []
                continue
            if m:   # another player's draw: the count is already on the discard line
                continue
            if re.match(u'^.+?: draws \d+ cards?\s*$', line):
                continue
            out.append(line)
        return u'\n'.join(out)

    def readAntes(self, hand):
        """Phenom's antes are dead money: heads-up the small blind antes the small
        blind and the big blind antes the big blind, and the site keeps both
        (the totals and the winner's amount say so). fpdb would hand the
        difference back as an uncalled ante, so the antes are not marked as antes
        in the pot; they stay in the pot as common money."""
        PokerStars.readAntes(self, hand)
        for player in hand.pot.antes:
            hand.pot.antes[player] = 0

    def readCollectPot(self, hand):
        PokerStars.readCollectPot(self, hand)
        if not hand.collectees and self.re_ShowdownWinner.search(hand.handText):
            # Hands before May 2026 in stud and draw games end at the showdown
            # without saying who won, though every hand is shown and the total
            # and rake are there. Award the pots from the shown hands
            # (DerivedStats.awardPots, run by totalPot), with the site's rake.
            if DerivedStats.pokereval is None:
                raise FpdbHandPartial(_("Phenom hand %s: the showdown has no winner") % hand.handid)
            hand.adjustCollected = True
            m = self.re_Total.search(hand.handText)
            if m and m.group('RAKE'):
                hand.rakes['rake'] = Decimal(self.clearMoneyString(m.group('RAKE')))

    @staticmethod
    def sidePots(pot):
        """Work out the side pots again, as Pot.end() does, after money that
        fpdb returned as uncalled was put back in the pot."""
        pots, commits = [], sorted([(v, k) for (k, v) in pot.committed.items() if v > 0])
        while commits:
            live = [(v, k) for (v, k) in commits if k in pot.contenders]
            if not live:
                break
            v1 = live[0][0]
            pots.append((sum([min(v, v1) for (v, k) in commits]), set(k for (v, k) in commits if k in pot.contenders)))
            commits = [(v - v1, k) for (v, k) in commits if v - v1 > 0]
        pot.pots = pots

    def getRake(self, hand):
        """Hands before May 2026 do not always hand back a bet nobody called:
        often there is no 'Uncalled bet' line and the bet is in the winner's
        collected amount, and sometimes the site keeps part of it in the pot.
        fpdb returns every uncalled bet. When the site's own numbers add up
        (collected + rake = total pot), put back in the pot what the site kept."""
        if hand.adjustCollected and not hand.collectees:
            # awardPots could not score the showdown (a hand not shown in full)
            raise FpdbHandPartial(_("Phenom hand %s: the showdown has no winner") % hand.handid)
        m = self.re_Total.search(hand.handText)
        if m and hand.totalpot is not None:
            total = Decimal(self.clearMoneyString(m.group('POT')))
            rake = Decimal(self.clearMoneyString(m.group('RAKE'))) if m.group('RAKE') else Decimal(0)
            kept = total - hand.totalpot
            if kept > 0 and hand.totalcollected + rake == total:
                for player in sorted(hand.pot.returned):
                    back = min(hand.pot.returned[player], kept)
                    if back > 0:
                        hand.pot.returned[player] -= back
                        hand.pot.committed[player] += back
                        kept -= back
                if kept == 0:
                    hand.totalpot = total
                    self.sidePots(hand.pot)
            elif hand.totalcollected + rake > total:
                # A site bug in some side-pot hands: the collected amounts add up
                # to more than the site's own total pot. Classify, don't guess.
                raise FpdbHandPartial(_("Phenom hand %s: collected %s is more than the site's total pot %s")
                                      % (hand.handid, hand.totalcollected, total))
        PokerStars.getRake(self, hand)
