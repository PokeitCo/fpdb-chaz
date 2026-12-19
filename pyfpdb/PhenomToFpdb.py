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
- Hands from before May 2026 write the hero's draws as repeated
  'Dealt to X [whole hand]' lines, and leave out the street markers between the
  draws. Those hands keep their betting on one street.
"""

import L10n
_ = L10n.get_translation()

import re
from HandHistoryConverter import *
from PokerStarsToFpdb import PokerStars
from decimal_wrapper import Decimal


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
                      'Badeucy' : ('draw', 'badeucey'),
             })

    re_Identify = re.compile(u'Phenom\sPoker\sHand\s\#[0-9a-f]+:')

    # PokerStars' header regex, for 'Phenom Poker Hand #N:' (after the ids are rewritten)
    re_GameInfo = re.compile(
        PokerStars.re_GameInfo.pattern.replace(
            u'(?P<SITE>PokerStars|', u'(?P<SITE>Phenom\\sPoker|PokerStars|', 1).replace(
            u'(?P<GAME>', u'(?P<GAME>A\\-5\\sTriple\\sDraw|Badeucy|', 1),
        PokerStars.re_GameInfo.flags)

    re_Header   = re.compile(u'^Phenom\sPoker\sHand\s\#(?P<HID>[0-9a-f]+):\s+'
                             u'(Tournament\s\#(?P<TOURNO>[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}),\s)?')
    re_ZeroCall = re.compile(u'^(?P<PNAME>.+?): calls (\$|)0(\.00)?\s*$', re.MULTILINE)
    re_Discard  = re.compile(u'^(?P<PNAME>.+?): discards \d+ cards? \[(?P<CARDS>[^\]]+)\]\s*$')
    re_Draws    = re.compile(u'^(?P<PNAME>.+?): draws \[(?P<CARDS>[^\]]+)\]\s*$')
    re_DealtTo  = re.compile(u'^Dealt to (?P<PNAME>.+?) \[(?P<CARDS>[^\]]+)\]\s*$')

    re_Total    = re.compile(u'^Total pot (\$|)(?P<POT>[,.0-9]+)( \| Rake (\$|)(?P<RAKE>[,.0-9]+))?', re.MULTILINE)
    re_ShowdownWinner = re.compile(u'^\*\*\* SHOW DOWN \*\*\*', re.MULTILINE)

    @staticmethod
    def tourneyNo(uuid):
        """The integer fpdb stores for a Phenom tournament UUID."""
        return int(uuid.replace(u'-', u'')[:15], 16)

    def processHand(self, handText):
        return PokerStars.processHand(self, self.toStars(handText))

    def toStars(self, handText):
        """Rewrite one Phenom hand into the PokerStars layout."""
        m = self.re_Header.match(handText)
        if m:
            head = u'Phenom Poker Hand #%d: ' % int(m.group('HID'), 16)
            if m.group('TOURNO'):
                head += u'Tournament #%d, ' % self.tourneyNo(m.group('TOURNO'))
            handText = head + handText[m.end():]
        first, nl, rest = handText.partition(u'\n')
        first = first.replace(u'2-7 Triple Draw ', u'Triple Draw 2-7 Lowball ')
        first = first.replace(u'2-7 Single Draw ', u'Single Draw 2-7 Lowball ')
        handText = first + nl + rest
        handText = self.re_ZeroCall.sub(u'\\g<PNAME>: checks', handText)
        if u'*** DEALING HANDS ***' in handText:
            handText = self.heroDraws(handText)
        return handText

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
            # without saying who won: there is nothing to store as the result.
            raise FpdbHandPartial(_("Phenom hand %s: the showdown has no winner") % hand.handid)

    def getRake(self, hand):
        """Hands before May 2026 do not always hand back a bet nobody called:
        often there is no 'Uncalled bet' line and the bet is in the winner's
        collected amount, and sometimes the site keeps part of it in the pot.
        fpdb returns every uncalled bet. When the site's own numbers add up
        (collected + rake = total pot), put back in the pot what the site kept."""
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
            elif hand.totalcollected + rake > total:
                # A site bug in some side-pot hands: the collected amounts add up
                # to more than the site's own total pot. Classify, don't guess.
                raise FpdbHandPartial(_("Phenom hand %s: collected %s is more than the site's total pot %s")
                                      % (hand.handid, hand.totalcollected, total))
        PokerStars.getRake(self, hand)
