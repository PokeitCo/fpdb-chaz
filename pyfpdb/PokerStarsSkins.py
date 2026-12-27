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

"""Rooms that write nearly the PokerStars layout, under their own name.

PokerStarsToFpdb.processHand passes each hand through toStars(), which rewrites
the lines these rooms word their own way. A hand with any other header is
returned as it is. The headers seen so far:

  ClubGG Hand #N:  Bomb Pot 5 Card Omaha Pot Limit (¥2.5/¥5 - Ante ¥2 CNY) - 2026/11/08 8:31:47 UTC
  PPPoker Hand #N:  Tournament #N, $5 USD Hold'em No Limit - Level  (100/200 - Ante 25) - ... UTC
  Pokerrr2 Hand #N:  Hold'em No Limit ($20/$40 USD) - 2025/06/07 17:20:28 UTC
      Club apps. Each street line carries the rake so far, '{Rake: ¥13.81}'.
  1WinPoker Hand #N:  Hold'em No Limit (0.15 $/0.30 $) - 2025/03/10 15:42:05 UTC
  BetPlay Hand #N:  Hold'em No Limit ($500/$1,000) - 2024/04/26 14:05:58 UTC
  Poker Hand #N:  Hold'em No Limit (0.15 $/0.30 $) - 2025/01/13 17:49:52 UTC
      Rooms on EvenBet's software (also PokerPlanets, StockPoker, Weplay), stored
      under one site. Older hands have no room name: the currency sign after the
      amount tells them from GGPoker's. BetPlay is Colombian: its $ is the peso.
  Winning Poker Network Hand #N:  Hold'em No Limit ($10/$20 USD) - 2025/05/15 6:15:22 UTC
      Made by a hand grabber, from hands of the rooms WinningToFpdb reads.
  Winamax Hand #N: Omaha Pot Limit (€5/€10 EUR) - 2026/04/07 5:06:07 UTC
      Also rewritten by another program, with the rake on each street line. Winamax's own
      hands start with 'Winamax Poker - ' and are read by WinamaxToFpdb.
  BetRivers Poker Hand #N: Tournament #N, $5.00 ($4.58 + $0.42), Hold'em No Limit Level II (60/120) - 2025/08/01 18:17 EDT
      The seat line marks the hero with '[hero]'. Cards that other players showed
      are also listed as if they had been dealt to the reader.
"""

import re
from decimal_wrapper import Decimal

EVENBET = u'1WinPoker|BetPlay|PokerPlanets|StockPoker|Weplay'
NAMES   = u'WinningPoker|Winamax|ClubGG|PPPoker|Pokerrr2|BetRivers|EvenBet|' + EVENBET

# What PokerStarsToFpdb.re_Identify needs to know these hands by
IDENTIFY = (u'(?:Winning\\sPoker\\sNetwork|WinningPoker|Winamax|ClubGG|PPPoker|Pokerrr2|BetRivers(?:\\sPoker)?|EvenBet|' + EVENBET + u')\\sHand\\s\\#\\d+:'
            u'|(?<!\\S)Poker\\sHand\\s\\#\\d+:\\s+[^\\n(]*\\([\\d.,]+\\s[$\u20ac]/')

# (site name, site id) by the name in the header
SITES = {u'ClubGG'    : ('ClubGG', 34),
         u'PPPoker'   : ('PPPoker', 35),
         u'Pokerrr2'  : ('Pokerrr2', 36),
         u'EvenBet'   : ('EvenBet', 37),
         u'BetRivers' : ('BetRivers', 38),
         u'Winamax'   : ('Winamax', 15),
         u'WinningPoker' : ('WinningPoker', 24)}
for name in EVENBET.split(u'|'):
    SITES[name] = SITES[u'EvenBet']

re_Header     = re.compile(u'^[\ufeff\\s]*(?P<SITE>Winning(?=\\sPoker\\sNetwork)|ClubGG|PPPoker|Pokerrr2|BetRivers(?=\\sPoker)|Poker(?=\\sHand\\s\\#\\d+:\\s+[^\\n(]*\\([\\d.,]+\\s[$\u20ac]/)|'
                           + EVENBET + u')(\\sPoker(\\sNetwork)?)?\\sHand\\s\\#(?P<HID>\\d+):\\s+(Bomb\\sPot\\s+)?(?P<REST>[^\\n]*)')
# Club apps that PokerStarsToFpdb.re_GameInfo knows by name. The same tool writes hands under
# other names too: they all have the time in UTC, and PokerStars itself writes ET
re_ClubHeader = re.compile(u'^(?P<HEAD>[\ufeff\\s]*(?:(?:PokerMaster|PokerBros|PokerBROS|SupremaPoker|MPLPoker)\\sHand\\s\\#\\d+:'
                           u'|\\w+\\sHand\\s\\#\\d+:(?=[^\\n]*\\d\\sUTC\\s*\\n))\\s+)(?:Bomb\\sPot\\s+)?')
re_BlindRaise = re.compile(u'^(?P<PNAME>.+): posts small & big blinds (?P<REST>[$\u20ac\xa5\u20b9]?(?P<AMT>[\\d.,]+) and is all-in[ \\t]*)$', re.MULTILINE)
re_SignAfter  = re.compile(u'(?<=[ (/])(?P<AMT>\\d[\\d.,]*) (?P<SIGN>[$\u20ac])(?=[\\s)/]|$)', re.MULTILINE)
re_Comma      = re.compile(u'(?<=\\d),(?=\\d{3})')
re_FlatBuyIn  = re.compile(u'^(Tournament #\\d+, )([$\u20ac\xa5][\\d.]+)(?= [A-Z]{3} )')
re_RakeSoFar  = re.compile(u'[ \\t]*\\{Rake:[^}\\n]*\\}')
re_ShowDown   = re.compile(u'^\\*\\*\\* ((FIRST|SECOND) )?SHOW ?DOWN \\*\\*\\*', re.MULTILINE)
re_TableNote  = re.compile(u"^(Table '.*'(?:\\(\\d+\\))? \\d+-max )\\((?:Real )?Money(?: \\d+)?\\) ", re.MULTILINE)
re_Collected  = re.compile(u'^.+ collected [$\u20ac\xa5\u20b9]?(?P<AMT>[\\d.,]+)(?= from )', re.MULTILINE)
re_Blind      = re.compile(u'^.+: posts (?:small|big) blind [$\u20ac\xa5]?(?P<AMT>[\\d.,]+)', re.MULTILINE)
re_Post       = re.compile(u'^(?P<PNAME>.+): posts (?P<WHAT>the ante|small blind|big blind) (?P<SIGN>[^\\d\\s]?)(?P<AMT>[\\d.,]+)[ \\t]*\\n', re.MULTILINE)
re_BetOrBack  = re.compile(u'^(?:.+: (?:bets|calls|raises) |Uncalled bet )', re.MULTILINE)
re_Total      = re.compile(u'^Total pot [$\u20ac\xa5]?(?P<POT>[\\d.,]+) \\| Rake [$\u20ac\xa5]?(?P<AMT>[\\d.,]*[1-9][\\d.,]*)', re.MULTILINE)
re_SeatWon    = re.compile(u'^(?P<HEAD>Seat \\d+: .+?) (?:and won|collected) \\([$\u20ac\xa5\u20b9]?(?P<AMT>[\\d.,]+)\\)', re.MULTILINE)

re_RiversHeader = re.compile(u"""
    ^(Tournament\\s\\#(?P<TOURNO>\\d+),\\s[$][\\d.]+\\s\\((?P<BUYIN>[^)]+)\\),\\s)?
    (?P<GAME>.+?\\sLimit)\\s(Level\\s(?P<LEVEL>[IVXLC\\d]+)\\s)?\\((?P<BLINDS>[^)]+)\\)\\s-\\s
    (?P<TIME>\\d{4}/\\d\\d/\\d\\d\\s\\d+:\\d\\d)\\sE[SD]T\\s*$""", re.VERBOSE)
re_RiversHero   = re.compile(u'^Seat \\d+: (?P<PNAME>.+) \\([^()]*\\) \\[hero\\]', re.MULTILINE)
re_RiversSeat   = re.compile(u'^(Seat \\d+: .+ in chips[^()\\n]*\\))( \\[hero\\]| joined table and is sitting out)+[ \\t]*$', re.MULTILINE)
re_RiversShows  = re.compile(u'^(.+?) shows (\\[[^\\]]*\\]) for (.*)$', re.MULTILINE)
re_RiversMucks  = re.compile(u'^(.+?) mucks hand', re.MULTILINE)
re_RiversDealt  = re.compile(u'^Dealt to (?P<PNAME>.+) \\[[^\\]]*\\][ \\t]*\\n', re.MULTILINE)
re_RiversWon    = re.compile(u'^(Seat \\d+: .+ and won) ([$]?[\\d.,]+)', re.MULTILINE)


def toStars(handText):
    """One hand in the PokerStars layout, or the text itself when it is not one of these rooms'."""
    m = re_Header.match(handText)
    if m:
        return _room(m, handText[m.end():])
    m = re_ClubHeader.match(handText)
    if m:
        text = m.group('HEAD') + _mucked(_bombPot(_blindRaise(re_RakeSoFar.sub(u'', handText[m.end():]))))
        return handText if text == handText else text
    return handText


def _room(m, body):
    site, rest = m.group('SITE'), m.group('REST').strip()
    if site == u'BetRivers':
        rest, body = _betRivers(rest, body)
    elif site in (u'Poker', u'Winning'):
        site = {u'Poker': u'EvenBet', u'Winning': u'WinningPoker'}[site]
    if SITES[site][0] == 'EvenBet':
        rest, body = [re_SignAfter.sub(u'\\g<SIGN>\\g<AMT>', text) for text in (rest, body)]
        rest = re_Comma.sub(u'', rest)
        body = re_TableNote.sub(u'\\1', body)
    rest = re_FlatBuyIn.sub(u'\\1\\2+0', re.sub(u'\\s+', u' ', rest))
    body = re_RakeSoFar.sub(u'', body)
    body = re_ShowDown.sub(u'*** SHOW DOWN ***', _bombPot(_blindRaise(body)))
    return u'%s Hand #%s: %s%s' % (site, m.group('HID'), rest, _summary(body))


def amount(m):
    return Decimal(m.group('AMT').replace(u',', u'').rstrip(u'.'))


def _summary(body):
    """PokerStarsToFpdb takes the winnings from the summary when it has any. These
    summaries can leave out a winner who mucked: then only the 'collected' lines count."""
    play, mark, summary = body.partition(u'*** SUMMARY ***')
    collected = sum([amount(m) for m in re_Collected.finditer(play)])
    rake = re_Total.search(summary)
    winners = [m.group(0).rpartition(u' collected ')[0] for m in re_Collected.finditer(play)]
    if (collected and u'FLOP ***' not in play and not re_BetOrBack.search(play)
            and u'\n%s: posts big blind ' % winners[0] in play):
        # Everybody folded to the big blind, who gets the part nobody called back
        blinds = sorted([amount(m) for m in re_Blind.finditer(play)])
        back = blinds[-1] - (blinds[-2] if len(blinds) > 1 else 0) if blinds else 0
        play = re_Collected.sub(lambda m: m.group(0)[:-len(m.group('AMT'))] + str(collected - back), play, 1)
        summary = re_SeatWon.sub(u'\\g<HEAD>', summary)
    elif rake and collected == amount(rake) + Decimal(rake.group('POT').replace(u',', u'')):
        # Weplay and StockPoker give what the winners won before the rake came out of it
        # (the next hand's stacks show it): each winner pays a share of the rake
        left = [amount(rake), collected]
        def payRake(m):
            won = amount(m)
            if not won:
                return m.group(0)
            share = (left[0] * won / left[1]).quantize(Decimal('0.01'))
            left[0], left[1] = left[0] - share, left[1] - won
            return m.group(0)[:-len(m.group('AMT'))] + str(won - share)
        play = re_Collected.sub(payRake, play)
        summary = re_SeatWon.sub(u'\\g<HEAD>', summary)
    elif collected and collected != sum([amount(m) for m in re_SeatWon.finditer(summary)]):
        summary = re_SeatWon.sub(u'\\g<HEAD>', summary)
    return play + mark + summary


def _bombPot(body):
    """PokerMaster takes the blinds out of the antes of a bomb pot: antes of $70, $60 and
    $80 beside blinds of $10 and $20. Everybody paid the same, so all of it is ante."""
    posts, mark, play = body.partition(u'*** HOLE CARDS ***')
    if re.search(u': (?:folds|checks|calls|bets|raises)', play.partition(u'FLOP ***')[0]):
        return body
    antes, blinds = {}, {}
    for m in re_Post.finditer(posts):
        paid = antes if m.group('WHAT') == u'the ante' else blinds
        paid[m.group('PNAME')] = paid.get(m.group('PNAME'), 0) + amount(m)
    each = set([ante + blinds.get(pname, 0) for pname, ante in antes.items()])
    if not blinds or set(blinds) - set(antes) or len(each) != 1:
        return body
    each = each.pop()
    def allAnte(m):
        if m.group('WHAT') != u'the ante':
            return u''
        return u'%s: posts the ante %s%s\n' % (m.group('PNAME'), m.group('SIGN'), each)
    return re_Post.sub(allAnte, posts) + mark + play


def _blindRaise(body):
    """An all-in before the cards are dealt is written as 'posts small & big blinds $3000
    and is all-in'. All of it is live, like a straddle."""
    blinds = sum([amount(m) for m in re_Blind.finditer(body)])
    def straddle(m):
        if amount(m) <= blinds:
            return m.group(0)
        return u'%s: posts straddle %s' % m.group('PNAME', 'REST')
    return re_BlindRaise.sub(straddle, body)


def _mucked(body):
    """The summary without its winnings, when they are not all of what was collected: it
    can leave out a winner who mucked. A summary with no winnings is left as it is."""
    play, mark, summary = body.partition(u'*** SUMMARY ***')
    collected = sum([amount(m) for m in re_Collected.finditer(play)])
    won = sum([amount(m) for m in re_SeatWon.finditer(summary)])
    if won and collected > won:
        summary = re_SeatWon.sub(u'\\g<HEAD>', summary)
    return play + mark + summary


def _betRivers(rest, body):
    m = re_RiversHeader.match(rest)
    if m:
        rest = u''
        if m.group('TOURNO'):
            rest = u'Tournament #%s, %s USD ' % (m.group('TOURNO'), m.group('BUYIN').replace(u' ', u''))
        rest += m.group('GAME') + u' '
        if m.group('TOURNO'):
            rest += u'- Level %s ' % (m.group('LEVEL') or u'I')
        rest += u'(%s) - %s:00 ET' % (m.group('BLINDS'), m.group('TIME'))
    hero = re_RiversHero.search(body)
    if hero:
        body = re_RiversDealt.sub(lambda d: d.group(0) if d.group('PNAME') == hero.group('PNAME') else u'', body)
    body = re_RiversSeat.sub(u'\\1', body)
    body = re_RiversShows.sub(u'\\1: shows \\2 (\\3)', body)
    body = re_RiversMucks.sub(u'\\1: mucks hand', body)
    return rest, re_RiversWon.sub(lambda w: u'%s (%s)' % w.groups(), body)
