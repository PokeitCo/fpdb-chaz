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

# TODO: straighten out discards for draw games

import sys
from HandHistoryConverter import *
from decimal_wrapper import Decimal
import BodogHistory
import ForumText
import GeneratedIds
import PokerStarsPlain
import PokerStarsSkins
import PokerStarsTranslate

# PokerStars HH Format

class PokerStars(HandHistoryConverter):

    # Class Variables

    sitename = "PokerStars"
    filetype = "text"
    codepage = ("utf8", "cp1252", "ISO-8859-1")
    siteId   = 2 # Needs to match id entry in Sites database
    sym = {'USD': "\$", 'CAD': "\$", 'T$': "", "EUR": "\xe2\x82\xac", "GBP": "\£", "play": "", "INR": "\₹", "CNY": "\¥"}         # ADD Euro, Sterling, etc HERE
    substitutions = {
                     'LEGAL_ISO' : "USD|EUR|GBP|CAD|FPP|SC|INR|CNY|RMB",      # legal ISO currency codes
                            'LS' : u"\$|\xe2\x82\xac|\u20ac|\£|\u20b9|\¥|Rs\.\s|", # legal currency symbols - Euro(cp1252, utf-8)
                           'PLYR': r'\s?(?P<PNAME>.+?)',
                            'CUR': u"(\$|\xe2\x82\xac|\u20ac||\£|\u20b9|\¥|Rs\.\s|)",
                          'BRKTS': r'(?:\((?:button|small blind|big blind|button blind|small blind/button|straddle|giant blind)\) )*',
                    }

    # translations from captured groups to fpdb info strings
    Lim_Blinds = {      '0.04': ('0.01', '0.02'),         '0.08': ('0.02', '0.04'),
                        '0.10': ('0.02', '0.05'),         '0.20': ('0.05', '0.10'),
                        '0.40': ('0.10', '0.20'),         '0.50': ('0.10', '0.25'),
                        '1.00': ('0.25', '0.50'),         '1': ('0.25', '0.50'),
                        '2.00': ('0.50', '1.00'),         '2': ('0.50', '1.00'),
                        '4.00': ('1.00', '2.00'),         '4': ('1.00', '2.00'),
                        '6.00': ('1.00', '3.00'),         '6': ('1.00', '3.00'),
                        '8.00': ('2.00', '4.00'),         '8': ('2.00', '4.00'),
                       '10.00': ('2.00', '5.00'),        '10': ('2.00', '5.00'),
                       '16.00': ('4.00', '8.00'),        '16': ('4.00', '8.00'),
                       '20.00': ('5.00', '10.00'),       '20': ('5.00', '10.00'),
                       '30.00': ('10.00', '15.00'),      '30': ('10.00', '15.00'),
                       '40.00': ('10.00', '20.00'),      '40': ('10.00', '20.00'),
                       '50.00': ('10.00', '25.00'),      '50': ('10.00', '25.00'),
                       '60.00': ('15.00', '30.00'),      '60': ('15.00', '30.00'),
                       '80.00': ('20.00', '40.00'),      '80': ('20.00', '40.00'),
                      '100.00': ('25.00', '50.00'),     '100': ('25.00', '50.00'),
                      '150.00': ('50.00', '75.00'),     '150': ('50.00', '75.00'),
                      '200.00': ('50.00', '100.00'),    '200': ('50.00', '100.00'),
                      '400.00': ('100.00', '200.00'),   '400': ('100.00', '200.00'),
                      '500.00': ('100.00', '250.00'),   '500': ('100.00', '250.00'),
                      '600.00': ('150.00', '300.00'),   '600': ('150.00', '300.00'),
                      '800.00': ('200.00', '400.00'),   '800': ('200.00', '400.00'),
                     '1000.00': ('250.00', '500.00'),  '1000': ('250.00', '500.00'),
                     '2000.00': ('500.00', '1000.00'), '2000': ('500.00', '1000.00'),
                     '4000.00': ('1000.00', '2000.00'), '4000': ('1000.00', '2000.00'),
                    '10000.00': ('2500.00', '5000.00'), '10000': ('2500.00', '5000.00'),
                    '20000.00': ('5000.00', '10000.00'),'20000': ('5000.00', '10000.00'),
                    '40000.00': ('10000.00', '20000.00'),'40000': ('10000.00', '20000.00'),
                  }

    limits = {
              'No Limit':'nl',
              'NO LIMIT':'nl',
              'Pot Limit':'pl',
              'POT LIMIT':'pl',
              'Fixed Limit':'fl',
              'Limit':'fl',
              'LIMIT':'fl' ,
              'Pot Limit Pre-Flop, No Limit Post-Flop': 'pn'
              }
    games = {                          # base, category
                              "Hold'em" : ('hold','holdem'),
                         'All-In Poker' : ('hold','holdem'),   # all-in or fold cash tables, with a cap
                         'All-in Poker' : ('hold','holdem'),   # the same, in Portuguese
                              "HOLD'EM" : ('hold','holdem'),
                           "6+ Hold'em" : ('hold','6_holdem'),
                                'Omaha' : ('hold','omahahi'),
                                'OMAHA' : ('hold','omahahi'),
                          'Omaha Hi/Lo' : ('hold','omahahilo'),
                          'OMAHA HI/LO' : ('hold','omahahilo'),
                         '5 Card Omaha' : ('hold', '5_omahahi'),
                        'Omaha 5 Cards' : ('hold', '5_omahahi'),
                   '5 Card Omaha Hi/Lo' : ('hold', '5_omaha8'),
                         '6 Card Omaha' : ('hold', '6_omahahi'),
                        'Omaha 6 Cards' : ('hold', '6_omahahi'),
                   '6 Card Omaha Hi/Lo' : ('hold', '6_omaha8'),
                           'Courchevel' : ('hold', 'cour_hi'),
                               'Fusion' : ('hold', 'fusion'),
                     'Courchevel Hi/Lo' : ('hold', 'cour_hilo'),
                                 'Razz' : ('stud','razz'),
                                 'RAZZ' : ('stud','razz'),
                             '2-7 Razz' : ('stud','27_razz'),
                          '7 Card Stud' : ('stud','studhi'),
                          '7 CARD STUD' : ('stud','studhi'),
                    '7 Card Stud Hi/Lo' : ('stud','studhilo'),
                    '7 CARD STUD HI/LO' : ('stud','studhilo'),
                               'Badugi' : ('draw','badugi'),
              'Triple Draw 2-7 Lowball' : ('draw','27_3draw'),
              'Single Draw 2-7 Lowball' : ('draw','27_1draw'),
                          '5 Card Draw' : ('draw','fivedraw')
               }
    mixes = {
                                 'HORSE': 'horse',
                                '8-Game': '8game',
                                '8-GAME': '8game',
                                  'HOSE': 'hose',
                         'Mixed PLH/PLO': 'plh_plo',
                         'Mixed NLH/PLO': 'nlh_plo',
                       'Mixed Omaha H/L': 'plo_lo',
                        'Mixed Hold\'em': 'mholdem',
                           'Mixed Omaha': 'momaha',
                           'Triple Stud': '3stud'
               } # Legal mixed games
    currencies = { u'€':'EUR', '$':'USD', '':'T$', u'£':'GBP', u'¥':'CNY', u'₹':'INR', 'Rs. ':'INR'}

    # Static regexes
    re_GameInfo     = re.compile(u"""
          (?P<SITE>PokerStars|POKERSTARS|Hive\sPoker|Full\sTilt|PokerMaster|Run\sIt\sOnce\sPoker|BetOnline|PokerBros|PokerBROS|SupremaPoker|MPLPoker|Sisal|Snai|Chico|Betfair|RedDragon|IgnitionCasino|SwCPoker|TigerGaming|SportsBetting|""" + PokerStarsSkins.NAMES + u"|" + ForumText.NAMES + u""")(?P<TITLE>\sGame|\sHand|\sHome\sGame|\sHome\sGame\sHand|Game|\s(Zoom|Rush)\sHand|\sGAME)\s\#(?P<HID>[0-9]+):\s+
          (\{.*\}\s+)?((?P<TOUR>((Zoom|Rush)\s)?(Tournament|TOURNAMENT))(\s\(.+?\))?\s?\#   # open paren of tournament info; SwCPoker: 'Tournament (Name)#N'
          (?P<TOURNO>\d+),\s(Table\s\#(?P<HIVETABLE>\d+),\s)?
          # here's how I plan to use LS
          (?P<BUYIN>(?P<BIAMT>[%(LS)s\d\.]+)?\+?(?P<BIRAKE>((?!\s6\+\sHold)[%(LS)s\d\.])+)?\+?(?P<BOUNTY>((?!\s6\+\sHold)[%(LS)s\d\.])+)?\s?(?P<TOUR_ISO>%(LEGAL_ISO)s)?|Freeroll|)(\s+)?(-\s)?
          (\s.+?,)?
          )?
          # close paren of tournament info
          (?P<MIXED>HORSE|8\-Game|8\-GAME|HOSE|Mixed\sOmaha\sH/L|Mixed\sHold\'em|Mixed\sPLH/PLO|Mixed\sNLH/PLO|Mixed\sOmaha|Triple\sStud)?\s?\(?
          (?P<SPLIT>Split)?\s?
          ((Tempest|Showtime)\s)?       # Hold'em with a third blind and a cap; Hold'em where folded cards are shown
          (?P<GAME>All\-[Ii]n\sPoker|Hold\'em|HOLD\'EM|Hold\'em|6\+\sHold\'em|2\-7\sRazz|Razz|RAZZ|7\sCard\sStud|7\sCARD\sSTUD|7\sCard\sStud\sHi/Lo|7\sCARD\sSTUD\sHI/LO|Omaha|OMAHA|Omaha\sHi/Lo|OMAHA\sHI/LO|Badugi|Triple\sDraw\s2\-7\sLowball|Single\sDraw\s2\-7\sLowball|5\sCard\sDraw|(5|6)\sCard\sOmaha(\sHi/Lo)?|Omaha\s(5|6)\sCards|Courchevel(\sHi/Lo)?|Fusion)\s
          (?P<LIMIT>No\sLimit|NO\sLIMIT|Fixed\sLimit|Limit|LIMIT|Pot\sLimit|POT\sLIMIT|Pot\sLimit\sPre\-Flop,\sNo\sLimit\sPost\-Flop)\)?,?\s
          (Anonymous\s)?                # IgnitionCasino anonymous tables
          (-\s)?
          (?P<SHOOTOUT>Match.*,\s)?
          ((Level|LEVEL)\s+((?P<LEVEL>[IVXLC\d]+)\s)?)?
          \(?                            # open paren of the stakes
          (?P<CURRENCY>%(LS)s|)?
          (ante\s\d+,\s)?
          ((?P<SB>[.0-9]+)/(%(LS)s)?(?P<BB>[.0-9]+)(/(%(LS)s)?[.0-9]+(?=\s-\s[^)]*Cap))?(\s-\sAnte\s(%(LS)s)?[.0-9]+)?|Button\sBlind(\s|\xc2\s|\ufffd)(?P<CURRENCY1>%(LS)s|)(?P<BUB>[.0-9]+)\s\-\sAnte(\s|\xc2\s|\ufffd)(%(LS)s)?[.0-9]+\s)   # a no-break space can be damaged
          (?P<CAP>\s-\s[%(LS)s]?(?P<CAPAMT>[.0-9]+)\sCap\s-\s)?        # Optional Cap part
          \s?(?P<ISO>%(LEGAL_ISO)s)?
          \)                        # close paren of the stakes
          (?P<BLAH2>\s\[(ADM|AAMS)\sID:\s([A-Z0-9]+|unknown)\])?         # AAMS/ADM ID: in .it HH's
          \s-\s
          (?P<DATETIME>.*$)
        """ % substitutions, re.MULTILINE|re.VERBOSE)

    re_DamagedCurrency = re.compile(u"^[^\\n]*(?:Hand|Game) \\#\\d+:[^\\n]*(?:\xe2\u201a\xac|\xc2\xa3)\\d", re.MULTILINE)

    re_PlayerInfo   = re.compile(u"""
          ^\s?Seat\s(?P<SEAT>[0-9]+):\s
          (?P<PNAME>.*)\s
          \((%(LS)s)?(?P<CASH>[,.0-9]+)\sin\schips
          (,\s(%(LS)s)?(?P<BOUNTY>[,.0-9]+)\sbounty)?
          \)
          (?P<SITOUT>\sis\ssitting\sout)?""" % substitutions,
          re.MULTILINE|re.VERBOSE)

    re_HandInfo     = re.compile("""
          ^\s?Table\s(ID\s)?\'(?P<TABLE>.+?)\'(\(\d+\))?\s
          ((?P<MAX>\d+)-[Mm]ax\s)?
          (?P<PLAY>\(Play\sMoney\)\s)?
          (\(Real\sMoney\)\s)?
          (Seat\s\#(?P<BUTTON>\d+)\sis\sthe\sbutton)?""",
          re.MULTILINE|re.VERBOSE)

    re_Identify     = re.compile(u'((PokerStars|POKERSTARS|Hive\sPoker|Full\sTilt|PokerMaster|Run\sIt\sOnce\sPoker|BetOnline|PokerBros|PokerBROS|SupremaPoker|MPLPoker|Sisal|Snai|Chico|Betfair|RedDragon|IgnitionCasino|SwCPoker|TigerGaming|SportsBetting)(\sGame|\sHand|\sHome\sGame|\sHome\sGame\sHand|Game|\s(Zoom|Rush)\sHand|\sGAME)\s\#\d+:|' + PokerStarsSkins.IDENTIFY + u'|' + PokerStarsTranslate.IDENTIFY + u'|' + ForumText.IDENTIFY + u'|' + BodogHistory.IDENTIFY + u')')
    re_SplitHands   = re.compile('(?:\s?\n){2,}|\n(?=BetRivers\sPoker\sHand\s\#)')
    re_TailSplitHands   = re.compile('(\n\n\n+)')
    re_Button       = re.compile('Seat #(?P<BUTTON>\d+) is the button', re.MULTILINE)
    re_Board        = re.compile(r"\[(?P<CARDS>.+)\]")
    re_BadFlop      = re.compile(r"\*\*\* FLOP \*\*\* \[(?P<CARDS>\S\S( \S\S){3,})\]")
    re_SummaryBoard = re.compile(r"^Board \[(?P<FLOP>\S\S \S\S \S\S)", re.MULTILINE)
    re_BadRiver     = re.compile(r"(?P<TOP>\*\*\* RIVER \*\*\* \[(?P<BOARD>\S\S \S\S \S\S \S\S)\] )\[(\S\S( \S\S){3,})?\]")
    re_WholeBoard   = re.compile(r"^Board \[(?P<BOARD>\S\S \S\S \S\S \S\S) (?P<RIVER>\S\S)\]", re.MULTILINE)
    re_Board2       = re.compile(r"\[(?P<C1>\S\S)\] \[(\S\S)?(?P<C2>\S\S) (?P<C3>\S\S)\]")
    re_DateTime1     = re.compile("""(?P<Y>[0-9]{4})\/(?P<M>[0-9]{2})\/(?P<D>[0-9]{2})[\- ]+(?P<H>[0-9]+):(?P<MIN>[0-9]+):(?P<S>[0-9]+)(\s(?P<TZ>[A-Z]+)(?![A-Za-z]))?""", re.MULTILINE)
    re_DateTime2     = re.compile("""(?P<Y>[0-9]{4})\/(?P<M>[0-9]{2})\/(?P<D>[0-9]{2})[\- ]+(?P<H>[0-9]+):(?P<MIN>[0-9]+)""", re.MULTILINE)
    # revised re including timezone (not currently used):
    #re_DateTime     = re.compile("""(?P<Y>[0-9]{4})\/(?P<M>[0-9]{2})\/(?P<D>[0-9]{2})[\- ]+(?P<H>[0-9]+):(?P<MIN>[0-9]+):(?P<S>[0-9]+) \(?(?P<TZ>[A-Z0-9]+)""", re.MULTILINE)

    # These used to be compiled per player, but regression tests say
    # we don't have to, and it makes life faster.
    re_PostSB           = re.compile(r"^%(PLYR)s: posts small blind %(CUR)s(?P<SB>[,.0-9]+)" %  substitutions, re.MULTILINE)
    re_PostBB           = re.compile(r"^%(PLYR)s: posts big blind %(CUR)s(?P<BB>[,.0-9]+)" %  substitutions, re.MULTILINE)
    re_PostBUB          = re.compile(r"^%(PLYR)s: posts button blind %(CUR)s(?P<BUB>[,.0-9]+)" %  substitutions, re.MULTILINE)
    re_Antes            = re.compile(r"^%(PLYR)s: posts the ante %(CUR)s(?P<ANTE>[,.0-9]+)" % substitutions, re.MULTILINE)
    re_BringIn          = re.compile(r"^%(PLYR)s: brings[- ]in( low|) for %(CUR)s(?P<BRINGIN>[,.0-9]+)" % substitutions, re.MULTILINE)
    re_PostBoth         = re.compile(r"^%(PLYR)s: posts small \& big blinds %(CUR)s(?P<SBBB>[,.0-9]+)" %  substitutions, re.MULTILINE)
    re_PostStraddle     = re.compile(r"^%(PLYR)s: posts (?:straddle|giant blind) %(CUR)s(?P<STRADDLE>[,.0-9]+)" %  substitutions, re.MULTILINE)
    re_Action           = re.compile(r"""
                        ^%(PLYR)s:(?P<ATYPE>\sbets|\schecks|\sraises|\scalls|\sfolds|\sdiscards|\sstands\spat)
                        (\s%(CUR)s(?P<BET>[,.\d]+))?(\sto\s%(CUR)s(?P<BETTO>[,.\d]+))?  # the number discarded goes in <BET>
                        \s*(and\sis\sall.in)?
                        (and\shas\sreached\sthe\s[%(CUR)s\d\.,]+\scap)?
                        (\son|\scards?)?
                        (\s\(disconnect\))?
                        (\s\[(?P<CARDS>.+?)\])?\s*$"""
                         %  substitutions, re.MULTILINE|re.VERBOSE)
    re_NoGame           = re.compile(r"^\W*(?P<ID>PokerStars (Zoom )?Hand #\d+:)\s+(?P<LIMIT>Pot Limit \()", re.UNICODE)
    # What a player did, without how much a raise added: told again after a lost connection, that part can be wrong
    re_Told             = re.compile(r"^(?P<WHO>.+): (?P<WHAT>posts .+?|folds|checks|bets .+?|calls .+?|raises \S+ to .+?)[ \t]*$", re.MULTILINE)
    re_StreetCards      = re.compile(r"^(?P<NAME>\*\*\* (?:FLOP|TURN|RIVER) \*\*\*|Board) (?P<CARDS>\[.+\])[ \t]*$", re.MULTILINE)
    re_TwoBoards        = re.compile(r"^\*\*\* (FIRST|SECOND|THIRD) ", re.MULTILINE)
    re_DealtAgain       = re.compile(r"^(?P<DEALT>Dealt to .+ )\[(?P<CARDS>[^\[\]]+?)(?: (?P=CARDS))*\] \[(?P=CARDS)\][ \t]*$", re.MULTILINE)
    re_TwoCards         = re.compile(r"^\*\*\* HOLE CARDS \*\*\*\s*^Dealt to .+ \[\S\S \S\S\]\s*$", re.MULTILINE)
    re_ShowdownAction   = re.compile(r"^%s: shows \[(?P<CARDS>.*)\]" % substitutions['PLYR'], re.MULTILINE)
    re_sitsOut          = re.compile("^%s sits out" %  substitutions['PLYR'], re.MULTILINE)
    #re_ShownCards       = re.compile("^Seat (?P<SEAT>[0-9]+): %(PLYR)s %(BRKTS)s(?P<SHOWED>showed|mucked) \[(?P<CARDS>.*)\]( and (lost|(won|collected) \(%(CUR)s(?P<POT>[.\d]+)\)) with (?P<STRING>.+?)(,\sand\s(won\s\(%(CUR)s[.\d]+\)|lost)\swith\s(?P<STRING2>.*))?)?$" % substitutions, re.MULTILINE)
    re_CollectPot       = re.compile(r"Seat (?P<SEAT>[0-9]+): %(PLYR)s %(BRKTS)s(collected|showed \[.*\] and (won|collected)) \(?%(CUR)s(?P<POT>[,.\d]+)\)?(, mucked| with.*|)" %  substitutions, re.MULTILINE)
    #Vinsand88 cashed out the hand for $2.19 | Cash Out Fee $0.02
    re_CollectPot2      = re.compile(r"^%(PLYR)s (collected|cashed out the hand for) %(CUR)s(?P<POT>[,.\d]+)" %  substitutions, re.MULTILINE)
    #Player1: shows [Ac 8c] (a flush, Ace high)
    re_ShowdownString   = re.compile(r"^%s: shows \[(?P<CARDS>[^\[\]]+)\] \((?P<STRING>.+)\)[ \t]*$" % substitutions['PLYR'], re.MULTILINE)
    re_CashedOut        = re.compile(r"cashed\sout\sthe\shand")
    re_WinningRankOne   = re.compile(u"^%(PLYR)s wins the tournament and receives %(CUR)s(?P<AMT>[,\.0-9]+) - congratulations!$" %  substitutions, re.MULTILINE)
    re_WinningRankOther = re.compile(u"^%(PLYR)s finished the tournament in (?P<RANK>[0-9]+)(st|nd|rd|th) place and received %(CUR)s(?P<AMT>[,.0-9]+)\.$" %  substitutions, re.MULTILINE)
    re_RankOther        = re.compile(u"^%(PLYR)s finished the tournament in (?P<RANK>[0-9]+)(st|nd|rd|th) place$" %  substitutions, re.MULTILINE)
    re_Cancelled        = re.compile('Hand\scancelled', re.MULTILINE)
    re_Uncalled         = re.compile('Uncalled bet \(%(CUR)s(?P<BET>[,.\d]+)\) returned to' %  substitutions, re.MULTILINE)
    re_EmptyCard        = re.compile("^\[\]", re.MULTILINE)
    #APTEM-89 wins the $0.27 bounty for eliminating Hero
    #ChazDazzle wins the 22000 bounty for eliminating berkovich609
    #JKuzja, vecenta split the $50 bounty for eliminating ODYSSES
    re_Bounty           = re.compile(u"^%(PLYR)s (?P<SPLIT>split|wins) the %(CUR)s(?P<AMT>[,\.0-9]+) bounty for eliminating (?P<ELIMINATED>.+?)$" %  substitutions, re.MULTILINE)
    #Amsterdam71 wins $19.90 for eliminating MuKoJla and their own bounty increases by $19.89 to $155.32
    #Amsterdam71 wins $4.60 for splitting the elimination of Frimble11 and their own bounty increases by $4.59 to $41.32
    #Amsterdam71 wins the tournament and receives $230.36 - congratulations!
    re_Progressive      = re.compile(u"""
                        ^%(PLYR)s\swins\s%(CUR)s(?P<AMT>[,\.0-9]+)\s
                        for\s(splitting\sthe\selimination\sof|eliminating)\s(?P<ELIMINATED>.+?)\s
                        and\stheir\sown\sbounty\sincreases\sby\s%(CUR)s(?P<INCREASE>[\.0-9]+)\sto\s%(CUR)s(?P<ENDAMT>[\.0-9]+)$"""
                         %  substitutions, re.MULTILINE|re.VERBOSE)
    re_Rake             = re.compile(u"""
                        Total\spot\s%(CUR)s(?P<POT>[,\.0-9]+)(.+?)?\s\|\sRake\s%(CUR)s(?P<RAKE>[,\.0-9]+)"""
                         %  substitutions, re.MULTILINE|re.VERBOSE)

    re_STP             = re.compile(u"""
                        STP\sadded:\s%(CUR)s(?P<AMOUNT>[,\.0-9]+)"""
                         %  substitutions, re.MULTILINE|re.VERBOSE)

    def compilePlayerRegexs(self,  hand):
        players = set([player[1] for player in hand.players])
        if not players <= self.compiledPlayers: # x <= y means 'x is subset of y'
            self.compiledPlayers = players
            player_re = "(?P<PNAME>" + "|".join(map(re.escape, players)) + ")"
            subst = {
                'PLYR': player_re,
                'BRKTS': r'(?:\((?:button|small blind|big blind|button blind|small blind/button|straddle|giant blind)\) )*',
                'CUR': u"(\$|\xe2\x82\xac|\u20ac||\£|)"
            }
            if self.siteId == 26:
                self.re_HeroCards = re.compile(r"^Dealt to (?P<PNAME>(?![A-Z][a-z]+\s[A-Z]).+?)(?: \[(?P<OLDCARDS>.+?)\])?( \[(?P<NEWCARDS>.+?)\])" % subst, re.MULTILINE)
                self.re_ShownCards = re.compile("^Seat (?P<SEAT>[0-9]+): %(PLYR)s %(BRKTS)s(?P<SHOWED>showed|mucked) \[(?P<CARDS>.*)\]( and (lost|(won|collected) %(CUR)s(?P<POT>[,\.\d]+) with (?P<STRING>.+?))(,\sand\s(lost|won\s%(CUR)s[\.\d]+\swith\s(?P<STRING2>.*)))?)?[ \t]*$" % subst, re.MULTILINE)
            else:
                self.re_HeroCards = re.compile(r"^Dealt to %(PLYR)s(?: \[(?P<OLDCARDS>.+?)\])?( \[(?P<NEWCARDS>.+?)\])" % subst, re.MULTILINE)
                self.re_ShownCards = re.compile("^Seat (?P<SEAT>[0-9]+): %(PLYR)s %(BRKTS)s(?P<SHOWED>showed|mucked) \[(?P<CARDS>.*)\]( and (lost|(won|collected) \(%(CUR)s(?P<POT>[,\.\d]+)\)) with (?P<STRING>.+?)(,\sand\s(won\s\(%(CUR)s[\.\d]+\)|lost)\swith\s(?P<STRING2>.*))?)?[ \t]*$" % subst, re.MULTILINE)

    def readSupportedGames(self):
        return [["ring", "hold", "nl"],
                ["ring", "hold", "pl"],
                ["ring", "hold", "fl"],
                ["ring", "hold", "pn"],

                ["ring", "stud", "fl"],

                ["ring", "draw", "fl"],
                ["ring", "draw", "pl"],
                ["ring", "draw", "nl"],

                ["tour", "hold", "nl"],
                ["tour", "hold", "pl"],
                ["tour", "hold", "fl"],
                ["tour", "hold", "pn"],

                ["tour", "stud", "fl"],

                ["tour", "draw", "fl"],
                ["tour", "draw", "pl"],
                ["tour", "draw", "nl"],
                ]

    def readFile(self):
        read = HandHistoryConverter.readFile(self)
        if self.obs.lstrip(u'\ufeff').startswith(GeneratedIds.FORUM):
            self.obs = self.whole_file = ForumText.toStars(self.obs)
        return read

    def processHand(self, handText):
        if self.isPartial(handText):
            raise FpdbHandPartial(_("Could not identify as a %s hand") % self.sitename)
        handText = self.undamaged(handText)
        try:
            handText = PokerStarsTranslate.translate(handText)
        except PokerStarsTranslate.UnknownPhrase, e:
            log.error(_("PokerStarsToFpdb.processHand: line not translated: '%s'") % e.args[0])
            raise FpdbParseError
        try:
            handText = PokerStarsPlain.toStars(handText)
        except PokerStarsPlain.NotUnderstood, e:
            log.error(_("PokerStarsToFpdb.processHand: plain layout: %s") % e.args[0])
            raise FpdbParseError
        try:
            handText = BodogHistory.toStars(handText)
        except BodogHistory.NotUnderstood, e:
            log.error(_("PokerStarsToFpdb.processHand: Bodog history: %s") % e.args[0])
            raise FpdbParseError
        return HandHistoryConverter.processHand(self, self.nameFusion(self.toldOnce(PokerStarsSkins.toStars(handText))))

    def undamaged(self, handText):
        """A utf-8 file that some program took for cp1252 and saved as utf-8 again, so that a euro sign is three characters"""
        if not self.re_DamagedCurrency.search(handText):
            return handText
        try:
            # cp1252 leaves five bytes out, which programs keep as they are
            return ''.join([chr(ord(c)) if c in u'\x81\x8d\x8f\x90\x9d' else c.encode('cp1252') for c in handText]).decode('utf8')
        except UnicodeError:     # only a part of the text is damaged
            return handText.replace(u'\xe2\u201a\xac', u'\u20ac').replace(u'\xc2\xa3', u'\xa3')

    def toldOnce(self, handText):
        """When the player's connection was lost, PokerStars can write what happened so far, and then the whole hand from the
        blinds on. The cards are added up: '*** TURN *** [3s 6d Tc 3s 6d Tc] [5h]'. This leaves the second telling, or the
        text as it was when the two don't tell the same. A connection lost twice gives three tellings."""
        told = list(self.re_Told.finditer(handText))
        if not told or not told[0].group('WHAT').startswith('posts '):
            return handText
        starts = [i for i, m in enumerate(told) if m.group() == told[0].group()]
        again = starts[-1]
        if again == 0:
            return handText
        def acts(ms):
            return [(m.group('WHO'), re.sub(r'^raises \S+ ', 'raises ', m.group('WHAT'))) for m in ms]
        before, rest = [handText[told[a].start():told[b].start()] for a, b in zip(starts, starts[1:])], handText[told[again].start():]
        if '*** HOLE CARDS ***' not in before[0]:
            return handText
        for a, b in zip(starts, starts[1:]):
            if acts(told[a:b]) != acts(told[again:])[:b - a]:
                return handText
        if self.re_TwoBoards.search(handText):
            return handText
        if '*** HOLE CARDS ***' not in rest:
            rest = re.sub(r'(?m)^Dealt to ', '*** HOLE CARDS ***\nDealt to ', rest, 1)
        before, rest = [self.re_DealtAgain.sub(r'\g<DEALT>[\g<CARDS>]', part) for part in before], self.re_DealtAgain.sub(r'\g<DEALT>[\g<CARDS>]', rest)
        dealt = [[l.strip() for l in part.split('\n') if l.startswith('Dealt to ')][:1] for part in before + [rest]]
        if [d for d in dealt if d != dealt[0]]:
            return handText

        # The cards of each street are the last ones on its line, after those of the first telling and the streets before it
        def streets(text):
            return [(m.group('NAME'), re.findall(r'\[([^\[\]]+)\]', m.group('CARDS'))[-1].split())
                    for m in self.re_StreetCards.finditer(text) if m.group('NAME') != 'Board']
        first, second = [streets(part) for part in before], streets(rest)
        if [f for f in first if second[:len(f)] != f] or [s[0][4:-4] for s in second] != ['FLOP', 'TURN', 'RIVER'][:len(second)]:
            return handText
        shown, board = sum([s[1] for f in first for s in f], []), []
        def cards(m):
            groups = [g.split() for g in re.findall(r'\[([^\[\]]+)\]', m.group('CARDS'))]
            if m.group('NAME') == 'Board':
                if groups[-1][-len(board):] != board:
                    raise ValueError
                return 'Board [%s]' % ' '.join(board)
            if set(sum(groups[:-1], [])) - set(shown + board):
                raise ValueError
            known = ' [%s]' % ' '.join(board) if board else ''
            board.extend(groups[-1])
            return '%s%s [%s]' % (m.group('NAME'), known, ' '.join(groups[-1]))
        try:
            return handText[:told[0].start()] + self.re_StreetCards.sub(cards, rest)
        except ValueError:
            return handText

    def nameFusion(self, handText):
        # Fusion's cash hands of 2018 don't name the game: '#1:   Pot Limit ($2.50/$5.00 USD)'. Two cards dealt give it
        # away: the only other pot limit game with two is Hold'em, and that is always named
        m = self.re_NoGame.search(handText)
        if m and self.re_TwoCards.search(handText):
            return handText[:m.end('ID')] + ' Fusion ' + handText[m.start('LIMIT'):]
        return handText

    def determineGameType(self, handText):
        info = {}
        m = self.re_GameInfo.search(handText)
        if not m:
            tmp = handText[0:200]
            log.error(_("PokerStarsToFpdb.determineGameType: '%s'") % tmp)
            raise FpdbParseError

        mg = m.groupdict()
        if 'LIMIT' in mg:
            info['limitType'] = self.limits[mg['LIMIT']]
        if 'GAME' in mg:
            (info['base'], info['category']) = self.games[mg['GAME']]
        if 'SB' in mg and mg['SB'] is not None:
            info['sb'] = mg['SB']
        if 'BB' in mg and mg['BB'] is not None:
            info['bb'] = mg['BB']
        if 'BUB' in mg and mg['BUB'] is not None:
            info['sb'] = '0'
            info['bb'] = mg['BUB']
        if 'CURRENCY1' in mg and mg['CURRENCY1'] is not None:
            info['currency'] = self.currencies[mg['CURRENCY1']]
        elif 'CURRENCY' in mg:
            info['currency'] = self.currencies[mg['CURRENCY']]
        if 'MIXED' in mg:
            if mg['MIXED'] is not None: info['mix'] = self.mixes[mg['MIXED']]
        if 'Zoom' in mg['TITLE'] or 'Rush' in mg['TITLE']:
            info['fast'] = True
        else:
            info['fast'] = False
        if 'Home' in mg['TITLE']:
            info['homeGame'] = True
        else:
            info['homeGame'] = False
        # Stored as Hold'em, so the buy-in type is what tells these two apart in a report.
        # Not a named group: readHandInfo goes through the groups in dict order, and one more changes that order.
        variant = re.search(r"(Tempest|Showtime)\s(?=Hold'em)", m.group(0))
        if variant:
            info['buyinType'] = variant.group(1).lower()
        elif 'CAP' in mg and mg['CAP'] is not None:
            info['buyinType'] = 'cap'
        else:
            info['buyinType'] = 'regular'
        if 'SPLIT' in mg and mg['SPLIT'] == 'Split':
            info['split'] = True
        else:
            info['split'] = False
        if 'SITE' in mg:
            # One converter reads every hand in a file: start each hand from the
            # site the converter was made for, so a skin's site does not stick.
            if not hasattr(self, 'baseSite'):
                self.baseSite = (self.sitename, self.siteId)
            (self.sitename, self.siteId) = self.baseSite
            if mg['SITE'] == 'PokerMaster':
                self.sitename = "PokerMaster"
                self.siteId   = 25
                m1  = self.re_HandInfo.search(handText,re.DOTALL)
                if m1 and '_5Cards_' in m1.group('TABLE'):
                    info['category'] = '5_omahahi'
            elif mg['SITE'] == 'Run It Once Poker':
                self.sitename = "Run It Once Poker"
                self.siteId   = 26
            elif mg['SITE'] == 'BetOnline':
                self.sitename = 'BetOnline'
                self.siteId = 19
            elif mg['SITE'] in ('PokerBros', 'PokerBROS'):
                self.sitename = 'PokerBros'
                self.siteId = 29
            elif mg['SITE'] in ('Chico', 'SportsBetting', 'TigerGaming'):
                # Chico is BetOnline's network (BetOnline, SportsBetting.ag, Tiger Gaming)
                self.sitename = 'BetOnline'
                self.siteId = 19
            elif mg['SITE'] == 'RedDragon':
                # Standalone Chinese-market room (own player pool); Stars-format HHs
                self.sitename = 'RedDragon'
                self.siteId = 32
            elif mg['SITE'] == 'Betfair':
                # Betfair moved to the PokerStars platform; new HHs are Stars-format
                self.sitename = 'Betfair'
                self.siteId = 7
            elif mg['SITE'] == 'IgnitionCasino':
                # Stars-format export of Ignition/Bovada hands
                self.sitename = 'Bovada'
                self.siteId = 21
            elif mg['SITE'] == 'SwCPoker':
                # Seals With Clubs' current client writes Stars-format HHs
                self.sitename = 'SealsWithClubs'
                self.siteId = 23
            elif mg['SITE'] in PokerStarsSkins.SITES:
                (self.sitename, self.siteId) = PokerStarsSkins.SITES[mg['SITE']]
                if mg['SITE'] == 'BetPlay':
                    info['currency'] = 'COP'
            elif mg['SITE'] in ForumText.BY_NAME:
                (self.sitename, self.siteId) = ForumText.BY_NAME[mg['SITE']]
            # Sisal (Dec 2024) and Snai (2026) moved their players onto the PokerStars.it network and write
            # exact PokerStars-format HHs, so they import as PokerStars.

        if 'TOURNO' in mg and mg['TOURNO'] is None:
            info['type'] = 'ring'
        else:
            info['type'] = 'tour'
            if 'ZOOM' in mg['TOUR']:
                info['fast'] = True

        if info.get('currency') in ('T$', None) and info['type']=='ring':
            info['currency'] = 'play'

        if info['limitType'] == 'fl' and info['bb'] is not None:
            if info['type'] == 'ring' and info['base'] != 'stud':
                try:
                    info['sb'], info['bb'] = self.limitBlinds(mg, handText)
                except KeyError:
                    tmp = handText[0:200]
                    log.error(_("PokerStarsToFpdb.determineGameType: Lim_Blinds has no lookup for '%s' - '%s'") % (mg['BB'], tmp))
                    raise FpdbParseError
            else:
                info['sb'] = str((Decimal(mg['SB'])/2).quantize(Decimal("0.01")))
                info['bb'] = str(Decimal(mg['SB']).quantize(Decimal("0.01")))

        return info

    def limitBlinds(self, mg, handText):
        """The blinds of a fixed limit cash game, whose header gives the bets."""
        if mg['BB'] not in self.Lim_Blinds and Decimal(mg['BB']) == 2 * Decimal(mg['SB']):
            return str(Decimal(mg['SB']) / 2), mg['SB']
        return self.Lim_Blinds[mg['BB']]

    def dayBeforeMonth(self, handid, text):
        """The time (UTC) of a hand dated year/day/month, "2018/15/12", or None.

        Some converted hands are dated like that. Their hand number is the table number followed by
        the time in milliseconds since 1970, which has to say the same time.
        """
        if len(handid) < 14:
            return None
        try:
            time = datetime.datetime.strptime(text, "%Y/%d/%m %H:%M:%S")
        except ValueError:
            return None
        if time != datetime.datetime.utcfromtimestamp(int(handid[-13:-3])):
            return None
        return HandHistoryConverter.changeTimezone(time, "UTC", "UTC")

    def readHandInfo(self, hand):
        # Copied without the summary, which is only read when the pot adds up (getRake). In a cash game only the summary has the rake
        if hand.gametype['type'] == 'tour' and '*** SUMMARY ***' not in hand.handText and self.re_CollectPot2.search(hand.handText):
            hand.noSummary = True
            hand.handText = hand.handText.rstrip() + '\n*** SUMMARY ***\n'
        #First check if partial
        if hand.handText.count('*** SUMMARY ***')!=1:
            raise FpdbHandPartial(_("Hand is not cleanly split into pre and post Summary"))

        info = {}
        m  = self.re_HandInfo.search(hand.handText,re.DOTALL)
        m2 = self.re_GameInfo.search(hand.handText)
        if m is None or m2 is None:
            tmp = hand.handText[0:200]
            log.error(_("PokerStarsToFpdb.readHandInfo: '%s'") % tmp)
            raise FpdbParseError

        info.update(m.groupdict())
        info.update(m2.groupdict())

        #log.debug("readHandInfo: %s" % info)
        for key in info:
            if key == 'DATETIME':
                #2008/11/12 10:00:48 CET [2008/11/12 4:00:48 ET] # (both dates are parsed so ET date overrides the other)
                #2008/08/17 - 01:14:43 (ET)
                #2008/09/07 06:23:14 ET
                datetimestr = "2000/01/01 00:00:00"  # default used if time not found
                if self.siteId == 26:
                    m2 = self.re_DateTime2.finditer(info[key])
                    for a in m2:
                        datetimestr = "%s/%s/%s %s:%s:%s" % (a.group('Y'), a.group('M'),a.group('D'),a.group('H'),a.group('MIN'),'00')
                        #tz = a.group('TZ')  # just assume ET??
                        #print "   tz = ", tz, " datetime =", datetimestr
                    hand.startTime = datetime.datetime.strptime(datetimestr, "%Y/%m/%d %H:%M:%S") # also timezone at end, e.g. " ET"
                else:
                    m1 = self.re_DateTime1.finditer(info[key])
                    tz = "ET"
                    for a in m1:
                        datetimestr = "%s/%s/%s %s:%s:%s" % (a.group('Y'), a.group('M'),a.group('D'),a.group('H'),a.group('MIN'),a.group('S'))
                        tz = a.group('TZ') or "ET"
                        #print "   tz = ", tz, " datetime =", datetimestr
                    dayFirst = self.dayBeforeMonth(info['HID'], datetimestr)
                    if dayFirst:
                        hand.startTime = dayFirst
                        continue
                    hand.startTime = datetime.datetime.strptime(datetimestr, "%Y/%m/%d %H:%M:%S") # also timezone at end, e.g. " ET"
                    hand.startTime = HandHistoryConverter.changeTimezone(hand.startTime, tz, "UTC")

            if key == 'HID':
                hand.handid = info[key]
            if key == 'TOURNO' and info[key]!=None:
                hand.tourNo = info[key][-18:]
            if key == 'BUYIN':
                if hand.tourNo!=None:
                    #print "DEBUG: info['BUYIN']: %s" % info['BUYIN']
                    #print "DEBUG: info['BIAMT']: %s" % info['BIAMT']
                    #print "DEBUG: info['BIRAKE']: %s" % info['BIRAKE']
                    #print "DEBUG: info['BOUNTY']: %s" % info['BOUNTY']
                    if info[key].strip() == 'Freeroll':
                        hand.buyin = 0
                        hand.fee = 0
                        hand.buyinCurrency = "FREE"
                    elif info[key].strip() == '':
                        hand.buyin = 0
                        hand.fee = 0
                        hand.buyinCurrency = "NA"
                    else:
                        if info[key].find("$")!=-1:
                            hand.buyinCurrency="USD"
                        elif info[key].find(u"£")!=-1:
                            hand.buyinCurrency="GBP"
                        elif info[key].find(u"€")!=-1:
                            hand.buyinCurrency="EUR"
                        elif info[key].find(u"₹")!=-1:
                            hand.buyinCurrency="INR"
                        elif info[key].find("Rs. ")!=-1:
                            hand.buyinCurrency="INR"
                        elif info[key].find(u"¥")!=-1:
                            hand.buyinCurrency="CNY"
                        elif info[key].find("FPP")!=-1:
                            hand.buyinCurrency="PSFP"
                        elif info[key].find("SC")!=-1:
                            hand.buyinCurrency="PSFP"
                        elif re.match("^[0-9+]*$", info[key].strip()):
                            hand.buyinCurrency="play"
                        else:
                            #FIXME: handle other currencies, play money
                            log.error(_("PokerStarsToFpdb.readHandInfo: Failed to detect currency.") + " Hand ID: %s: '%s'" % (hand.handid, info[key]))
                            raise FpdbParseError

                        for part in ('BIAMT', 'BIRAKE', 'BOUNTY'):
                            if info[part]:
                                # "$13.70+$13.60+$2 .70 USD", "$15 + $1.50 -"
                                info[part] = re.sub(r'(?<=\d) (?=\.\d\d\s*$)', '', info[part]).strip()

                        info['BIAMT'] = info['BIAMT'].strip(u'$€£¥FPPSC₹')

                        if hand.buyinCurrency!="PSFP":
                            if info['BOUNTY'] != None:
                                # There is a bounty, Which means we need to switch BOUNTY and BIRAKE values
                                tmp = info['BOUNTY']
                                info['BOUNTY'] = info['BIRAKE']
                                info['BIRAKE'] = tmp
                                info['BOUNTY'] = info['BOUNTY'].strip(u'$€£¥₹') # Strip here where it isn't 'None'
                                hand.koBounty = int(100*Decimal(info['BOUNTY']))
                                hand.isKO = True
                            else:
                                hand.isKO = False

                            noFee = info['BIRAKE'] is None   # "$150 USD", "$0 USD"
                            info['BIRAKE'] = '0' if noFee else info['BIRAKE'].strip(u'$€£¥₹')

                            hand.buyin = int(100*Decimal(info['BIAMT'])) + hand.koBounty
                            hand.fee = int(100*Decimal(info['BIRAKE']))
                            if noFee and hand.buyin == 0:
                                hand.buyinCurrency = "FREE"
                        else:
                            hand.buyin = int(100*Decimal(info['BIAMT']))
                            hand.fee = 0
                    if 'Zoom' in info['TITLE'] or 'Rush' in info['TITLE']:
                        hand.isFast = True
                    else:
                        hand.isFast = False
                    if 'Home' in info['TITLE']:
                        hand.isHomeGame = True
                    else:
                        hand.isHomeGame = False
            if key == 'LEVEL':
                hand.level = info[key]
            if key == 'SHOOTOUT' and info[key] != None:
                hand.isShootout = True
            if key == 'TABLE':
                tablesplit = re.split(" ", info[key])
                if info['TOURNO'] is not None and info['HIVETABLE'] is not None:
                    hand.tablename = info['HIVETABLE']
                elif hand.tourNo != None and len(tablesplit)>1:
                    hand.tablename = tablesplit[1]
                else:
                    hand.tablename = info[key]
            if key == 'BUTTON':
                hand.buttonpos = info[key]
            if key == 'MAX' and info[key] != None:
                hand.maxseats = int(info[key])

        if 'Zoom' in self.in_path or 'Rush' in self.in_path:
            (hand.gametype['fast'], hand.isFast) = (True, True)

        if self.re_Cancelled.search(hand.handText):
            raise FpdbHandPartial(_("Hand '%s' was cancelled.") % hand.handid)

    def readButton(self, hand):
        m = self.re_Button.search(hand.handText)
        if m:
            hand.buttonpos = int(m.group('BUTTON'))
        else:
            log.info('readButton: ' + _('not found'))

    def readPlayerStacks(self, hand):
        pre, post = hand.handText.split('*** SUMMARY ***')
        m = self.re_PlayerInfo.finditer(pre)
        for a in m:
            hand.addPlayer(
                int(a.group('SEAT')),
                a.group('PNAME'),
                self.clearMoneyString(a.group('CASH')),
                None,
                a.group('SITOUT'),
                self.clearMoneyString(a.group('BOUNTY'))
            )

    def markStreets(self, hand):

        # There is no marker between deal and draw in Stars single draw games
        #  this upsets the accounting, incorrectly sets handsPlayers.cardxx and
        #  in consequence the mucked-display is incorrect.
        # Attempt to fix by inserting a DRAW marker into the hand text attribute

        if hand.gametype['category'] in ('27_1draw', 'fivedraw') and '*** DRAW ***' not in hand.handText:
            # isolate the first discard/stand pat line (thanks Carl for the regex)
            discard_split = re.split(r"(?:(.+(?: stands pat|: discards).+))", hand.handText,re.DOTALL)
            if len(hand.handText) == len(discard_split[0]):
                # handText was not split, no DRAW street occurred
                pass
            else:
                # DRAW street found, reassemble, with DRAW marker added
                discard_split[0] += "*** DRAW ***\r\n"
                hand.handText = ""
                for i in discard_split:
                    hand.handText += i

        # Some Omaha hands print the hero's cards as the flop. The summary has the real board
        m = self.re_BadFlop.search(hand.handText)
        board = self.re_SummaryBoard.search(hand.handText)
        if m and board:
            flop, wrong = board.group('FLOP'), re.escape(m.group('CARDS'))
            hand.handText = re.sub(r"(\*\*\* (?:FLOP|TURN|RIVER) \*\*\* \[)" + wrong, r"\g<1>" + flop, hand.handText)

        # Or they have the hero's cards, or nothing, as the river
        m, board = self.re_BadRiver.search(hand.handText), self.re_WholeBoard.search(hand.handText)
        if m and board and m.group('BOARD') == board.group('BOARD'):
            hand.handText = hand.handText.replace(m.group(), '%s[%s]' % (m.group('TOP'), board.group('RIVER')))

        # PREFLOP = ** Dealing down cards **
        # This re fails if,  say, river is missing; then we don't get the ** that starts the river.
        if hand.gametype['split']:
            m =  re.search(r"\*\*\* HOLE CARDS \*\*\*(?P<PREFLOP>.+(?=\*\*\* FIRST\sFLOP \*\*\*)|.+)"
                       r"(\*\*\* FIRST FLOP \*\*\* (?P<FLOP1>\[(\S\S ?)?\S\S \S\S\].+(?=\*\*\* SECOND\sFLOP \*\*\*)|.+))?"
                       r"(\*\*\* SECOND FLOP \*\*\* (?P<FLOP2>\[(\S\S ?)?\S\S \S\S\].+(?=\*\*\* FIRST\sTURN \*\*\*)|.+))?"
                       r"(\*\*\* FIRST TURN \*\*\* \[\S\S \S\S \S\S] (?P<TURN1>\[\S\S\].+(?=\*\*\* SECOND TURN \*\*\*)|.+))?"
                       r"(\*\*\* SECOND TURN \*\*\* \[\S\S \S\S \S\S] (?P<TURN2>\[\S\S\].+(?=\*\*\* FIRST RIVER \*\*\*)|.+))?"
                       r"(\*\*\* FIRST RIVER \*\*\* \[\S\S \S\S \S\S \S\S] (?P<RIVER1>\[\S\S\].+?(?=\*\*\* SECOND RIVER \*\*\*)|.+))?"
                       r"(\*\*\* SECOND RIVER \*\*\* \[\S\S \S\S \S\S \S\S] (?P<RIVER2>\[\S\S\].+))?", hand.handText,re.DOTALL)
        elif hand.gametype['base'] in ("hold"):
            if self.siteId == 19:
                m =  re.search(r"\*\*\* HOLE CARDS \*\*\*(?P<PREFLOP>(.+(?P<FLOPET>\[\S\S\]))?.+(?=\*\*\* FLOP \*\*\*)|.+)"
                           r"(\*\*\* FLOP \*\*\*(?P<FLOP> (\[\S\S\] )?\[(\S\S ?)?\S\S \S\S\].+(?=\*\*\* TURN \*\*\*)|.+))?"
                           r"(\*\*\* TURN \*\*\* \[\S\S \S\S \S\S\] (?P<TURN>\[\S\S\].+(?=\*\*\* RIVER \*\*\*)|.+))?"
                           r"(\*\*\* RIVER \*\*\* \[\S\S \S\S \S\S\]? \[?\S\S\] (?P<RIVER>\[\S\S\].+))?", hand.handText,re.DOTALL)
            else:
                m =  re.search(r"\*\*\* HOLE CARDS \*\*\*(?P<PREFLOP>(.+(?P<FLOPET>\[\S\S\]))?.+(?=\*\*\* (FIRST\s)?FLOP \*\*\*)|.+)"
                           r"(\*\*\* FLOP \*\*\*(?P<FLOP> (\[\S\S\] )?\[(\S\S ?)?\S\S \S\S\].+(?=\*\*\* (FIRST\s)?TURN \*\*\*)|.+))?"
                           r"(\*\*\* TURN \*\*\* \[\S\S \S\S \S\S] (?P<TURN>\[\S\S\].+(?=\*\*\* (FIRST\s)?RIVER \*\*\*)|.+))?"
                           r"(\*\*\* RIVER \*\*\* \[\S\S \S\S \S\S\]? \[?\S\S\] (?P<RIVER>\[\S\S\].+))?"
                           r"(\*\*\* FIRST FLOP \*\*\*(?P<FLOP1> (\[\S\S\] )?\[(\S\S ?)?\S\S \S\S\].+?(?=\*\*\* (FIRST TURN|SECOND FLOP) \*\*\*)|.+))?"
                           r"(\*\*\* FIRST TURN \*\*\* \[\S\S \S\S \S\S] (?P<TURN1>\[\S\S\].+?(?=\*\*\* (FIRST RIVER|SECOND FLOP|SECOND TURN) \*\*\*)|.+))?"
                           r"(\*\*\* FIRST RIVER \*\*\* \[\S\S \S\S \S\S \S\S] (?P<RIVER1>\[\S\S\].+?(?=\*\*\* SECOND (FLOP|TURN|RIVER) \*\*\*)|.+))?"
                           r"(\*\*\* SECOND FLOP \*\*\*(?P<FLOP2> (\[\S\S\] )?\[\S\S ?\S\S \S\S\].+(?=\*\*\* SECOND TURN \*\*\*)|.+))?"
                           r"(\*\*\* SECOND TURN \*\*\* \[\S\S \S\S \S\S] (?P<TURN2>\[\S\S\].+(?=\*\*\* SECOND RIVER \*\*\*)|.+))?"
                           r"(\*\*\* SECOND RIVER \*\*\* \[\S\S \S\S \S\S \S\S] (?P<RIVER2>\[\S\S\].+))?", hand.handText,re.DOTALL)
        elif hand.gametype['base'] in ("stud"):
            m =  re.search(r"(?P<ANTES>.+(?=\*\*\* 3rd STREET \*\*\*)|.+)"
                           r"(\*\*\* 3rd STREET \*\*\*(?P<THIRD>.+(?=\*\*\* 4th STREET \*\*\*)|.+))?"
                           r"(\*\*\* 4th STREET \*\*\*(?P<FOURTH>.+(?=\*\*\* 5th STREET \*\*\*)|.+))?"
                           r"(\*\*\* 5th STREET \*\*\*(?P<FIFTH>.+(?=\*\*\* 6th STREET \*\*\*)|.+))?"
                           r"(\*\*\* 6th STREET \*\*\*(?P<SIXTH>.+(?=\*\*\* RIVER \*\*\*)|.+))?"
                           r"(\*\*\* RIVER \*\*\*(?P<SEVENTH>.+))?", hand.handText,re.DOTALL)
        elif hand.gametype['category'] in ('drawmaha', 'dramadugi'):
            m =  re.search(r"\*\*\* HOLE CARDS \*\*\*(?P<DEAL>.+(?=\*\*\* FLOP \*\*\*)|.+)"
                       r"(\*\*\* FLOP \*\*\*(?P<DRAWONE> \[\S\S \S\S \S\S\].+(?=\*\*\* TURN \*\*\*)|.+))?"
                       r"(\*\*\* TURN \*\*\* \[\S\S \S\S \S\S] (?P<DRAWTWO>\[\S\S\].+(?=\*\*\* RIVER \*\*\*)|.+))?"
                       r"(\*\*\* RIVER \*\*\* \[\S\S \S\S \S\S \S\S] (?P<DRAWTHREE>\[\S\S\].+))?", hand.handText,re.DOTALL)
        elif hand.gametype['base'] in ("draw"):
            if hand.gametype['category'] in ('27_1draw', 'fivedraw'):
                m =  re.search(r"(?P<PREDEAL>.+(?=\*\*\* DEALING HANDS \*\*\*)|.+)"
                           r"(\*\*\* DEALING HANDS \*\*\*(?P<DEAL>.+(?=\*\*\* DRAW \*\*\*)|.+))?"
                           r"(\*\*\* DRAW \*\*\*(?P<DRAWONE>.+))?", hand.handText,re.DOTALL)
            else:
                m =  re.search(r"(?P<PREDEAL>.+(?=\*\*\* DEALING HANDS \*\*\*)|.+)"
                           r"(\*\*\* DEALING HANDS \*\*\*(?P<DEAL>.+(?=\*\*\* FIRST DRAW \*\*\*)|.+))?"
                           r"(\*\*\* FIRST DRAW \*\*\*(?P<DRAWONE>.+(?=\*\*\* SECOND DRAW \*\*\*)|.+))?"
                           r"(\*\*\* SECOND DRAW \*\*\*(?P<DRAWTWO>.+(?=\*\*\* THIRD DRAW \*\*\*)|.+))?"
                           r"(\*\*\* THIRD DRAW \*\*\*(?P<DRAWTHREE>.+))?", hand.handText,re.DOTALL)
        hand.addStreets(m)

    def readCommunityCards(self, hand, street): # street has been matched by markStreets, so exists in this hand
        if self.re_EmptyCard.search(hand.streets[street]):
            raise FpdbHandPartial(_("Blank community card"))
        if street!='FLOPET' or hand.streets.get('FLOP')==None:   # a list of streets which get dealt community cards (i.e. all but PREFLOP)
            m2 = self.re_Board2.search(hand.streets[street])
            if m2:
                hand.setCommunityCards(street, [m2.group('C1'),m2.group('C2'),m2.group('C3')])
            else:
                m = self.re_Board.search(hand.streets[street])
                hand.setCommunityCards(street, m.group('CARDS').split(' '))
        if street in ('FLOP1', 'TURN1', 'RIVER1', 'FLOP2', 'TURN2', 'RIVER2'):
            hand.runItTimes = 2

    def readSTP(self, hand):
        #log.debug(_("read Splash the Pot"))
        m = self.re_STP.search(hand.handText)
        if m:
            hand.addSTP(m.group('AMOUNT'))

    def readAntes(self, hand):
        log.debug(_("reading antes"))
        m = self.re_Antes.finditer(hand.handText)
        for player in m:
            #~ logging.debug("hand.addAnte(%s,%s)" %(player.group('PNAME'), player.group('ANTE')))
            hand.addAnte(player.group('PNAME'), self.clearMoneyString(player.group('ANTE')))

    def readBringIn(self, hand):
        m = self.re_BringIn.search(hand.handText,re.DOTALL)
        if m:
            #~ logging.debug("readBringIn: %s for %s" %(m.group('PNAME'),  m.group('BRINGIN')))
            hand.addBringIn(m.group('PNAME'),  self.clearMoneyString(m.group('BRINGIN')))

    def readBlinds(self, hand):
        liveBlind = True
        for a in self.re_PostSB.finditer(hand.handText):
            if liveBlind:
                hand.addBlind(a.group('PNAME'), 'small blind', self.clearMoneyString(a.group('SB')))
                liveBlind = False
            else:
                names = [p[1] for p in hand.players]
                if "Big Blind" in names or "Small Blind" in names or "Dealer" in names:
                    hand.addBlind(a.group('PNAME'), 'small blind', self.clearMoneyString(a.group('SB')))
                else:
                    # Post dead blinds as ante
                    hand.addBlind(a.group('PNAME'), 'secondsb', self.clearMoneyString(a.group('SB')))
        straddlers, first = [a.group('PNAME') for a in self.re_PostStraddle.finditer(hand.handText)], None
        for a in self.re_PostBB.finditer(hand.handText):
            if first is not None and a.group('PNAME') != first and a.group('PNAME') in straddlers:
                # A missed big blind beside a straddle is dead: a call is only up to the straddle
                hand.addDeadBlind(a.group('PNAME'), 'big blind', self.clearMoneyString(a.group('BB')))
            else:
                hand.addBlind(a.group('PNAME'), 'big blind', self.clearMoneyString(a.group('BB')))
            first = first or a.group('PNAME')
        for a in self.re_PostBoth.finditer(hand.handText):
            hand.addBlind(a.group('PNAME'), 'both', self.clearMoneyString(a.group('SBBB')))
        for a in self.re_PostStraddle.finditer(hand.handText):
            hand.addBlind(a.group('PNAME'), 'straddle', self.clearMoneyString(a.group('STRADDLE')))
        for a in self.re_PostBUB.finditer(hand.handText):
            hand.addBlind(a.group('PNAME'), 'button blind', self.clearMoneyString(a.group('BUB')))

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
                    if 'cards' not in found.group('NEWCARDS'):
                        newcards = re.split('[ ,]+', found.group('NEWCARDS'))
                        hand.addHoleCards(street, hand.hero, closed=newcards, shown=False, mucked=False, dealt=True)

        for street, text in hand.streets.iteritems():
            if not text or street in ('PREFLOP', 'DEAL'): continue  # already done these
            m = self.re_HeroCards.finditer(hand.streets[street])
            for found in m:
                player = found.group('PNAME')
                if found.group('NEWCARDS') is None:
                    newcards = []
                else:
                    newcards = found.group('NEWCARDS').split(' ')
                if found.group('OLDCARDS') is None:
                    oldcards = []
                else:
                    oldcards = found.group('OLDCARDS').split(' ')

                if hand.gametype['category'] == 'fusion':
                    # The third and fourth card come later, and everything reads a hand's cards from the deal
                    hand.addHoleCards('PREFLOP', player, closed=oldcards + newcards, shown=False, mucked=False, dealt=False)
                elif street == 'THIRD' and len(newcards) in (3, 5): # hero in stud game (5 before the discard in super stud)
                    hand.hero = player
                    hand.dealt.add(player) # need this for stud??
                    hand.addHoleCards(street, player, closed=newcards[0:2], open=newcards[2:], shown=False, mucked=False, dealt=False)
                else:
                    hand.addHoleCards(street, player, open=newcards, closed=oldcards, shown=False, mucked=False, dealt=False)


    def betsOnFirstBoard(self, hand, street):
        # Club apps deal the whole hand twice: '*** FIRST FLOP ***' is where the betting is
        return (not hand.streets.get(street) and not hand.gametype['split']
                and self.re_Action.search(hand.streets.get(street + '1') or u'') is not None)

    def readAction(self, hand, street):
        if hand.gametype['split'] and street in hand.communityStreets:
            s = street + '2'
        else:
            s = street
        if self.betsOnFirstBoard(hand, street):
            s = street + '1'
        if not hand.streets[s]:
            return
        m = self.re_Action.finditer(hand.streets[s])
        for action in m:
            acts = action.groupdict()
            #log.error("DEBUG: %s acts: %s" % (street, acts))
            if action.group('ATYPE') == ' folds':
                hand.addFold( street, action.group('PNAME'))
            elif action.group('ATYPE') == ' checks':
                hand.addCheck( street, action.group('PNAME'))
            elif action.group('ATYPE') == ' calls':
                hand.addCall( street, action.group('PNAME'), self.clearMoneyString(action.group('BET')) )
            elif action.group('ATYPE') == ' raises':
                if action.group('BETTO') is not None:
                    hand.addRaiseTo( street, action.group('PNAME'), self.clearMoneyString(action.group('BETTO')) )
                elif action.group('BET') is not None:
                   hand.addCallandRaise( street, action.group('PNAME'), self.clearMoneyString(action.group('BET')) )
            elif action.group('ATYPE') == ' bets':
                hand.addBet( street, action.group('PNAME'), self.clearMoneyString(action.group('BET')) )
            elif action.group('ATYPE') == ' discards':
                hand.addDiscard(street, action.group('PNAME'), action.group('BET'), action.group('CARDS'))
            elif action.group('ATYPE') == ' stands pat':
                hand.addStandsPat( street, action.group('PNAME'), action.group('CARDS'))
            else:
                log.debug(_("DEBUG:") + " " + _("Unimplemented %s: '%s' '%s'") % ("readAction", action.group('PNAME'), action.group('ATYPE')))


    def readShowdownActions(self, hand):
# TODO: pick up mucks also??
        for shows in self.re_ShowdownAction.finditer(hand.handText):
            cards = shows.group('CARDS').split(' ')
            hand.addShownCards(cards, shows.group('PNAME'))

    def readTourneyResults(self, hand):
        """Reads knockout bounties and add them to the koCounts dict"""
        if self.re_Bounty.search(hand.handText) == None:
            koAmounts = {}
            winner = None
            #%(PLYR)s wins %(CUR)s(?P<AMT>[\.0-9]+) for eliminating (?P<ELIMINATED>.+?) and their own bounty increases by %(CUR)s(?P<INCREASE>[\.0-9]+) to %(CUR)s(?P<ENDAMT>[\.0-9]+)
            #re_WinningRankOne   = re.compile(u"^%(PLYR)s wins the tournament and receives %(CUR)s(?P<AMT>[\.0-9]+) - congratulations!$" %  substitutions, re.MULTILINE)
            for a in self.re_Progressive.finditer(hand.handText):
                if a.group('PNAME') not in koAmounts:
                    koAmounts[a.group('PNAME')] = 0
                koAmounts[a.group('PNAME')] += 100*Decimal(a.group('AMT'))
                hand.endBounty[a.group('PNAME')] = 100*Decimal(a.group('ENDAMT'))
                hand.isProgressive = True

            m = self.re_WinningRankOne.search(hand.handText)
            if m: winner = m.group('PNAME')

            if hand.koBounty > 0:
                for pname, amount in koAmounts.iteritems():
                    if pname == winner:
                        end = (amount + hand.endBounty[pname])
                        hand.koCounts[pname] = (amount + hand.endBounty[pname]) / Decimal(hand.koBounty)
                    else:
                        end = 0
                        hand.koCounts[pname] = amount / Decimal(hand.koBounty)
        else:
            for a in self.re_Bounty.finditer(hand.handText):
                if a.group('SPLIT') == 'split':
                    pnames = a.group('PNAME').split(', ')
                    for pname in pnames:
                        if pname not in hand.koCounts:
                            hand.koCounts[pname] = 0
                        hand.koCounts[pname] += (1 / Decimal(len(pnames)))
                else:
                    if a.group('PNAME') not in hand.koCounts:
                        hand.koCounts[a.group('PNAME')] = 0
                    hand.koCounts[a.group('PNAME')] += 1

    def readCollectPot(self,hand):
        #Bovada walks are calculated incorrectly in converted PokerStars hands
        acts, bovadaUncalled_v1, bovadaUncalled_v2, blindsantes, adjustment = hand.actions.get('PREFLOP'), False, False, 0, 0
        names = [p[1] for p in hand.players]
        if "Big Blind" in names or "Small Blind" in names or "Dealer" in names or self.siteId == 26:
            if acts != None and len([a for a in acts if a[1] != 'folds']) == 0:
                m0 = self.re_Uncalled.search(hand.handText)
                if m0 and Decimal(m0.group('BET')) == Decimal(hand.bb):
                    bovadaUncalled_v2 = True
                elif m0 == None:
                    bovadaUncalled_v1 = True
                    has_sb = len([a[2] for a in hand.actions.get('BLINDSANTES') if a[1] == 'small blind']) > 0
                    adjustment = (Decimal(hand.bb) - Decimal(hand.sb)) if has_sb else Decimal(hand.bb)
                    blindsantes = sum([a[2] for a in hand.actions.get('BLINDSANTES')])
        def winner(m):
            # 'Seat 5: Player5  (big blind) showed': converted hands can have a space too many after the name
            name = m.group('PNAME')
            return name.rstrip() if name not in names and name.rstrip() in names else name
        i=0
        pre, post = hand.handText.split('*** SUMMARY ***')
        hand.cashedOut = self.re_CashedOut.search(pre) != None
        if hand.runItTimes==0 and hand.cashedOut == False:
            for m in self.re_CollectPot.finditer(post):
                pot = self.clearMoneyString(m.group('POT'))
                if bovadaUncalled_v1 and Decimal(pot) == (blindsantes + hand.pot.stp):
                    hand.addCollectPot(player=winner(m),pot=str(Decimal(pot) - adjustment))
                elif bovadaUncalled_v2:
                    hand.addCollectPot(player=winner(m),pot=str(Decimal(pot)*2))
                else:
                    hand.addCollectPot(player=winner(m),pot=pot)
                i+=1
        if i==0:
            for m in self.re_CollectPot2.finditer(pre):
                pot = self.clearMoneyString(m.group('POT'))
                if bovadaUncalled_v1 and Decimal(pot) == (blindsantes + hand.pot.stp):
                    hand.addCollectPot(player=winner(m),pot=str(Decimal(pot) - adjustment))
                elif bovadaUncalled_v2:
                    hand.addCollectPot(player=winner(m),pot=str(Decimal(pot)*2))
                else:
                    hand.addCollectPot(player=winner(m),pot=pot)
        if hand.cashedOut:
            m = self.re_Rake.search(post)
            if m:
                hand.rake = Decimal(m.group('RAKE'))

    def readShownCards(self,hand):
        if getattr(hand, 'noSummary', False):
            for m in self.re_ShowdownString.finditer(hand.handText.split('\n*** ')[-2]):   # after the last street: before it, not all cards are out
                hand.addShownCards(cards=m.group('CARDS').split(' '), player=m.group('PNAME'), string=m.group('STRING'))
        if self.siteId == 26:
            re_RevealedCards = re.compile(r"^Dealt to %(PLYR)s(?: \[(?P<OLDCARDS>.+?)\])?( \[(?P<NEWCARDS>.+?)\])" % self.substitutions, re.MULTILINE)
            m = re_RevealedCards.finditer(hand.handText)
            for found in m:
                cards = found.group('NEWCARDS').split(' ')
                hand.addShownCards(cards=cards, player=found.group('PNAME'), shown=True, mucked=False)

        for m in self.re_ShownCards.finditer(hand.handText):
            if m.group('CARDS') is not None:
                cards = m.group('CARDS')
                cards = cards.split(' ') # needs to be a list, not a set--stud needs the order
                string = m.group('STRING')
                if m.group('STRING2'):
                    string += '|' + m.group('STRING2')

                (shown, mucked) = (False, False)
                if m.group('SHOWED') == "showed": shown = True
                elif m.group('SHOWED') == "mucked": mucked = True

                #print "DEBUG: hand.addShownCards(%s, %s, %s, %s)" %(cards, m.group('PNAME'), shown, mucked)
                hand.addShownCards(cards=cards, player=m.group('PNAME'), shown=shown, mucked=mucked, string=string)


    def getRake(self, hand):
        if getattr(hand, 'noSummary', False):
            # Nothing was cut off when the 'collected' lines are all that was put in, and the bounty for who is out is there
            out = [p[1] for p in hand.players if hand.pot.committed.get(p[1]) == Decimal(p[2]) and p[1] not in hand.collectees]
            bounty = not hand.koBounty or ' eliminati' in hand.handText
            if hand.cashedOut or not hand.totalcollected or hand.totalpot != hand.totalcollected or (out and not bounty):
                raise FpdbHandPartial(_("Hand is not cleanly split into pre and post Summary"))
        if hand.rake is None and not hand.cashedOut and hand.gametype['buyinType'] not in ('tempest', 'showtime'):
            rake, least = hand.totalpot - hand.totalcollected, 0
            if hand.roundPenny:
                least = -1 if hand.gametype['type'] == 'tour' else Decimal('-0.01')
            if rake < least or rake > hand.totalpot / 4 and not hand.fastFold:      # it would be refused
                self.convertedWalk(hand)
        HandHistoryConverter.getRake(self, hand)

    def convertedWalk(self, hand):
        """Converted hands where everybody folds to the big blind can lack the 'Uncalled bet' line: the winner 'collected' all that
        was posted, their own blind too. The summary has the same, or only what they won, or nothing that is read. What they
        collected is then the pot without what nobody called."""
        pre, post = hand.handText.split('*** SUMMARY ***')
        acts, took = hand.actions.get('PREFLOP'), list(self.re_CollectPot2.finditer(pre))
        returned = [(k, v) for (k, v) in hand.pot.returned.items() if v > 0]
        if (not acts or [a for a in acts if a[1] != 'folds'] or '*** FLOP ***' in pre or self.re_Uncalled.search(pre)
                or len(took) != 1 or len(returned) != 1 or hand.totalpot <= 0):
            return
        (player, uncalled), folded = returned[0], [a[0] for a in acts]
        posted = hand.totalpot + uncalled
        won = posted - hand.pot.committed[player] - uncalled
        said = [(m.group('PNAME').rstrip(), Decimal(self.clearMoneyString(m.group('POT')))) for m in self.re_CollectPot.finditer(post)]
        total = self.re_Rake.search(post)
        if (took[0].group('PNAME') != player or Decimal(self.clearMoneyString(took[0].group('POT'))) != posted or player in folded
                or [k for (k, v) in hand.pot.committed.items() if v > 0 and k != player and k not in folded]
                or said not in ([], [(player, posted)], [(player, won)])
                or total and (Decimal(self.clearMoneyString(total.group('POT'))) not in (posted, hand.totalpot)
                              or Decimal(self.clearMoneyString(total.group('RAKE'))) != 0)):
            return
        hand.collected, hand.collectees, hand.totalcollected = [[player, hand.totalpot]], {player: hand.totalpot}, hand.totalpot

    @staticmethod
    def getTableTitleRe(type, table_name=None, tournament = None, table_number=None):
        "Returns string to search in windows titles"
        regex = re.escape(str(table_name))
        if type=="tour":
            regex = re.escape(str(tournament)) + ".* (Table|Tisch) " + re.escape(str(table_number))
        log.info("Stars.getTableTitleRe: table_name='%s' tournament='%s' table_number='%s'" % (table_name, tournament, table_number))
        log.info("Stars.getTableTitleRe: returns: '%s'" % (regex))
        return regex

