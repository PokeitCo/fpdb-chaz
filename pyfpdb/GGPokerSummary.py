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

"""Tournament summaries of GGPoker ("Game Summary" in PokerCraft). One file is one tournament:

  Tournament #100000001, Mini Heater $2.50 [Bounty Turbo], Hold'em No Limit
  Buy-in: $1.12+$0.12+$1.2
  2805 Players
  Total Prize Pool: $6,507.6
  Tournament started 2023/09/22 04:00:00
  516th : Hero, $4.95
  You finished the tournament in 516th place.
  You received a total of $4.95.

The buy-in is prize pool + fee + bounty: 2805 x (1.12 + 1.2) is the prize pool above.
Somebody who came in again: "You made 1 re-entries and received a total of $4.95.", the
total of all entries. Each one costs what the first did, so they are stored as rebuys.
Lines in any other wording (tickets, chips won in the first part of a
Flip & Go) are an error, because no example has been seen yet.
"""

import L10n
_ = L10n.get_translation()

import datetime
import re
from decimal_wrapper import Decimal

import GGPokerToFpdb
from Exceptions import FpdbParseError
from HandHistoryConverter import *
from TourneySummary import *


class GGPokerSummary(TourneySummary):
    currencies = {u'$': 'USD', u'\xa5': 'CNY'}

    re_Identify = re.compile(u'^[\\s\ufeff]*Tournament\\s#\\d+,\\s[^\\n]+\\n\\s*Buy-in:\\s[^\\n]+\\n\\s*[\\d,]+\\sPlayers\\s*\\n\\s*Total\\sPrize\\sPool:')

    re_TourneyInfo = re.compile(u"""
        ^[\\s\ufeff]*Tournament\\s\\#(?P<TOURNO>\\d+),\\s(?P<TOURNAME>[^\\n]+),\\s(?P<GAME>Hold'em|ShortDeck|Omaha|PLO-5|PLO-6|PLO)\\s(?P<LIMIT>No\\sLimit|Pot\\sLimit)\\s*\\n
        \\s*Buy-in:\\s(?P<CURRENCY>[$\xa5])(?P<BUYIN>[\\d.,]+)(\\+[$\xa5](?P<FEE>[\\d.,]+))?(\\+[$\xa5](?P<BOUNTY>[\\d.,]+))?\\s*\\n
        \\s*(?P<ENTRIES>[\\d,]+)\\sPlayers\\s*\\n
        \\s*Total\\sPrize\\sPool:\\s[$\xa5](?P<PRIZEPOOL>[\\d.,]+)\\s*\\n
        \\s*Tournament\\sstarted\\s(?P<DATETIME>\\d{4}/\\d\\d/\\d\\d\\s\\d\\d?:\\d\\d:\\d\\d)\\s*\\n
        \\s*(?P<RANK>\\d+)(st|nd|rd|th)\\s:\\s(?P<PNAME>[^\\n]+),\\s([$\xa5][\\d.,]+|0\\schips)\\s*\\n
        \\s*You\\sfinished\\sthe\\stournament\\sin\\s(?P=RANK)(st|nd|rd|th)\\splace\\.\\s*\\n
        \\s*You\\s(made\\s(?P<REENTRIES>\\d+)\\sre-entr(y|ies)\\sand\\s)?received\\sa\\stotal\\sof\\s([$\xa5](?P<WINNINGS>\\d[\\d,]*(\\.\\d+)?)|0\\schips)\\.\\s*$""", re.VERBOSE)

    codepage = ("utf8", "cp1252")

    @staticmethod
    def getSplitRe(self, head):
        return re.compile(u'\\s*\\n[\\s\ufeff]*(?=Tournament\\s#\\d+,\\s)')

    def parseSummary(self):
        m = self.re_TourneyInfo.search(self.summaryText.replace(u'\r\n', u'\n'))
        if m is None:
            log.error(_("GGPokerSummary.parseSummary: '%s'") % self.summaryText[0:500])
            raise FpdbParseError
        mg = m.groupdict()

        self.siteId = GGPokerToFpdb.GGPoker.siteId
        self.tourNo = mg['TOURNO']
        self.tourneyName = mg['TOURNAME']
        self.gametype['category'] = GGPokerToFpdb.GGPoker.games[mg['GAME']][1]
        self.gametype['limitType'] = GGPokerToFpdb.GGPoker.limits[mg['LIMIT']]

        self.koBounty = self.cents(mg['BOUNTY'])
        self.isKO = self.koBounty > 0
        self.buyin = self.cents(mg['BUYIN']) + self.koBounty
        self.fee = self.cents(mg['FEE'])
        self.currency = self.currencies[mg['CURRENCY']]
        self.buyinCurrency = self.currency if self.buyin + self.fee else 'FREE'
        self.entries = int(mg['ENTRIES'].replace(',', ''))
        self.prizepool = self.cents(mg['PRIZEPOOL'])

        # GG writes the player's own clock and not which one, so it is read like a
        # hand whose file name doesn't tell (GGPokerToFpdb.readHandInfo)
        self.startTime = datetime.datetime.strptime(mg['DATETIME'], "%Y/%m/%d %H:%M:%S")
        self.startTime = HandHistoryConverter.changeTimezone(self.startTime, "ET", "UTC")

        self.hero = mg['PNAME']
        again = int(mg['REENTRIES'] or 0) or None
        if again:
            self.isReEntry = self.isRebuy = True
            self.rebuyCost = self.buyin + self.fee
        self.addPlayer(int(mg['RANK']), self.hero, self.cents(mg['WINNINGS']), self.currency, again, None, None)

    def cents(self, money):
        """'$0.047' is 4.7 cents: rounded, as the database counts in whole cents"""
        return int((100 * Decimal((money or '0').replace(',', ''))).quantize(Decimal('1')))
