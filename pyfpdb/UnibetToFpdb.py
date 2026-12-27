#!/usr/bin/env python
# -*- coding: utf-8 -*-
#
#    Copyright 2008-2011, Carl Gherardi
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

import L10n
_ = L10n.get_translation()

import re

import GeneratedIds
import UnibetTranslate
from HandHistoryConverter import *
from decimal_wrapper import Decimal

class Unibet(HandHistoryConverter):
    """Unibet (Relax Gaming) hands. Two headers have been seen, with the same hand below them:

      Game #2290152678: Table €25 NL - 0.15/0.25 - No Limit Hold'Em - 15:41:07 2025/08/14

      Unibet Hand #1481402913, Tournament #79788853, €225.00 + €25.00 - 25.00/50.00 - No Limit Hold'Em - UTC 18:30:00 2026/04/09
      Table "80920381" 6-max

    The first has no tournament number, so tournament hands with it are refused, except by
    text from the converter page (see GeneratedIds).
    French and Swedish hands are rewritten into English by UnibetTranslate."""

    # Class Variables

    sitename = "Unibet"
    filetype = "text"
    codepage = ("utf8", "cp1252", "ISO-8859-1")
    siteId   = 30 # Needs to match id entry in Sites database
    substitutions = {
                            'LS' : ur"\$|€|£", # currency symbols
                           'NUM' : ur"\d[\d.,]*",
                    }

    limits = { 'No Limit':'nl', 'Pot Limit':'pl' }
    games = {                          # base, category
                              "Hold'Em" : ('hold','holdem'),
                                'Omaha' : ('hold','omahahi'),
               }
    currencies = { u'€':'EUR', '$':'USD', u'£':'GBP' }

    # Static regexes
    re_GameInfo     = re.compile(ur"""
          ^(Game\s\#(?P<HID1>\d+):\sTable\s(?P<TABLE1>.+?)
           |Unibet\sHand\s\#(?P<HID2>\d+)(,\sTournament\s\#(?P<TOURNO>\d+),\s(?P<BUYIN>.+?))?
          )
          \s-\s(?P<SB>%(NUM)s)/(?P<BB>%(NUM)s)
          \s-\s(?P<LIMIT>No\sLimit|Pot\sLimit)\s(?P<GAME>Hold'Em|Omaha)(\sBanzai)?   # Banzai: short stacks
          (\s-\sTotal\sprize\s.+?)?
          \s-\s(UTC\s)?(?P<DATETIME>\d+:\d+:\d+\s\d+/\d+/\d+)\s*$
        """ % substitutions, re.MULTILINE|re.VERBOSE)
    re_FirstHand    = re.compile(ur'\d{6,}')
    re_BuyIn        = re.compile(ur"^(?P<CUR>%(LS)s)(?P<BIAMT>%(NUM)s) \+ (%(LS)s)(?P<BIRAKE>%(NUM)s)$" % substitutions)
    re_HandInfo     = re.compile(ur'^Table "(?P<TABLE>.+?)" (?P<MAX>\d+)-max', re.MULTILINE)
    re_PlayerInfo   = re.compile(ur"""
          ^Seat\s(?P<SEAT>\d+):\s(?P<PNAME>.+)\s
          \((?P<CUR>%(LS)s)?(?P<CASH>%(NUM)s)\)
          (\s-\s(%(LS)s)(?P<BOUNTY>%(NUM)s)\sbounty)?
          (?P<SITOUT>\s\(sitting\sout\))?\s*$""" % substitutions, re.MULTILINE|re.VERBOSE)

    re_Identify     = re.compile(ur'^\ufeff?(Game #\d+: Table |Unibet Hand #\d+|' + UnibetTranslate.IDENTIFY + ur')')
    # Pasted hands can have blank lines inside them, or none between them
    re_SplitHands   = re.compile(ur'\n\s*(?=Game #\d+: Table |Unibet Hand #\d+|' + UnibetTranslate.IDENTIFY + ur')')
    re_TailSplitHands   = re.compile('(\n\n\n+)')

    re_Street       = re.compile(ur'^\*\*\* (Flop|Turn|River) \*\*\*', re.MULTILINE)
    # Pasted text often loses the stars around the section names
    re_BareSection  = re.compile(ur"^\*? ?(?P<NAME>Seated players|Blinds and button|Hole cards|Preflop|Showdown|Summary) ?\*?[ \t]*$", re.MULTILINE)
    re_BareStreet   = re.compile(ur"^\*? ?(?P<NAME>Flop|Turn|River) ?\*? *(?=\[)", re.MULTILINE)
    # The account the file belongs to has its id after the name: Hero[Unibet_0123456789abcdef]
    re_AccountId    = re.compile(ur"\[Unibet_[0-9a-f]+\]")
    re_Account      = re.compile(ur"^\S+ \d+ ?: (?P<PNAME>.+?)\[Unibet_[0-9a-f]+\] \(", re.MULTILINE)
    re_Dealt        = re.compile(ur"^Dealt to (?P<PNAME>.+?) \[(?P<CARDS>[^\]]+)\]", re.MULTILINE)
    re_Board        = re.compile(ur"\[(?P<CARDS>[^\]]+)\]")
    re_Button       = re.compile(ur"^(?P<PNAME>.+) has the button", re.MULTILINE)
    re_Posts        = re.compile(ur"^(?P<PNAME>.+?) posts (?P<TYPE>.+?) (%(LS)s)?(?P<AMT>%(NUM)s)(, and is all-in)?\s*$" % substitutions, re.MULTILINE)
    re_Action       = re.compile(ur"""
          ^(?P<PNAME>.+?)\s(?P<ATYPE>folds|checks|calls|bets|raises)
          (\s(%(LS)s)?(?P<BET>%(NUM)s))?(\sto\s(%(LS)s)?(?P<BETTO>%(NUM)s))?
          (,\sand\sis\sall-in)?(\s+\(timed\sout\))?\s*$""" % substitutions, re.MULTILINE|re.VERBOSE)
    re_CollectPot   = re.compile(ur"""
          ^(?P<PNAME>.+?)\swins(\smain\spot,?|\sside\spot\s\#\d+,?)?
          \s(%(LS)s)?(?P<POT>%(NUM)s)(\sfrom\s(main|side)\spot.*)?\s*$""" % substitutions, re.MULTILINE|re.VERBOSE)
    re_ShownCards   = re.compile(ur"^(?P<PNAME>.+?) shows \[(?P<CARDS>[^\]]+)\](, (?P<STRING>.+?))?\s*$", re.MULTILINE)
    re_Bounty       = re.compile(ur"^(?P<PNAME>.+?) wins bounty, (%(LS)s)(?P<AMT>%(NUM)s)" % substitutions, re.MULTILINE)
    re_Winner       = re.compile(ur"^(?P<PNAME>.+?) finished the tournament in 1st place", re.MULTILINE)

    def readSupportedGames(self):
        return [["ring", "hold", "nl"],
                ["ring", "hold", "pl"],

                ["tour", "hold", "nl"],
                ["tour", "hold", "pl"],
                ]

    def processHand(self, handText):
        try:
            handText = UnibetTranslate.translate(handText)
        except UnibetTranslate.UnknownPhrase, e:
            log.error(_("UnibetToFpdb.processHand: line not translated: '%s'") % e.args[0])
            raise FpdbParseError
        m = self.re_Account.search(handText)
        self.account = m.group('PNAME') if m else None
        handText = self.re_AccountId.sub('', handText)
        handText = self.re_BareSection.sub(lambda m: '*** %s ***' % m.group('NAME'), handText)
        handText = self.re_BareStreet.sub(lambda m: '*** %s *** ' % m.group('NAME'), handText)
        return HandHistoryConverter.processHand(self, handText)

    def determineGameType(self, handText):
        m = self.re_GameInfo.search(handText)
        if not m:
            tmp = handText[0:200]
            log.error(_("UnibetToFpdb.determineGameType: '%s'") % tmp)
            raise FpdbParseError

        mg = m.groupdict()
        info = {'limitType': self.limits[mg['LIMIT']],
                'sb': self.clearMoneyString(mg['SB']),
                'bb': self.clearMoneyString(mg['BB'])}
        (info['base'], info['category']) = self.games[mg['GAME']]

        if mg['TOURNO']:
            info['type'] = 'tour'
            info['currency'] = 'T$'
        else:
            # The header does not say which hands are cash; in those the stacks are money
            seat = self.re_PlayerInfo.search(handText)
            if not seat:
                raise FpdbHandPartial(_("No players found"))
            if not seat.group('CUR') and self.numberless:
                info['type'] = 'tour'
                info['currency'] = 'T$'
                return info
            if not seat.group('CUR'):
                log.error(_("UnibetToFpdb.determineGameType: tournament hand without a tournament number"))
                raise FpdbParseError
            info['type'] = 'ring'
            info['currency'] = self.currencies[seat.group('CUR')]

        return info

    def readHandInfo(self, hand):
        #First check if partial
        if hand.handText.count('*** Summary ***')!=1 or hand.handText.count('*** Preflop ***')!=1:
            raise FpdbHandPartial(_("Hand is not cleanly split into pre and post Summary"))

        mg = self.re_GameInfo.search(hand.handText).groupdict()
        hand.handid = mg['HID1'] or mg['HID2']
        # All times are UTC, also in the header that does not say so
        hand.startTime = datetime.datetime.strptime(mg['DATETIME'], "%H:%M:%S %Y/%m/%d")
        hand.startTime = HandHistoryConverter.changeTimezone(hand.startTime, "UTC", "UTC")

        m = self.re_HandInfo.search(hand.handText)
        if m:
            hand.tablename = m.group('TABLE')
            hand.maxseats = int(m.group('MAX'))
        elif mg['TABLE1']:
            hand.tablename = mg['TABLE1']
        else:
            log.error(_("UnibetToFpdb.readHandInfo: '%s'") % hand.handText[0:200])
            raise FpdbParseError

        if mg['TOURNO']:
            hand.tourNo = mg['TOURNO']
            buyin = self.re_BuyIn.search(mg['BUYIN'])
            if not buyin:
                log.error(_("UnibetToFpdb.readHandInfo: buy-in not read: '%s'") % mg['BUYIN'])
                raise FpdbParseError
            hand.buyinCurrency = self.currencies[buyin.group('CUR')]
            hand.buyin = int(100*Decimal(self.clearMoneyString(buyin.group('BIAMT'))))
            hand.fee = int(100*Decimal(self.clearMoneyString(buyin.group('BIRAKE'))))
        elif hand.gametype['type'] == 'tour':
            # One tournament for all the hands pasted together from the same table
            first = self.re_FirstHand.search(self.whole_file or '')
            hand.tourNo = GeneratedIds.number(self.sitename, 'tournament', first.group() if first else hand.handid, hand.tablename)
            hand.buyinCurrency = 'NA'
            hand.buyin = 0
            hand.fee = 0

    def readButton(self, hand):
        m = self.re_Button.search(hand.handText)
        if m:
            for player in hand.players:
                if player[1] == m.group('PNAME'):
                    hand.buttonpos = player[0]
        else:
            log.info('readButton: ' + _('not found'))

    def readPlayerStacks(self, hand):
        pre, post = hand.handText.split('*** Summary ***')
        bounties = []
        for a in self.re_PlayerInfo.finditer(pre):
            hand.addPlayer(
                int(a.group('SEAT')),
                a.group('PNAME'),
                self.clearMoneyString(a.group('CASH')),
                None,
                a.group('SITOUT'),
                self.clearMoneyString(a.group('BOUNTY'))
            )
            if a.group('BOUNTY'):
                bounties.append(int(100*Decimal(self.clearMoneyString(a.group('BOUNTY')))))
        if bounties and hand.tourNo:
            # The starting bounty is half the buy-in. A smaller one at the table means that
            # it was less, as bounties only grow
            hand.isKO = True
            hand.isProgressive = True
            hand.koBounty = min(bounties + ([hand.buyin/2] if hand.buyin else []))

    def compilePlayerRegexs(self, hand):
        pass

    def markStreets(self, hand):
        # In an all-in the board comes after the showdown line:
        # *** Preflop ***, *** Showdown ***, *** Flop ***, *** Turn ***, *** River ***
        pre, post = hand.handText.split('*** Summary ***')
        m = re.search(r"\*\*\* Preflop \*\*\*(?P<PREFLOP>.*?)"
                      r"(\*\*\* Flop \*\*\* (?P<FLOP>\[\S\S \S\S \S\S\].*?))?"
                      r"(\*\*\* Turn \*\*\* \[\S\S \S\S \S\S\] (?P<TURN>\[\S\S\].*?))?"
                      r"(\*\*\* River \*\*\* \[\S\S \S\S \S\S\] \[\S\S\] (?P<RIVER>\[\S\S\].*?))?\Z", pre, re.DOTALL)
        if len(self.re_Street.findall(pre)) != len([s for s in ('FLOP', 'TURN', 'RIVER') if m.group(s)]):
            log.error(_("UnibetToFpdb.markStreets: board not read in hand '%s'") % hand.handid)
            raise FpdbParseError
        hand.addStreets(m)

    def readCommunityCards(self, hand, street): # street has been matched by markStreets, so exists in this hand
        m = self.re_Board.search(hand.streets[street])
        hand.setCommunityCards(street, m.group('CARDS').split(' '))

    def readAntes(self, hand):
        for a in self.re_Posts.finditer(hand.handText):
            if a.group('TYPE') == 'ante':
                hand.addAnte(a.group('PNAME'), self.clearMoneyString(a.group('AMT')))

    def readBringIn(self, hand):
        pass

    def readBlinds(self, hand):
        liveBlind = True
        for a in self.re_Posts.finditer(hand.handText):
            amount = self.clearMoneyString(a.group('AMT'))
            if a.group('TYPE') == 'small blind':
                # Post dead blinds as ante
                hand.addBlind(a.group('PNAME'), 'small blind' if liveBlind else 'secondsb', amount)
                liveBlind = False
            elif a.group('TYPE') == 'missed small blind':
                # In the pot, but no part of the player's bet
                hand.addDeadBlind(a.group('PNAME'), 'secondsb', amount)
            elif a.group('TYPE') in ('big blind', "new player's blind") and Decimal(amount) <= Decimal(hand.bb):
                hand.addBlind(a.group('PNAME'), 'big blind', amount)
            elif a.group('TYPE') != 'ante':
                log.error(_("UnibetToFpdb.readBlinds: '%s'") % a.group())
                raise FpdbParseError

    def findHero(self, dealt, handText):
        """'Dealt to' also lists the players whose cards were seen at the showdown, so the
        hero is the account named in the hand, or the only one whose cards were not shown,
        or the one who is dealt cards in most hands of the file. None if that is not clear."""
        if self.account:
            return self.account
        if len(dealt) == 1:
            return dealt[0]
        shown = [m.group('PNAME') for m in self.re_ShownCards.finditer(handText)]
        hidden = [p for p in dealt if p not in shown]
        if len(hidden) == 1:
            return hidden[0]
        counts = {}
        for m in UnibetTranslate.re_Dealt.finditer(self.whole_file):
            counts[m.group('PNAME')] = counts.get(m.group('PNAME'), 0) + 1
        ranked = sorted([(counts.get(p, 0), p) for p in dealt], reverse=True)
        if len(ranked) > 1 and ranked[0][0] > ranked[1][0]:
            return ranked[0][1]
        return None

    def readHoleCards(self, hand):
        dealt = [(m.group('PNAME'), m.group('CARDS').split(' ')) for m in self.re_Dealt.finditer(hand.handText)]
        hero = self.findHero([p for p, cards in dealt], hand.handText)
        shown = [m.group('PNAME') for m in self.re_ShownCards.finditer(hand.handText)]
        for player, cards in dealt:
            if player == hero:
                hand.hero = player
                hand.addHoleCards('PREFLOP', player, closed=cards, shown=False, mucked=False, dealt=True)
            elif player not in shown:
                hand.addShownCards(cards=cards, player=player, shown=False, mucked=True)

    def readAction(self, hand, street):
        for action in self.re_Action.finditer(hand.streets[street]):
            player, atype = action.group('PNAME'), action.group('ATYPE')
            bet, betto = self.clearMoneyString(action.group('BET')), self.clearMoneyString(action.group('BETTO'))
            if atype == 'folds':
                hand.addFold(street, player)
            elif atype == 'checks':
                hand.addCheck(street, player)
            elif atype == 'calls' and bet:
                hand.addCall(street, player, bet)
            elif atype == 'bets' and bet:
                hand.addBet(street, player, bet)
            elif atype == 'raises' and betto:
                hand.addRaiseTo(street, player, betto)
            else:
                log.error(_("UnibetToFpdb.readAction: '%s'") % action.group())
                raise FpdbParseError

    def readShowdownActions(self, hand):
        pass

    def readTourneyResults(self, hand):
        """Reads knockout bounties and add them to the koCounts dict"""
        if not hand.koBounty:
            return
        own = dict([(p[1], 100*Decimal(p[4])) for p in hand.players if p[4]])
        won = {}
        for a in self.re_Bounty.finditer(hand.handText):
            won[a.group('PNAME')] = won.get(a.group('PNAME'), 0) + 100*Decimal(self.clearMoneyString(a.group('AMT')))
        m = self.re_Winner.search(hand.handText)
        for pname, amount in won.iteritems():
            # Half of the bounty is won, and the other half goes on the winner's own bounty
            hand.endBounty[pname] = own.get(pname, 0) + amount
            if m and m.group('PNAME') == pname:
                amount += hand.endBounty[pname]
            hand.koCounts[pname] = amount / Decimal(hand.koBounty)

    def readCollectPot(self, hand):
        # When everyone folds to a bet before the flop, it is not always handed back
        # but counted in what the winner collects
        hand.checkForUncalled = True
        pre, post = hand.handText.split('*** Summary ***')
        for m in self.re_CollectPot.finditer(pre):
            hand.addCollectPot(player=m.group('PNAME'), pot=self.clearMoneyString(m.group('POT')))

    def readShownCards(self, hand):
        for m in self.re_ShownCards.finditer(hand.handText):
            hand.addShownCards(cards=m.group('CARDS').split(' '), player=m.group('PNAME'), shown=True, mucked=False, string=m.group('STRING'))

    @staticmethod
    def getTableTitleRe(type, table_name=None, tournament = None, table_number=None):
        pass
