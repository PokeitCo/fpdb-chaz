#!/usr/bin/env python
# -*- coding: utf-8 -*-
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU Affero General Public License as published by
#    the Free Software Foundation, version 3 of the License.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU General Public License for more details.
#
#    You should have received a copy of the GNU Affero General Public License
#    along with this program.  If not, see <http://www.gnu.org/licenses/>.
#    In the "official" distribution you can find the license in agpl-3.0.txt.
########################################################################

"""Betclic's own client.

Betclic left iPoker in January 2025. Its own client writes each hand as a header of
'Name: value' lines, then the players and the play:

    *** HEADER ***
    Site: Betclic.fr
    Game Mode: Cash Game                (or Spin, or Tournament)
    ...
    *** PLAYERS ***
    Seat 3: Player3 (810) [BTN SB Hero]
    *** HOLE CARDS ***
    Player2: [Jh Ts]                    (every hand that was shown later, not only the hero's)
    *** PRE-FLOP ***
    09:58:46 - Player3: Posts SB 20

Things to know:

- Hand, game and table ids are ULIDs: 26 characters, 48 bits of time in milliseconds and
  80 random bits. fpdb stores hand and tournament ids as integers of 63 bits, so they get
  the time and the last 15 random bits (ulidNo). ULIDs made in the same millisecond can
  differ in the last bits only, so the first random bits won't do.
- What a player wins includes their own uncalled bet, and so does the total pot, but only
  when the hand ended because the others folded.
- The buy-in is one amount, without the fee.
- In a knockout tournament the seat lines have the bounties. The header doesn't give the
  starting bounty.

Based on BetclicToFpdb.py of fpdb-3, https://github.com/jejellyroll-fr/fpdb-3 (AGPL-3.0-or-later).
"""

import L10n
_ = L10n.get_translation()

import re
import datetime
from HandHistoryConverter import *
from decimal_wrapper import Decimal


class Betclic(HandHistoryConverter):

    sitename = "Betclic"
    filetype = "text"
    codepage = ("utf8", "cp1252")
    siteId   = 40  # Needs to match id entry in Sites database
    sym      = {'EUR': u'\u20ac', 'USD': u'\\$', 'T$': u'', 'play': u''}

    currencies = {u'\u20ac': 'EUR', u'$': 'USD'}
    limits     = {'NL': 'nl', 'PL': 'pl', 'PLO': 'pl', 'FL': 'fl'}
    # by the number of hole cards: the header only says 'Omaha'
    omahas     = {4: 'omahahi', 5: '5_omahahi', 6: '6_omahahi'}

    re_Identify   = re.compile(u'\\*\\*\\* HEADER \\*\\*\\*\\s+Site: Betclic')
    # Not every hand has the '------------' line after it
    re_SplitHands = re.compile(u'\\s*\\n(?:-{3,}[ ]*\\n\\s*)?(?=\\*\\*\\* HEADER \\*\\*\\*)')

    re_Header     = re.compile(u'\\*\\*\\* HEADER \\*\\*\\*(?P<FIELDS>.+?)\\*\\*\\* PLAYERS \\*\\*\\*', re.DOTALL)
    re_Field      = re.compile(u'^(?P<KEY>[^:\\n]+): (?P<VALUE>.*?)[ ]*$', re.MULTILINE)
    re_GameType   = re.compile(u"^(?P<LIMIT>NL|PLO|PL|FL) (?P<GAME>Texas Hold'em|Hold'em|Omaha)$")
    re_Blinds     = re.compile(u'^(?P<CUR>[\u20ac$])?(?P<SB>[,.\\d]+)/[\u20ac$]?(?P<BB>[,.\\d]+)$')
    re_BuyIn      = re.compile(u'(?P<CUR1>[\u20ac$])?(?P<AMT>\\d[,.\\d]*)(?P<CUR2>[\u20ac$])?')
    re_Ulid       = re.compile(u'^[0-7][0-9A-HJKMNP-TV-Z]{25}$')
    re_DateTime   = re.compile(u'^(?P<TIME>\\d{4}-\\d\\d-\\d\\d \\d\\d:\\d\\d:\\d\\d) \\(UTC\\)$')
    re_Max        = re.compile(u'(?P<MAX>\\d+) [Mm]ax\\b')
    re_PlayerInfo = re.compile(u'^Seat (?P<SEAT>\\d+): (?P<PNAME>.+) \\([\u20ac$]?(?P<CASH>[,.\\d]+)'
                               u'(, [\u20ac$]?(?P<BOUNTY>[,.\\d]+) bounty)?\\)( \\[(?P<TAGS>[A-Za-z ]+)\\])?[ ]*$', re.MULTILINE)
    re_HoleCards  = re.compile(u'^(?P<PNAME>.+): \\[(?P<CARDS>[^\\]\\n]+)\\][ ]*$', re.MULTILINE)
    re_Streets    = re.compile(u'\\*\\*\\* HOLE CARDS \\*\\*\\*(?P<PREFLOP>.+?)'
                               u'(\\*\\*\\* FLOP \\*\\*\\*(?P<FLOP>.+?))?'
                               u'(\\*\\*\\* TURN \\*\\*\\*(?P<TURN>.+?))?'
                               u'(\\*\\*\\* RIVER \\*\\*\\*(?P<RIVER>.+?))?'
                               u'\\*\\*\\* (SHOWDOWN|SUMMARY) \\*\\*\\*', re.DOTALL)
    re_Board      = re.compile(u'^ *\\[(?P<CARDS>[^\\]\\n]+)\\]')
    re_Action     = re.compile(u'^\\d\\d:\\d\\d:\\d\\d - (?P<PNAME>.+): (?P<ATYPE>Folds|Checks|Calls|Bets|Raises to|'
                               u'Posts SB|Posts BB|Posts Ante)( [\u20ac$]?(?P<BET>[,.\\d]+))?( and is all-in)?[ ]*$', re.MULTILINE)
    re_Shows      = re.compile(u'^(?P<PNAME>.+) shows \\[(?P<CARDS>[^\\]\\n]+)\\]( \\((?P<STRING>[^)\\n]+)\\))?', re.MULTILINE)
    re_CollectPot = re.compile(u'^(?P<PNAME>.+) wins (main|\\d+\\w\\w side) pot of [\u20ac$]?(?P<POT>[,.\\d]+)[ ]*$', re.MULTILINE)
    re_Bounty     = re.compile(u'^(?P<PNAME>.+?) wins [\u20ac$]?(?P<AMT>[,.\\d]+) for eliminating .+'
                               u' own bounty increases from [\u20ac$]?[,.\\d]+ to [\u20ac$]?(?P<ENDAMT>[,.\\d]+)[ ]*$', re.MULTILINE)
    re_Winner     = re.compile(u'^(?P<PNAME>.+) finished 1st\\b', re.MULTILINE)

    def readSupportedGames(self):
        return [["ring", "hold", "nl"],
                ["ring", "hold", "pl"],
                ["ring", "hold", "fl"],
                ["tour", "hold", "nl"],
                ["tour", "hold", "pl"],
                ["tour", "hold", "fl"]]

    @staticmethod
    def ulidNo(ulid):
        """The integer fpdb stores for a ULID: its time and its last 15 bits."""
        number = 0
        for char in ulid:
            number = number * 32 + '0123456789ABCDEFGHJKMNPQRSTVWXYZ'.index(char)
        return ((number >> 80) << 15) | (number & 0x7FFF)

    def header(self, handText):
        """The header's 'Name: value' lines, as a dictionary."""
        m = self.re_Header.search(handText)
        fields = dict([m.group('KEY', 'VALUE') for m in self.re_Field.finditer(m.group('FIELDS'))]) if m else {}
        for key in ('Hand ID', 'Game ID'):
            if not self.re_Ulid.match(fields.get(key, u'')):
                log.error(_("BetclicToFpdb.header: no %s in '%s'") % (key, handText[0:200]))
                raise FpdbParseError
        return fields

    def determineGameType(self, handText):
        fields = self.header(handText)
        game   = self.re_GameType.match(fields.get('Game Type', u''))
        blinds = self.re_Blinds.match(fields.get('Blinds', u''))
        mode   = fields.get('Game Mode')
        if not game or not blinds or mode not in ('Cash Game', 'Spin', 'Tournament'):
            log.error(_("BetclicToFpdb.determineGameType: '%s'") % handText[0:300])
            raise FpdbParseError

        category = 'holdem'
        if game.group('GAME') == 'Omaha':
            counts = [len(m.group('CARDS').split()) for m in self.re_HoleCards.finditer(handText)]
            category = self.omahas.get(max(counts + [4]))
            if category is None:
                log.error(_("BetclicToFpdb.determineGameType: Omaha with %d cards") % max(counts))
                raise FpdbParseError
        info = {'type'     : 'ring' if mode == 'Cash Game' else 'tour',
                'base'     : 'hold',
                'category' : category,
                'limitType': self.limits[game.group('LIMIT')],
                'sb'       : self.clearMoneyString(blinds.group('SB')),
                'bb'       : self.clearMoneyString(blinds.group('BB'))}
        if info['type'] == 'tour':
            info['currency'] = 'T$'
        elif blinds.group('CUR'):
            info['currency'] = self.currencies[blinds.group('CUR')]
        else:
            log.error(_("BetclicToFpdb.determineGameType: no currency in '%s'") % handText[0:300])
            raise FpdbParseError
        return info

    def readHandInfo(self, hand):
        fields = self.header(hand.handText)
        m = self.re_DateTime.match(fields.get('Date & Time', u''))
        if not m:
            log.error(_("BetclicToFpdb.readHandInfo: '%s'") % hand.handText[0:300])
            raise FpdbParseError
        hand.startTime = datetime.datetime.strptime(m.group('TIME'), "%Y-%m-%d %H:%M:%S")
        hand.startTime = HandHistoryConverter.changeTimezone(hand.startTime, "UTC", "UTC")
        hand.handid    = self.ulidNo(fields['Hand ID'])
        hand.tablename = fields.get('Table ID', u'')
        name = fields.get('Game Name', u'')
        m = self.re_Max.search(name)
        if m:
            hand.maxseats = int(m.group('MAX'))

        if hand.gametype['type'] == 'tour':
            hand.tourNo      = self.ulidNo(fields['Game ID'])
            hand.tourneyName = name
            hand.fee         = 0
            m = self.re_BuyIn.search(fields.get('Buy In', u''))
            amount = Decimal(self.clearMoneyString(m.group('AMT'))) if m else Decimal(0)
            hand.buyin = int(100 * amount)
            if hand.buyin:
                hand.buyinCurrency = self.currencies.get(m.group('CUR1') or m.group('CUR2'), 'EUR')
            else:
                hand.buyinCurrency = 'FREE'
            if fields['Game Mode'] == 'Spin':
                hand.isSng    = True
                hand.maxseats = 3

    def readPlayerStacks(self, hand):
        bounties = []
        for m in self.re_PlayerInfo.finditer(hand.handText):
            tags, bounty = (m.group('TAGS') or u'').split(), m.group('BOUNTY')
            if bounty:
                bounty = self.clearMoneyString(bounty)
                bounties.append(int(100 * Decimal(bounty)))
            hand.addPlayer(int(m.group('SEAT')), m.group('PNAME'), self.clearMoneyString(m.group('CASH')), bounty=bounty)
            if 'Hero' in tags:
                hand.hero = m.group('PNAME')
            if 'BTN' in tags:
                hand.buttonpos = int(m.group('SEAT'))
        if bounties and hand.gametype['type'] == 'tour':
            # The starting bounty is half the buy-in. A smaller one at the table means that
            # it was less, as bounties only grow
            hand.isKO = True
            hand.isProgressive = True
            hand.koBounty = min(bounties + ([hand.buyin / 2] if hand.buyin else []))

    def compilePlayerRegexs(self, hand):
        pass

    def markStreets(self, hand):
        hand.addStreets(self.re_Streets.search(hand.handText))

    def readCommunityCards(self, hand, street):
        # Each street has the whole board
        cards = self.re_Board.search(hand.streets[street]).group('CARDS').split()
        hand.setCommunityCards(street, cards[{'FLOP': 0, 'TURN': 3, 'RIVER': 4}[street]:])

    def readAntes(self, hand):
        for m in self.re_Action.finditer(hand.handText):
            if m.group('ATYPE') == 'Posts Ante':
                hand.addAnte(m.group('PNAME'), self.clearMoneyString(m.group('BET')))

    def readBlinds(self, hand):
        posts = [m.group('PNAME', 'ATYPE', 'BET') for m in self.re_Action.finditer(hand.handText)
                 if m.group('ATYPE') in ('Posts SB', 'Posts BB')]
        small = [pname for (pname, action, bet) in posts if action == 'Posts SB']
        for pname, action, bet in posts:
            bet = self.clearMoneyString(bet)
            if action == 'Posts BB' and pname in small:
                # A player who comes back posts both, and the small blind is dead
                hand.addBlind(pname, 'both', str(Decimal(bet) + Decimal(hand.sb)))
            elif action == 'Posts BB':
                hand.addBlind(pname, 'big blind', bet)
            elif (pname, 'Posts BB') not in [post[:2] for post in posts]:
                hand.addBlind(pname, 'small blind', bet)

    def readBringIn(self, hand):
        pass

    def readButton(self, hand):
        pass   # read with the players

    def readHoleCards(self, hand):
        for m in self.re_HoleCards.finditer(hand.streets['PREFLOP']):
            if m.group('PNAME') == hand.hero:
                hand.addHoleCards('PREFLOP', hand.hero, closed=m.group('CARDS').split(), shown=False, mucked=False, dealt=True)

    def readAction(self, hand, street):
        for m in self.re_Action.finditer(hand.streets[street]):
            pname, action = m.group('PNAME', 'ATYPE')
            amount = self.clearMoneyString(m.group('BET'))
            if action == 'Folds':
                hand.addFold(street, pname)
            elif action == 'Checks':
                hand.addCheck(street, pname)
            elif action == 'Calls':
                hand.addCall(street, pname, amount)
            elif action == 'Bets':
                hand.addBet(street, pname, amount)
            elif action == 'Raises to':
                hand.addRaiseTo(street, pname, amount)

    def readShowdownActions(self, hand):
        pass

    def readTourneyResults(self, hand):
        """Reads knockout bounties and add them to the koCounts dict"""
        if not hand.koBounty:
            return
        won = {}
        for m in self.re_Bounty.finditer(hand.handText):
            pname, end = m.group('PNAME'), 100 * Decimal(self.clearMoneyString(m.group('ENDAMT')))
            won[pname] = won.get(pname, 0) + 100 * Decimal(self.clearMoneyString(m.group('AMT')))
            hand.endBounty[pname] = max(end, hand.endBounty.get(pname, 0))
        m = self.re_Winner.search(hand.handText)
        for pname, amount in won.iteritems():
            if m and m.group('PNAME') == pname:   # the winner also gets their own bounty
                amount += hand.endBounty[pname]
            hand.koCounts[pname] = amount / Decimal(hand.koBounty)

    def readCollectPot(self, hand):
        # The uncalled bet is in the pot when the others folded, but not after an all-in showdown
        paidIn = sum(hand.pot.committed.values()) + sum(hand.pot.common.values())
        total  = self.clearMoneyString(self.header(hand.handText).get('Total Pot', u'0').strip(u'\u20ac$'))
        hand.setUncalledBets(paidIn == Decimal(total))
        for m in self.re_CollectPot.finditer(hand.handText):
            hand.addCollectPot(player=m.group('PNAME'), pot=self.clearMoneyString(m.group('POT')))

    def readShownCards(self, hand):
        shown = set()
        for m in self.re_Shows.finditer(hand.handText):
            shown.add(m.group('PNAME'))
            hand.addShownCards(m.group('CARDS').split(), m.group('PNAME'), shown=True, string=m.group('STRING'))
        for m in self.re_HoleCards.finditer(hand.streets['PREFLOP']):
            if m.group('PNAME') != hand.hero and m.group('PNAME') not in shown:
                hand.addShownCards(m.group('CARDS').split(), m.group('PNAME'), shown=True)

    @staticmethod
    def getTableTitleRe(type, table_name=None, tournament=None, table_number=None):
        "Returns string to search in windows titles"
        return re.escape(str(table_name))
