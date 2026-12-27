#!/usr/bin/env python
# -*- coding: utf-8 -*-
#
#    Copyright 2008-2010, Carl Gherardi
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

import sys
from HandHistoryConverter import *
from decimal_wrapper import Decimal

# PacificPoker HH Format

class PacificPoker(HandHistoryConverter):

    # Class Variables

    sitename = "PacificPoker"
    filetype = "text"
    codepage = ("utf8", "cp1252")
    siteId   = 10 # Needs to match id entry in Sites database

    mixes = { 'HORSE': 'horse', '8-Game': '8game', 'HOSE': 'hose'} # Legal mixed games
    sym = {'USD': "\$", 'CAD': "\$", 'T$': "", "EUR": "\xe2\x82\xac", "GBP": "\xa3", "play": ""}         # ADD Euro, Sterling, etc HERE
    substitutions = {
                     'LEGAL_ISO' : "USD|EUR|GBP|CAD|FPP",     # legal ISO currency codes
                           'PLYR': r'(?P<PNAME>.+?)',
                            'LS' : u"\$|\xe2\x82\xac|\u20ac|", # legal currency symbols - Euro(cp1252, utf-8)
                           'NUM' : u"\s.,\d\xa0",
                           'CUR' : u"(\$|\xe2\x82\xac|\u20ac|)",
                         'BRAND' : u"(Cassava|888poker|888Poker\sNJ|888|Mr\.Green)([._][a-z]{2})?(\-[a-z]{2})?"  # skins
                    }
                    
    # translations from captured groups to fpdb info strings
    # not needed for PacificPoker
    #Lim_Blinds = {      '0.01': ('0.01', '0.02'),
    #                    '0.02': ('0.02', '0.04'),
    #                    '0.03': ('0.03', '0.06'),
    #                    '0.05': ('0.05', '0.10'),
    #                    '0.12': ('0.12', '0.25'),
    #                    '0.25': ('0.25', '0.50'),
    #                    '0.50': ('0.50', '1.00'),
    #                    '1.00': ('1.00', '2.00'),         '1': ('1.00', '2.00'),
    #                    '2.00': ('2.00', '4.00'),         '2': ('2.00', '4.00'),
    #                    '3.00': ('3.00', '6.00'),         '3': ('3.00', '6.00'),
    #                    '5.00': ('5.00', '10.00'),        '5': ('5.00', '10.00'),
    #                   '10.00': ('10.00', '20.00'),      '10': ('10.00', '20.00'),
    #                   '15.00': ('15.00', '30.00'),      '15': ('15.00', '30.00'),
    #                   '30.00': ('30.00', '60.00'),      '30': ('30.00', '60.00'),
    #                   '50.00': ('50.00', '100.00'),     '50': ('50.00', '100.00'),
    #                   '75.00': ('75.00', '150.00'),     '75': ('75.00', '150.00'),
    #                  '100.00': ('100.00', '200.00'),   '100': ('100.00', '200.00'),
    #                  '200.00': ('200.00', '400.00'),   '200': ('200.00', '400.00'),
    #                  '250.00': ('250.00', '500.00'),   '250': ('250.00', '500.00')
    #              }

    limits = { 'No Limit':'nl', 'Pot Limit':'pl', 'Limit':'fl', 'LIMIT':'fl', 'Fix Limit':'fl' }

    games = {                          # base, category
                             "Hold'em"  : ('hold','holdem'),
                               'Holdem' : ('hold','holdem'),
                                'Omaha' : ('hold','omahahi'),
                          'Omaha Hi/Lo' : ('hold','omahahilo'),
                              'OmahaHL' : ('hold','omahahilo')
               }

    # A table with five cards also says 'Omaha': only the cards tell
    omahas = {('omahahi', 5): '5_omahahi', ('omahahilo', 5): '5_omaha8',
              ('omahahi', 6): '6_omahahi', ('omahahilo', 6): '6_omaha8'}

    currencies = { u'€':'EUR', '$':'USD', '':'T$' }

    # Static regexes
    re_GameInfo     = re.compile(u"""
          (\#Game\sNo\s:\s[0-9]+\\n)?
          \*\*\*\*\*?\s%(BRAND)s\s(?P<FAST>Snap\sPoker\s)?(BLAST\s)?Hand\sHistory\sfor\sGame\s(?P<HID>[0-9]+)\s\*\*\*\*\*\\n
          (?P<CURRENCY1>%(LS)s)?\s?(?P<SB>[%(NUM)s]+)\s?(?P<CURRENCY2>%(LS)s)?/(%(LS)s)?\s?(?P<BB>[%(NUM)s]+)\s?(%(LS)s)?\sBlinds\s
          (?P<LIMIT>No\sLimit|Fix\sLimit|Pot\sLimit)\s
          (?P<GAME>Holdem|Omaha|OmahaHL|Hold\'em|Omaha\sHi/Lo|OmahaHL)
          (\sJackpot\stable)?
          \s-\s\*\*\*\s
          (?P<DATETIME>.*$)\s
          (Tournament\s\#(?P<TOURNO>\d+))?
          """ % substitutions, re.MULTILINE|re.VERBOSE)

    re_PlayerInfo   = re.compile(u"""
          ^Seat\s(?P<SEAT>[0-9]+):\s
          (?P<PNAME>.*)\s
          \(\s(%(LS)s)?\s?(?P<CASH>[%(NUM)s]+)\s?(%(LS)s)?\s\)""" % substitutions, 
          re.MULTILINE|re.VERBOSE)

    re_HandInfo     = re.compile("""
          ^(
            (Table\s(?P<TABLE>[-\ \#a-zA-Z\d]+?)\s)
            |
            (Tournament\s\#(?P<TOURNO>\d+)\s
              (
                (?P<BUYIN>(
                  ((?P<BIAMT>(%(LS)s)?\s?[%(NUM)s]+\s?(%(LS)s)?)(\s\+\s?(?P<BIRAKE>(%(LS)s)?\s?[%(NUM)s]+\s?(%(LS)s)?))?)
                  |
                  (Free)
                  |
                  (.+?)
                ))
              )
              (\s-\sTable\s\#(?P<TABLEID>\d+))?\s
            )
           )
          ((?P<MAX>\d+)\sMax\s)?
          (\(Real\sMoney\))?
          (?P<PLAY>\((Practice\sPlay|Play\sMoney)\))?
          \\n
          Seat\s(?P<BUTTON>[0-9]+)\sis\sthe\sbutton
          """ % substitutions, re.MULTILINE|re.VERBOSE)

    re_Identify     = re.compile(u'(\*{2,5}\s|^[ ]?)%(BRAND)s\s(Snap\sPoker\s|BLAST\s)?(Hand\sHistory\sfor\sGame|Handverlauf\sf\xfcr\sSpiel)\s\d+\s' % substitutions, re.MULTILINE)
    re_SplitHands   = re.compile('\n\n+|\n+(?=#(?:Game No|Spielnummer) :)')
    re_TailSplitHands   = re.compile('(\n\n\n+)')
    re_Button       = re.compile('Seat (?P<BUTTON>\d+) is the button', re.MULTILINE)
    re_Board        = re.compile(u"\[\s(?P<CARDS>.+)\s\]")
    re_Spanish_10   = re.compile(u'D([tpeo])')

    re_DateTime     = re.compile("""(?P<D>[0-9]{2})\s(?P<M>[0-9]{2})\s(?P<Y>[0-9]{4})[\- ]+(?P<H>[0-9]+):(?P<MIN>[0-9]+):(?P<S>[0-9]+)""", re.MULTILINE)

    short_subst = {'PLYR': r'(?P<PNAME>.+?)', 'CUR': '\$?', 'NUM' : u".,\d\xa0"}
    re_PostSB           = re.compile(r"^%(PLYR)s posts small blind \[(%(CUR)s)?\s?(?P<SB>[%(NUM)s]+)\s?(%(CUR)s)?\]" %  substitutions, re.MULTILINE)
    re_PostBB           = re.compile(r"^%(PLYR)s posts big blind \[(%(CUR)s)?\s?(?P<BB>[%(NUM)s]+)\s?(%(CUR)s)?\]" %  substitutions, re.MULTILINE)
    re_Antes            = re.compile(r"^%(PLYR)s posts (the\s)?ante \[(%(CUR)s)?\s?(?P<ANTE>[%(NUM)s]+)\s?(%(CUR)s)?\]" % substitutions, re.MULTILINE)
    # TODO: unknown in available hand histories for pacificpoker:
    re_BringIn          = re.compile(r"^%(PLYR)s: brings[- ]in( low|) for (%(CUR)s)?\s?(?P<BRINGIN>[%(NUM)s]+)\s?(%(CUR)s)?" % substitutions, re.MULTILINE)
    re_PostBoth         = re.compile(r"^%(PLYR)s posts dead blind \[(%(CUR)s)?\s?(?P<SB>[%(NUM)s]+)\s?(%(CUR)s)?\s\+\s(%(CUR)s)?\s?(?P<BB>[%(NUM)s]+)\s?(%(CUR)s)?\]" %  substitutions, re.MULTILINE)
    re_HeroCards        = re.compile(r"^Dealt to %(PLYR)s( \[\s(?P<NEWCARDS>.+?)\s\])" % substitutions, re.MULTILINE)
    re_Action           = re.compile(r"""
                        ^%(PLYR)s(?P<ATYPE>\sbets|\schecks|\sraises|\scalls|\sfolds|\sdiscards|\sstands\spat)
                        (\s\[(%(CUR)s)?\s?(?P<BET>[%(NUM)s]+)\s?(%(CUR)s)?\])?
                        (\s*and\sis\sall.in)?
                        (\s*and\shas\sreached\sthe\s[%(CUR)s\s?\d\.]+\scap)?
                        (\s*cards?(\s\[(?P<DISCARDED>.+?)\])?)?\s*$"""
                         %  substitutions, re.MULTILINE|re.VERBOSE)
    re_ShowdownAction   = re.compile(r"^%s shows \[(?P<CARDS>.*)\]" % substitutions['PLYR'], re.MULTILINE)
    re_sitsOut          = re.compile("^%s sits out" %  substitutions['PLYR'], re.MULTILINE)
    re_ShownCards       = re.compile("^%s ?(?P<SHOWED>shows|mucks) \[ (?P<CARDS>.*) \]$" %  substitutions['PLYR'], re.MULTILINE)
    re_CollectPot       = re.compile(r"^%(PLYR)s collected \[ (%(CUR)s)?\s?(?P<POT>[%(NUM)s]+)\s?(%(CUR)s)? \]$" %  substitutions, re.MULTILINE)

    # Chat apps and forums eat asterisks: '888poker Hand History for Game 1', '* Dealing flop * [ ...', 'Summary **'
    re_CopiedHeader  = re.compile(u'^[ *]*(%(BRAND)s[ ](Snap[ ]Poker[ ]|BLAST[ ])?Hand[ ]History[ ]for[ ]Game[ ][0-9]+)[ ]*\**[ ]*$' % substitutions, re.MULTILINE)
    re_CopiedStreet  = re.compile(u'^[ *]*(Dealing[ ](?:down[ ]cards|flop|turn|river)|Summary|\w+[ ]runout)[ ]*\**[ ]*(\[.*\])?[ ]*$', re.MULTILINE | re.UNICODE)
    # The date may be missing. The space after the asterisks has to stay for re_GameInfo
    re_BlindsLine    = re.compile(u'^(.+[ ]Blinds[ ].+[ ]-[ ])\*+[ ]*', re.MULTILINE)

    # The client names each board: '** First runout **', '** Primeiro desvio **', '** Primo runout **', '**  **'
    re_Runout        = re.compile(u'^\*\*[ ](?!Dealing[ ]|Summary[ ]).*?[ ]\*\*[ ]*\n', re.MULTILINE)
    re_Collected     = re.compile(u'^(?P<NAME>.+)(?=[ ]collected[ ]\[)', re.MULTILINE)
    re_RunoutStreet  = re.compile(u'^\*\*[ ]Dealing[ ](?P<STREET>flop|turn|river)[ ]\*\*[ ]\[[ ](?P<CARDS>.+)[ ]\]', re.MULTILINE)
    re_Summary       = re.compile(u'^\*\*[ ]Summary[ ]\*\*', re.MULTILINE)

    # The German client translates the whole hand, not only the cards
    german = [(re.compile(a, re.MULTILINE), b) for (a, b) in (
        (u'^#Spielnummer :',                                      u'#Game No :'),
        (u' Handverlauf f\xfcr Spiel ',                           u' Hand History for Game '),
        (u' Blinds Kein Limit ',                                  u' Blinds No Limit '),
        (u'^Turnier #',                                           u'Tournament #'),
        (u'^(Tournament #\d+) Gratis ',                           u'\\1 Free '),
        (u'^(Tournament #.+) - Tisch #',                          u'\\1 - Table #'),
        (u' \(Echtgeld\)[ ]*$',                                   u' (Real Money)'),
        (u'^Platz (\d+) ist der Button',                          u'Seat \\1 is the button'),
        (u'^Platz (\d+): ',                                       u'Seat \\1: '),
        (u'^Gesamtanzahl der Teilnehmer:',                        u'Total number of players :'),
        (u'^(.+) setzt Ante \[',                                  u'\\1 posts ante ['),
        (u'^(.+) setzt Small Blind \[',                           u'\\1 posts small blind ['),
        (u'^(.+) setzt Big Blind \[',                             u'\\1 posts big blind ['),
        (u'^(\**[ ]*)Down Cards werden ausgeteilt',               u'\\1Dealing down cards'),
        (u'^(\**[ ]*)Flop wird ausgeteilt',                       u'\\1Dealing flop'),
        (u'^(\**[ ]*)Turn wird ausgeteilt',                       u'\\1Dealing turn'),
        (u'^(\**[ ]*)River wird ausgeteilt',                      u'\\1Dealing river'),
        (u'^(\**[ ]*)Zusammenfassung',                            u'\\1Summary'),
        (u'^Ausgeteilt an ',                                      u'Dealt to '),
        (u'^(.+) Fold[ ]*$',                                      u'\\1 folds'),
        (u'^(.+) Check[ ]*$',                                     u'\\1 checks'),
        (u'^(.+) Call \[',                                        u'\\1 calls ['),
        (u'^(.+) Raise \[',                                       u'\\1 raises ['),
        (u'^(.+) setzte ein \[',                                  u'\\1 bets ['),
        (u'^(.+) Zeigen \[',                                      u'\\1 shows ['),
        (u'^(.+) hat Hand nicht gezeigt',                         u'\\1 did not show his hand'),
        (u'^(.+) gesammelt \[',                                   u'\\1 collected ['),
        )]
    re_CardList      = re.compile(u'\[ ([0-9A-Z]{1,2}[a-z](, [0-9A-Z]{1,2}[a-z])*) \][ ]*$', re.MULTILINE)

    # Suits of copas, paus, espadas, ouros and of corazones, treboles, picas, diamantes. D is a ten in both
    suits = {'pt': {u'c': u'h', u'p': u'c', u'e': u's', u'o': u'd'},
             'es': {u'c': u'h', u't': u'c', u'p': u's', u'd': u'd'}}
    language = None

    def compilePlayerRegexs(self,  hand):
        pass

    def processHand(self, handText):
        return HandHistoryConverter.processHand(self, self.cleanText(handText))

    def cleanText(self, handText):
        """Put a hand into the English layout with one board, which the rest of the class reads."""
        if u' Handverlauf f\xfcr Spiel ' in u' ' + handText:
            for (regex, english) in self.german:
                handText = regex.sub(english, handText)
            handText = self.re_CardList.sub(
                lambda m: m.group(0).replace(u'Z', u'T').replace(u'B', u'J').replace(u'D', u'Q'), handText)
        # A c alone can be clubs or hearts, so look at the other hands in the file too
        if self.language is None:
            self.language = self.cardLanguage(self.whole_file)
        language = self.language or self.cardLanguage(handText)
        if language:
            suits = self.suits[language]
            handText = self.re_CardList.sub(lambda m: re.sub(
                u'([0-9A-Z]{1,2})([a-z])',
                lambda c: c.group(1).replace(u'D', u'T') + suits.get(c.group(2), c.group(2)), m.group(0)), handText)
        handText = self.re_CopiedHeader.sub(u'***** \\1 *****', handText)
        handText = self.re_CopiedStreet.sub(lambda m: (u'** %s ** %s' % (m.group(1), m.group(2) or u'')).rstrip(), handText)
        handText = self.re_BlindsLine.sub(u'\\1*** ', handText)

        # When it is run twice, the first board has all the action and the second only cards
        self.secondBoard, self.namedBoards = {}, False
        runouts = list(self.re_Runout.finditer(handText))
        if len(runouts) > 2:
            log.error(_("PacificPokerToFpdb.cleanText: %d boards") % len(runouts))
            raise FpdbParseError
        if len(runouts) == 2:
            summary = self.re_Summary.search(handText, runouts[1].end())
            if not summary:
                raise FpdbHandPartial(_("Could not identify as a %s hand") % self.sitename)
            for m in self.re_RunoutStreet.finditer(handText, runouts[1].end(), summary.start()):
                self.secondBoard[m.group('STREET').upper()] = m.group('CARDS')
            handText = handText[:runouts[1].start()] + handText[summary.start():]
        if runouts:
            self.namedBoards = True
            handText = self.re_Runout.sub(u'', handText)

        # 'First runout Player1 collected [ 10 ]', also in hands that end before the flop
        players = sorted([m.group('PNAME') for m in self.re_PlayerInfo.finditer(handText)], key=len, reverse=True)
        def withoutRunout(m):
            name = m.group('NAME')
            if name not in players:
                for player in players:
                    if player and name.endswith(u' ' + player):
                        return player
            return name
        return self.re_Collected.sub(withoutRunout, handText)

    def cardLanguage(self, text):
        found = set(re.findall(u'[a-z]', u''.join(m.group(1) for m in self.re_CardList.finditer(text))))
        if found & set(u'eo'):
            return 'pt'
        return 'es' if u't' in found else ''

    @staticmethod
    def clearMoneyString(money):
        if money and u'.' not in money:
            money = re.sub(u',(\d)\s*$', u'.\\1', money)  # '$ 2,5' is two and a half
        return HandHistoryConverter.clearMoneyString(money)

    def readSupportedGames(self):
        return [["ring", "hold", "nl"],
                ["ring", "hold", "pl"],
                ["ring", "hold", "fl"],

                ["tour", "hold", "nl"],
                ["tour", "hold", "pl"],
                ["tour", "hold", "fl"],
                ]

    def determineGameType(self, handText):
        info = {}
        m = self.re_GameInfo.search(handText)
        if not m:
            tmp = handText[0:200]
            log.error(_("PacificPokerToFpdb.determineGameType: '%s'") % tmp)
            raise FpdbParseError

        mg = m.groupdict()
        #print "DEBUG: mg: ", mg
        if 'LIMIT' in mg:
            #print "DEBUG: re_GameInfo[LIMIT] \'", mg['LIMIT'], "\'"
            info['limitType'] = self.limits[mg['LIMIT']]
        if 'GAME' in mg:
            #print "DEBUG: re_GameInfo[GAME] \'", mg['GAME'], "\'"
            (info['base'], info['category']) = self.games[mg['GAME']]
            cards = [len(self.splitCards(m.group('NEWCARDS'))) for m in self.re_HeroCards.finditer(handText)] \
                  + [len(self.splitCards(m.group('CARDS'))) for m in self.re_ShownCards.finditer(handText)]
            info['category'] = self.omahas.get((info['category'], max(cards + [0])), info['category'])
        if 'SB' in mg:
            #print "DEBUG: re_GameInfo[SB] \'", mg['SB'], "\'"
            info['sb'] = self.clearMoneyString(mg['SB'])
        if 'BB' in mg:
            #print "DEBUG: re_GameInfo[BB] \'", mg['BB'], "\'"
            info['bb'] = self.clearMoneyString(mg['BB'])
        if 'CURRENCY1' in mg:
            #print "DEBUG: re_GameInfo[CURRENCY] \'", mg['CURRENCY'], "\'"
            info['currency'] = self.currencies[mg['CURRENCY1']]
        if 'CURRENCY2' in mg and mg['CURRENCY2']:
            #print "DEBUG: re_GameInfo[CURRENCY] \'", mg['CURRENCY'], "\'"
            info['currency'] = self.currencies[mg['CURRENCY2']]
        if 'FAST' in mg and mg['FAST'] is not None:
            info['fast'] = True

        if 'TOURNO' in mg and mg['TOURNO'] is not None:
            info['type'] = 'tour'
            info['currency'] = 'T$'
        else:
            info['type'] = 'ring'

        # Pacific Poker includes the blind levels in the gametype, the following is not needed.
        #if info['limitType'] == 'fl' and info['bb'] is not None and info['type'] == 'ring' and info['base'] != 'stud':
        #    try:
        #        info['sb'] = self.Lim_Blinds[mg['BB']][0]
        #        info['bb'] = self.Lim_Blinds[mg['BB']][1]
        #    except KeyError:
        #        log.error(_("determineGameType: Lim_Blinds has no lookup for '%s'" % mg['BB']))
        #        log.error(_("determineGameType: Raising FpdbParseError"))
        #        raise FpdbParseError(_("Lim_Blinds has no lookup for '%s'") % mg['BB'])

        return info

    def readHandInfo(self, hand):
        info = {}
        m  = self.re_HandInfo.search(hand.handText,re.DOTALL)
        if m is None:
            log.error("re_HandInfo could not be parsed")
        m2 = self.re_GameInfo.search(hand.handText)
        if m2 is None:
            log.error("re_GameInfo could not be parsed")
        if m is None or m2 is None:
            tmp = hand.handText[0:200]
            log.error(_("PacificPokerToFpdb.readHandInfo: '%s'") % tmp)
            raise FpdbParseError

        info.update(m.groupdict())
        info.update(m2.groupdict())

        #log.debug("readHandInfo: %s" % info)
        for key in info:
            if key == 'DATETIME':
                # 28 11 2011 19:05:11
                m1 = self.re_DateTime.finditer(info[key])
                datetimestr = "2000/01/01 00:00:00"  # default used if time not found
                for a in m1:
                    datetimestr = "%s/%s/%s %s:%s:%s" % (a.group('Y'), a.group('M'),a.group('D'),a.group('H'),a.group('MIN'),a.group('S'))
                hand.startTime = datetime.datetime.strptime(datetimestr, "%Y/%m/%d %H:%M:%S")
                hand.startTime = HandHistoryConverter.changeTimezone(hand.startTime, "ET", "UTC")
                hand.newFormat = datetime.datetime.strptime('20220908000000','%Y%m%d%H%M%S') #this is a guess
                hand.newFormat = HandHistoryConverter.changeTimezone(hand.newFormat, "ET", "UTC")
            if key == 'HID':
                hand.handid = info[key]
            if key == 'TOURNO' and info['TOURNO'] != None:
                hand.tourNo = info[key]
                hand.isKO = False
            if key == 'BUYIN' and info['BUYIN'] != None:
                if info[key] == 'Free' or info['BIAMT'] is None:
                    hand.buyin = 0
                    hand.fee = 0
                    hand.buyinCurrency = "FREE"
                else: 
                    if info['BUYIN'].find("$")!=-1:
                        hand.buyinCurrency="USD"
                    elif info['BUYIN'].find(u"€")!=-1:
                        hand.buyinCurrency="EUR"
                    elif 'PLAY' in info and info['PLAY'] is None:
                        hand.buyinCurrency="FREE"
                    elif 'PLAY' in info:
                        # (Practice Play) or (Play Money)
                        hand.buyinCurrency="play"
                    else:
                        #FIXME: handle other currencies, FPP, play money
                        log.error(_("PacificPokerToFpdb.readHandInfo: Failed to detect currency.") + " Hand ID: %s: '%s'" % (hand.handid, info[key]))
                        raise FpdbParseError

                    info['BIAMT'] = self.clearMoneyString(info['BIAMT'].strip(u'$€'))
                    hand.buyin = int(100*Decimal(info['BIAMT']))
                    
                    if info['BIRAKE'] is None:
                        hand.fee = 0
                    else:
                        info['BIRAKE'] = self.clearMoneyString(info['BIRAKE'].strip(u'$€'))
                        hand.fee = int(100*Decimal(info['BIRAKE']))

            if key == 'TABLE' and info['TABLE'] != None:
                hand.tablename = info[key]
            if key == 'TABLEID' and info['TABLEID'] != None:
                hand.tablename = info[key]
            if key == 'BUTTON':
                hand.buttonpos = info[key]
            if key == 'MAX' and info['MAX'] != None:
                hand.maxseats = int(info[key])

            if key == 'PLAY' and info['PLAY'] is not None:
                #hand.currency = 'play' # overrides previously set value
                hand.gametype['currency'] = 'play'
                
        if 'TOURNO' in info and info['TOURNO'] is not None and hand.tablename == "":
            hand.tablename = 1
    
    def readButton(self, hand):
        m = self.re_Button.search(hand.handText)
        if m:
            hand.buttonpos = int(m.group('BUTTON'))
        else:
            log.info('readButton: ' + _('not found'))

    def readPlayerStacks(self, hand):
        m = self.re_PlayerInfo.finditer(hand.handText)
        for a in m:
            if (len(a.group('PNAME'))==0):
                log.error("PacificPokerToFpdb.readPlayerStacks: Player name empty %s" % hand.handid)
                raise FpdbParseError
            hand.addPlayer(int(a.group('SEAT')), a.group('PNAME'), self.clearMoneyString(a.group('CASH')))

    def markStreets(self, hand):
        # PREFLOP = ** Dealing down cards ** (observed hands don't have this line)
        # This re fails if,  say, river is missing; then we don't get the ** that starts the river.
        if hand.gametype['base'] in ("hold"):
            m =  re.search(r"(?P<PREFLOP>.+(?=\*\* Dealing flop \*\*)|.+)"
                       r"(\*\* Dealing flop \*\* (?P<FLOP>\[ \S\S, \S\S, \S\S \].+(?=\*\* Dealing turn \*\*)|.+))?"
                       r"(\*\* Dealing turn \*\* (?P<TURN>\[ \S\S \].+(?=\*\* Dealing river \*\*)|.+))?"
                       r"(\*\* Dealing river \*\* (?P<RIVER>\[ \S\S \].+?(?=\*\* Summary \*\*)|.+))?"
                       , hand.handText,re.DOTALL)
        if m is None:
            log.error(_("PacificPokerToFpdb.markStreets: Unable to recognise streets %s" % hand.handid))
            raise FpdbParseError
        else:
            #print "DEBUG: Matched markStreets"
            mg = m.groupdict()
#            if 'PREFLOP' in mg:
#                print "DEBUG: PREFLOP: ", [mg['PREFLOP']]
#            if 'FLOP' in mg:
#                print "DEBUG: FLOP: ", [mg['FLOP']]
#            if 'TURN' in mg:
#                print "DEBUG: TURN: ", [mg['TURN']]
#            if 'RIVER' in mg:
#                print "DEBUG: RIVER: ", [mg['RIVER']]

        hand.addStreets(m)

    def readCommunityCards(self, hand, street): # street has been matched by markStreets, so exists in this hand
        if street in ('FLOP','TURN','RIVER'):   # a list of streets which get dealt community cards (i.e. all but PREFLOP)
            #print "DEBUG readCommunityCards:", street, hand.streets.group(street)
            m = self.re_Board.search(hand.streets[street])
            cards = self.splitCards(m.group('CARDS'))
            if street in self.secondBoard:
                # Run it twice: stored as TURN1/TURN2 etc. like the PokerStars parser does
                hand.setCommunityCards(street + '1', cards)
                hand.setCommunityCards(street + '2', self.splitCards(self.secondBoard[street]))
                hand.runItTimes = 2
            else:
                hand.setCommunityCards(street, cards)

    def readAntes(self, hand):
        m = self.re_Antes.finditer(hand.handText)
        for player in m:
            #~ logging.debug("hand.addAnte(%s,%s)" %(player.group('PNAME'), player.group('ANTE')))
            hand.addAnte(player.group('PNAME'), self.clearMoneyString(player.group('ANTE')))
            self.allInBlind(hand, 'PREFLOP', player, 'ante')
    
    def readBringIn(self, hand):
        m = self.re_BringIn.search(hand.handText,re.DOTALL)
        if m:
            #~ logging.debug("readBringIn: %s for %s" %(m.group('PNAME'),  m.group('BRINGIN')))
            hand.addBringIn(m.group('PNAME'),  m.group('BRINGIN'))
        
    def readBlinds(self, hand):
        # Copied hands can miss their date, but boards only have names in recent ones
        if hand.startTime < hand.newFormat and not self.namedBoards:
            hand.setUncalledBets(True)
        liveBlind, hand.allInBlind = True, False
        for a in self.re_PostSB.finditer(hand.handText):
            if a.group('PNAME') in hand.stacks:
                if liveBlind:
                    hand.addBlind(a.group('PNAME'), 'small blind', self.clearMoneyString(a.group('SB')))
                    liveBlind = False
                else:
                    # Post dead blinds as ante
                    hand.addBlind(a.group('PNAME'), 'secondsb', self.clearMoneyString(a.group('SB')))
                self.allInBlind(hand, 'PREFLOP', a, 'secondsb')
            else:
                log.error("PacificPokerToFpdb.readBlinds (SB): '%s', '%s' not in hand.stacks" % (hand.handid, a.group('PNAME')))
                raise FpdbParseError
        for a in self.re_PostBB.finditer(hand.handText):
            if a.group('PNAME') in hand.stacks:
                hand.addBlind(a.group('PNAME'), 'big blind', self.clearMoneyString(a.group('BB')))
                self.allInBlind(hand, 'PREFLOP', a, 'big blind')
            else:
                log.error("PacificPokerToFpdb.readBlinds (BB): '%s', '%s' not in hand.stacks" % (hand.handid, a.group('PNAME')))
                raise FpdbParseError
        for a in self.re_PostBoth.finditer(hand.handText):
            if a.group('PNAME') in hand.stacks:
                if Decimal(self.clearMoneyString(a.group('BB')))>0:
                    bb = self.clearMoneyString(a.group('BB'))
                    sb = self.clearMoneyString(a.group('SB'))
                    both = str(Decimal(bb) + Decimal(sb))
                    hand.addBlind(a.group('PNAME'), 'both', both)
                else:
                    hand.addBlind(a.group('PNAME'), 'secondsb', self.clearMoneyString(a.group('SB')))
                self.allInBlind(hand, 'PREFLOP', a, 'both')
            else:
                log.error("PacificPokerToFpdb.readBlinds (Both): '%s', '%s' not in hand.stacks" % (hand.handid, a.group('PNAME')))
                raise FpdbParseError

    def readHoleCards(self, hand):
#    streets PREFLOP, PREDRAW, and THIRD are special cases beacause
#    we need to grab hero's cards
        for street in ('PREFLOP', 'DEAL'):
            if street in hand.streets.keys():
                m = self.re_HeroCards.finditer(hand.streets[street])
                for found in m:
#                    if m == None:
#                        hand.involved = False
#                    else:
                    hand.hero = found.group('PNAME')
                    newcards = self.splitCards(found.group('NEWCARDS'))
                    hand.addHoleCards(street, hand.hero, closed=newcards, shown=False, mucked=False, dealt=True)

        for street, text in hand.streets.iteritems():
            if not text or street in ('PREFLOP', 'DEAL'): continue  # already done these
            m = self.re_HeroCards.finditer(hand.streets[street])
            for found in m:
                player = found.group('PNAME')
                if found.group('NEWCARDS') is None:
                    newcards = []
                else:
                    newcards = self.splitCards(found.group('NEWCARDS'))
                if found.group('OLDCARDS') is None:
                    oldcards = []
                else:
                    oldcards = self.splitCards(found.group('OLDCARDS'))

                if street == 'THIRD' and len(newcards) == 3: # hero in stud game
                    hand.hero = player
                    hand.dealt.add(player) # need this for stud??
                    hand.addHoleCards(street, player, closed=newcards[0:2], open=[newcards[2]], shown=False, mucked=False, dealt=False)
                else:
                    hand.addHoleCards(street, player, open=newcards, closed=oldcards, shown=False, mucked=False, dealt=False)


    def readAction(self, hand, street):
        m = self.re_Action.finditer(hand.streets[street])
        for action in m:
            acts = action.groupdict()
            if street not in ('PREFLOP', 'DEAL'):
                hand.setUncalledBets(False)
            #print "DEBUG: acts: %s" %acts
            bet = self.clearMoneyString(action.group('BET')) if action.group('BET') else None
            if action.group('PNAME') in hand.stacks:
                if action.group('ATYPE') == ' folds':
                    hand.addFold( street, action.group('PNAME'))
                elif action.group('ATYPE') == ' checks':
                    hand.addCheck( street, action.group('PNAME'))
                elif action.group('ATYPE') == ' calls':
                    hand.addCall( street, action.group('PNAME'), bet)
                elif action.group('ATYPE') == ' raises':
                    hand.addCallandRaise( street, action.group('PNAME'), bet)
                elif action.group('ATYPE') == ' bets':
                    hand.addBet( street, action.group('PNAME'), bet )
                elif action.group('ATYPE') == ' discards':
                    hand.addDiscard(street, action.group('PNAME'), bet, action.group('DISCARDED'))
                elif action.group('ATYPE') == ' stands pat':
                    hand.addStandsPat( street, action.group('PNAME'))
                else:
                    log.debug(_("DEBUG:") + " " + _("Unimplemented %s: '%s' '%s'") % ("readAction", action.group('PNAME'), action.group('ATYPE')))
                
                if action.group('ATYPE') not in (' checks', ' folds'):
                    if not hand.allInBlind:
                        if not (hand.stacks[action.group('PNAME')]==0 and action.group('ATYPE') ==' calls' ):
                            hand.setUncalledBets(False)
                        if (hand.stacks[action.group('PNAME')]==0 and action.group('ATYPE') ==' raises' ):
                            hand.checkForUncalled = True
            else:
                log.error("PacificPokerToFpdb.readAction: '%s', '%s' not in hand.stacks" % (hand.handid, action.group('PNAME')))
                raise FpdbParseError
            
    def allInBlind(self, hand, street, action, actiontype):
        if street in ('PREFLOP', 'DEAL'):
            if hand.stacks[action.group('PNAME')]==0:
                if actiontype=='ante':
                    if action.group('PNAME') in [p for (p,b) in hand.posted]:
                        hand.setUncalledBets(False)
                        hand.checkForUncalled = True
                        hand.allInBlind = True
                elif actiontype in ('secondsb', 'big blind', 'both') and not self.re_Antes.search(hand.handText):
                    hand.setUncalledBets(False)
                    hand.checkForUncalled = True
                    hand.allInBlind = True

    def readShowdownActions(self, hand):
        # TODO: pick up mucks also??
        for shows in self.re_ShowdownAction.finditer(hand.handText):            
            cards = shows.group('CARDS').split(', ')
            hand.addShownCards(cards, shows.group('PNAME'))

    def readCollectPot(self,hand):
        returned = self._uncalledAnte(hand)
        for m in self.re_CollectPot.finditer(hand.handText):
            if returned == (m.group('PNAME'), Decimal(self.clearMoneyString(m.group('POT')))):
                returned = None
                continue
            #print "DEBUG: hand.addCollectPot(player=", m.group('PNAME'), ", pot=", m.group('POT'), ")"
            hand.addCollectPot(player=m.group('PNAME'),pot=self.clearMoneyString(m.group('POT')))
        if self._isWalkWithoutUncalled(hand):
            hand.setUncalledBets(False)

    def _uncalledAnte(self, hand):
        """Everybody is all in with the ante, and the part of the largest one that nobody could call is
        listed as a win of its own: the player and that amount"""
        antes = sorted((amount, name) for (name, amount) in hand.pot.antes.items())
        if (len(antes) < 2 or sum(hand.pot.committed.values()) != 0
                or sum(hand.pot.common.values()) != sum(hand.pot.antes.values())):
            return None
        won = sum(Decimal(self.clearMoneyString(m.group('POT'))) for m in self.re_CollectPot.finditer(hand.handText))
        uncalled = antes[-1][0] - antes[-2][0]
        if uncalled > 0 and won == sum(hand.pot.antes.values()):
            return (antes[-1][1], uncalled)
        return None

    def _isWalkWithoutUncalled(self, hand):
        """Everybody folded to the big blind, who collected the antes and twice the small blind"""
        # Hands before newFormat count an uncalled bet as collected, but that date is a guess.
        # In a walk the amount itself says which it is.
        if not hand.uncalledbets or len(hand.collectees) != 1:
            return False
        for street, acts in hand.actions.items():
            if street != 'BLINDSANTES' and [a for a in acts if a[1] != 'folds']:
                return False
        blinds = sorted(hand.pot.committed.values())
        if len(blinds) < 2 or hand.pot.committed[hand.collectees.keys()[0]] != blinds[-1]:
            return False
        called = sum(blinds) - (blinds[-1] - blinds[-2])
        return sum(hand.collectees.values()) == called + sum(hand.pot.common.values()) + hand.pot.stp

    def readShownCards(self,hand):
        for m in self.re_ShownCards.finditer(hand.handText):
            if m.group('CARDS') is not None:
                cards = m.group('CARDS')
                cards = self.splitCards(cards)

                (shown, mucked) = (False, False)
                if m.group('SHOWED') == "shows": shown = True
                elif m.group('SHOWED') == "mucks": mucked = True

                #print "DEBUG: hand.addShownCards(%s, %s, %s, %s)" %(cards, m.group('PNAME'), shown, mucked)
                hand.addShownCards(cards=cards, player=m.group('PNAME'), shown=shown, mucked=mucked)
                
    def splitCards(self, cards):
        #Polish
        cards = cards.replace(u'Kreuz', 'c')
        cards = cards.replace(u'Karo', 'd')
        cards = cards.replace(u'Pik', 's')
        cards = cards.replace(u'Herz', 'h')
        cards = cards.replace(u'10', 'T')
        #Russian
        cards = cards.replace(u'\xd2', 'Q')
        cards = cards.replace(u'\xc2', 'A')
        cards = cards.replace(u'\xc4', 'J')
        #Spanish
        cards = self.re_Spanish_10.sub('T\g<1>', cards)
        cards = cards.replace(u't', 'h')
        cards = cards.replace(u'p', 's')
        cards = cards.replace(u'e', 'd')
        cards = cards.replace(u'o', 'h')
        #Dutch
        cards = cards.replace(u'B', 'J')
        cards = cards.replace(u'V', 'Q')
        cards = cards.replace(u'H', 'K')
        #Swedish
        cards = cards.replace(u'Kn', 'J')
        cards = cards.replace(u'D', 'Q')
        cards = cards.replace(u'E', 'A')
        cards = cards.split(', ')
        return cards

    @staticmethod
    def getTableTitleRe(type, table_name=None, tournament = None, table_number=None):
        # Tournament tables look like:
        # Tour NLH 50+5 Brouhaha ID #28353026 Table #7 Blinds: 200/400
        log.info("Pacific.getTableTitleRe: table_name='%s' tournament='%s' table_number='%s'" % (table_name, tournament, table_number))
        regex = "%s" % (table_name)
        if tournament:
            regex = "%s Table #%s" % (tournament, table_number)

        log.info("Pacific.getTableTitleRe: returns: '%s'" % (regex))
        return regex

    def readSummaryInfo(self, summaryInfoList):
        self.status = True
        return self.status
