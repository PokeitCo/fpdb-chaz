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
import Card

# KingsClub HH Format

class KingsClub(HandHistoryConverter):

    # Class Variables

    sitename = "KingsClub"
    filetype = "text"
    codepage = ("utf8", "cp1252", "ISO-8859-1")
    siteId   = 28 # Needs to match id entry in Sites database
    sym = {'USD': "\$", 'CAD': "\$", 'T$': "", "EUR": "\xe2\x82\xac", "GBP": "\£", "play": "", "INR": "\₹", "CNY": "\¥"}         # ADD Euro, Sterling, etc HERE
    substitutions = {
                     'LEGAL_ISO' : "USD|EUR|GBP|CAD|FPP|SC|INR|CNY",      # legal ISO currency codes
                            'LS' : u"\$|\xe2\x82\xac|\u20ac|\£|\u20b9|\¥|", # legal currency symbols - Euro(cp1252, utf-8)
                           'PLYR': r'\s?(?P<PNAME>.+?)',
                            'CUR': u"(\$|\xe2\x82\xac|\u20ac||\£|\u20b9|\¥|)",
                          'BRKTS': r'(\(button\) |\(small blind\) |\(big blind\) |\(button blind\) |\(button\) \(small blind\) |\(small blind/button\) |\(button\) \(big blind\) )?',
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
              'Pot Limit':'pl', 
              'Limit':'fl'
              }
    games = {                          # base, category
                               'Holdem' : ('hold','holdem'),
                                'Omaha' : ('hold','omahahi'),
                          'Omaha Hi-Lo' : ('hold','omahahilo'),
                                'Big O' : ('hold', '5_omaha8'),
                         'Omaha 5 Card' : ('hold', '5_omahahi'),
                         'Omaha 6 Card' : ('hold', '6_omahahi'),
                   'Omaha Hi-Lo 6 Card' : ('hold', '6_omaha8'),
                    'Short Deck Holdem' : ('hold', '6_holdem'),
                                 'Razz' : ('stud','razz'), 
                      'Seven Card Stud' : ('stud','studhi'),
                'Seven Card Stud Hi-Lo' : ('stud','studhilo'),
                               'Badugi' : ('draw','badugi'),
                      '2-7 Triple Draw' : ('draw','27_3draw'),
                      '2-7 Single Draw' : ('draw','27_1draw'),
                          '5 Card Draw' : ('draw','fivedraw'),
                      'A-5 Triple Draw' : ('draw','a5_3draw'),
                      'A-5 Single Draw' : ('draw','a5_1draw'),
                             '2-7 Razz' : ('stud','27_razz'), 
                              'Badacey' : ('draw','badacey'),
                             'Badeucey' : ('draw','badeucey'),
                         '2-7 Drawmaha' : ('draw','drawmaha'),
                             'Drawmaha' : ('draw','drawmaha'),
                              'Captain' : ('draw','drawmaha'),
                            'Dramadugi' : ('draw','dramadugi'),
                                  'Ari' : ('draw','ari'),
                               'Archie' : ('draw','archie'),
                     'Super Stud Hi-Lo' : ('stud','sstudhilo'),
                            'Taiwanese' : ('hold','taiwanese'),
                'Progressive Open Face' : ('hold','ofc_prog'),
            'Progressive Open Face 2-7' : ('hold','ofc_pr27'),
                  'Pineapple Open Face' : ('hold','ofc_pine'),
              'Pineapple Open Face 2-7' : ('hold','ofc_p27')
               }
    # Scored in points with no betting: each player's result is read from the summary
    points_games = ('taiwanese', 'ofc_prog', 'ofc_pr27', 'ofc_pine', 'ofc_p27')
    ofc_games = ('ofc_prog', 'ofc_pr27', 'ofc_pine', 'ofc_p27')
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
    currencies = { u'€':'EUR', '$':'USD', '':'T$', u'£':'GBP', u'¥':'CNY', u'₹':'INR'}

    # Static regexes
    re_GameInfo     = re.compile(u"""
          \#(?P<HID>[0-9]+):\s+
          ((?P<LIMIT>No\sLimit|Limit|Pot\sLimit)\s)?
          (?P<GAME>Holdem|Short\sDeck\sHoldem|Razz|Seven\sCard\sStud|Seven\sCard\sStud\sHi\-Lo|Omaha|Omaha\s(5|6)\sCard|Omaha\sHi\-Lo|Omaha\sHi\-Lo\s6\sCard|Badugi|2\-7\sTriple\sDraw|2\-7\sSingle\sDraw|5\sCard\sDraw|Big\sO|2\-7\sRazz|Badacey|Badeucey|A\-5\sTriple\sDraw|A\-5\sSingle\sDraw|2\-7\sDrawmaha|Drawmaha|Captain|Dramadugi|Ari|Archie|Super\sStud\sHi\-Lo|Taiwanese|(Progressive|Pineapple)\sOpen\sFace(\s2\-7)?)\s
          \-\s(?P<SB>[,.0-9]+)/(?P<BB>[,.0-9]+|pt)
        """ % substitutions, re.MULTILINE|re.VERBOSE)


    re_PlayerInfo   = re.compile(u"""
          ^\s?Seat\s(?P<SEAT>[0-9]+):\s
          (?P<PNAME>.*)\s
          \((%(LS)s)?(?P<CASH>[,.0-9]+)
          \)""" % substitutions, 
          re.MULTILINE|re.VERBOSE)

    re_HandInfo     = re.compile("""
          ^\s?Table\s(ID\s)?\'(?P<TABLE>.+?)\'\s
          ((?P<MAX>\d+)-max\s)?
          (?P<PLAY>\(Play\sMoney\)\s)?
          (Seat\s\#(?P<BUTTON>\d+)\sis\sthe\sbutton)?""", 
          re.MULTILINE|re.VERBOSE)
    
    re_TourNo = re.compile(u"Table\s\'T(?P<TOURNO>\d+)\s\[(?P<TABLENO>\d+)\]\'")

    re_Identify     = re.compile(u'^\#\d+:')
    re_SplitHands   = re.compile('(?:\s?\n){2,}')
    re_TailSplitHands   = re.compile('(\n\n\n+)')
    re_Button       = re.compile('Seat #(?P<BUTTON>\d+) is the button', re.MULTILINE)
    re_Board        = re.compile(r"\[(?P<CARDS>.+)\]")
    re_Board2       = re.compile(r"\[(?P<C1>\S\S)\] \[(\S\S)?(?P<C2>\S\S) (?P<C3>\S\S)\]")
    re_DateTime     = re.compile("""(?P<Y>[0-9]{4})\-(?P<M>[0-9]{2})\-(?P<D>[0-9]{2})[ ]+(?P<H>[0-9]+):(?P<MIN>[0-9]+):(?P<S>[0-9]+)""", re.MULTILINE)
    # revised re including timezone (not currently used):
    #re_DateTime     = re.compile("""(?P<Y>[0-9]{4})\/(?P<M>[0-9]{2})\/(?P<D>[0-9]{2})[\- ]+(?P<H>[0-9]+):(?P<MIN>[0-9]+):(?P<S>[0-9]+) \(?(?P<TZ>[A-Z0-9]+)""", re.MULTILINE)

    # These used to be compiled per player, but regression tests say
    # we don't have to, and it makes life faster.
    re_PostSB           = re.compile(r"^%(PLYR)s: posts the small blind %(CUR)s(?P<SB>[,.0-9]+)" %  substitutions, re.MULTILINE)
    re_PostBB           = re.compile(r"^%(PLYR)s: posts the big blind %(CUR)s(?P<BB>[,.0-9]+)" %  substitutions, re.MULTILINE)
    re_Antes            = re.compile(r"^%(PLYR)s: posts ante %(CUR)s(?P<ANTE>[,.0-9]+)" % substitutions, re.MULTILINE)
    re_BringIn          = re.compile(r"^%(PLYR)s brings[- ]in( low|) for %(CUR)s(?P<BRINGIN>[,.0-9]+)" % substitutions, re.MULTILINE)
    re_PostDeadSB       = re.compile(r"^%(PLYR)s: posts dead small blind %(CUR)s(?P<SB>[,.0-9]+)" %  substitutions, re.MULTILINE)
    re_PostBoth         = re.compile(r"^%(PLYR)s: posts blind %(CUR)s(?P<SBBB>[,.0-9]+)" %  substitutions, re.MULTILINE)
    re_PostStraddle     = re.compile(r"^%(PLYR)s: (posts )?straddles? %(CUR)s(?P<STRADDLE>[,.0-9]+)" %  substitutions, re.MULTILINE)
    re_Action           = re.compile(r"""
                        ^%(PLYR)s(?P<ATYPE>\sbets|\schecks|\sraises|\scalls|\sfolds|\sdiscards|\sstands\spat|\sdraws)
                        (\s%(CUR)s(?P<BET>[,.\d]+))?(\sto\s%(CUR)s(?P<BETTO>[,.\d]+))?  # the number discarded goes in <BET>
                        \s*(,\sand\sis\sall.in)?
                        (and\shas\sreached\sthe\s[%(CUR)s\d\.,]+\scap)?
                        (\son|\scards?)?
                        (\s\(disconnect\))?
                        (\s\[(?P<CARDS>.+?)\]\sdraws\s\[(?P<DRAWS1>.+?)\](\s\[(?P<DRAWS2>.+?)\])?)?\s*$"""
                         %  substitutions, re.MULTILINE|re.VERBOSE)
    re_ShowdownAction   = re.compile(r"^%s shows \[(?P<CARDS>.*)\]" % substitutions['PLYR'], re.MULTILINE)
    # Points games (Taiwanese, Open Face)
    re_Places           = re.compile(r"^%(PLYR)s places \[(?P<TOP>[^\]]+)\] \[(?P<MIDDLE>[^\]]+)\] \[(?P<BOTTOM>[^\]]+)\]\s*$" % substitutions, re.MULTILINE)
    re_OFCShows         = re.compile(r"^%(PLYR)s shows \[(?P<BOTTOM>[^\]]+)\] \[(?P<MIDDLE>[^\]]+)\] \[(?P<TOP>[^\]]+)\]( \(J\d\->\S\S\))*( \((?P<STRING>.+)\))?\s*$" % substitutions, re.MULTILINE)
    re_PointsResult     = re.compile(r"^Seat\s(?P<SEAT>[0-9]+):\s.+\s\([,.0-9]+\)(\s(?P<NET>[-+]?[,.0-9]+))?\s*$", re.MULTILINE)
    # Super Stud Hi-Lo: each player keeps three of the five cards dealt on third street
    re_UpdatedHand      = re.compile(r"^%(PLYR)s discards cards\. Updated hand \[(?P<CARDS>.+?)\]\s*$" % substitutions, re.MULTILINE)
    re_SingleCard       = re.compile(r"^Dealt to (?P<PNAME>.+?): \[\S+\]\s*$")
    # Ari: draw rounds have no street markers
    re_DrawLine         = re.compile(r"^.+ (draws [0-9]|stands pat|discards )")
    # Archie: the same, with the player's name, so that two draws with no betting in between are told apart
    re_PlayerDraw       = re.compile(r"^(?P<PNAME>.+?) (discards \[|discards [0-9]|draws [0-9]|stands pat)")
    re_FlopCard         = re.compile(r"^\*\*\* 1ST FLOP CARD \*\*\* \[(?P<CARD>\S\S)\]", re.MULTILINE)
    re_sitsOut          = re.compile("^%s sits out" %  substitutions['PLYR'], re.MULTILINE)
    #re_ShownCards       = re.compile("^Seat (?P<SEAT>[0-9]+): %(PLYR)s %(BRKTS)s(?P<SHOWED>showed|mucked) \[(?P<CARDS>.*)\]( and (lost|(won|collected) \(%(CUR)s(?P<POT>[.\d]+)\)) with (?P<STRING>.+?)(,\sand\s(won\s\(%(CUR)s[.\d]+\)|lost)\swith\s(?P<STRING2>.*))?)?$" % substitutions, re.MULTILINE)
    #bd43 wins (279.50) from pot
    re_CollectPot       = re.compile(r"^%(PLYR)s wins (pot )?(side pot \d )?\((?P<POT>[,.\d]+)\)( from pot)?" %  substitutions, re.MULTILINE)
    re_CashedOut        = re.compile(r"cashed\sout\sthe\shand")
    re_WinningRankOne   = re.compile(u"^%(PLYR)s wins the tournament and receives %(CUR)s(?P<AMT>[,\.0-9]+) - congratulations!$" %  substitutions, re.MULTILINE)
    re_WinningRankOther = re.compile(u"^%(PLYR)s finished the tournament in (?P<RANK>[0-9]+)(st|nd|rd|th) place and received %(CUR)s(?P<AMT>[,.0-9]+)\.$" %  substitutions, re.MULTILINE)
    re_RankOther        = re.compile(u"^%(PLYR)s finished the tournament in (?P<RANK>[0-9]+)(st|nd|rd|th) place$" %  substitutions, re.MULTILINE)
    re_Cancelled        = re.compile('Hand\scancelled', re.MULTILINE)
    re_Uncalled         = re.compile('Uncalled bet \(%(CUR)s(?P<BET>[,.\d]+)\) returned to' %  substitutions, re.MULTILINE)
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
    
    re_STP             = re.compile(u"""
                        STP\sadded:\s%(CUR)s(?P<AMOUNT>[,\.0-9]+)"""
                         %  substitutions, re.MULTILINE|re.VERBOSE)
    
    re_Rake = re.compile(r"^Rake\s(?P<RAKE>[,.0-9]+)$", re.MULTILINE)
    re_Split = re.compile(r"\*\*\* BOARD 1 - FLOP \*\*\*")
    re_Table = re.compile(r"^\s?Table\s(ID\s)?\'(?P<TABLE>.+?)\'\s", re.MULTILINE|re.VERBOSE)

    def compilePlayerRegexs(self,  hand):
        players = set([player[1] for player in hand.players])
        if not players <= self.compiledPlayers: # x <= y means 'x is subset of y'
            self.compiledPlayers = players
            player_re = "(?P<PNAME>" + "|".join(map(re.escape, players)) + ")"
            subst = {
                'PLYR': player_re,
                'BRKTS': r'(\(button\) |\(small blind\) |\(big blind\) |\(button\) \(small blind\) |\(button\) \(big blind\) )?',
                'CUR': u"(\$|\xe2\x82\xac|\u20ac||\£|)"
            } 
            self.re_HeroCards = re.compile(r"^Dealt to %(PLYR)s:(?: \[(?P<OLDCARDS>.+?)\])?( \[(?P<NEWCARDS>.+?)\])" % subst, re.MULTILINE) 

    def readSupportedGames(self):
        return [["ring", "hold", "nl"],
                ["ring", "hold", "pl"],
                ["ring", "hold", "fl"],
                ["ring", "hold", "pn"],

                ["ring", "stud", "fl"],
                ["ring", "stud", "pl"],

                ["ring", "draw", "fl"],
                ["ring", "draw", "pl"],
                ["ring", "draw", "nl"],

                ["tour", "hold", "nl"],
                ["tour", "hold", "pl"],
                ["tour", "hold", "fl"],
                ["tour", "hold", "pn"],

                ["tour", "stud", "fl"],
                ["tour", "stud", "pl"],
                
                ["tour", "draw", "fl"],
                ["tour", "draw", "pl"],
                ["tour", "draw", "nl"],
                ]

    def determineGameType(self, handText):
        info = {}
        m = self.re_GameInfo.search(handText)
        if not m:
            tmp = handText[0:200]
            log.error(_("KingsClubToFpdb.determineGameType: '%s'") % tmp)
            raise FpdbParseError

        mg = m.groupdict()
        # Points games have no limit in the header ("Taiwanese - 40/pt"); they are stored as fixed limit
        info['limitType'] = self.limits[mg['LIMIT']] if mg.get('LIMIT') else 'fl'
        if 'GAME' in mg:
            (info['base'], info['category']) = self.games[mg['GAME']]
        if 'SB' in mg and mg['SB'] is not None:
            info['sb'] = self.clearMoneyString(mg['SB'])
        if 'BB' in mg and mg['BB'] is not None:
            info['bb'] = self.clearMoneyString(mg['BB'])
        if info['category'] in self.points_games:
            # The header gives the value of one point; there are no blinds
            info['sb'] = info['bb'] = self.clearMoneyString(mg['SB'])
        
        m1 = self.re_TourNo.search(handText)      
        if m1:
            info['type'] = 'tour'
            info['currency'] = 'T$'
        else:
            info['type'] = 'ring'
            info['currency'] = 'USD'
        
        m2 = self.re_Split.search(handText)
        if m2:
            info['split'] = True 
        else:
            info['split'] = False
            
        m3 = self.re_Table.search(handText)
        # All-in-or-fold Omaha deals the flop before the action; AOF Holdem tables play normally
        if m3 and 'AOF' in m3.group('TABLE') and info['category'] == 'omahahi':
            info['category'] = 'aof_omaha'

        if info['limitType'] == 'fl' and info['bb'] is not None and info['category'] not in self.points_games:
            if info['type'] == 'ring':
                try:
                    info['sb'] = self.Lim_Blinds[self.clearMoneyString(mg['BB'])][0]
                    info['bb'] = self.Lim_Blinds[self.clearMoneyString(mg['BB'])][1]
                except KeyError:
                    info['sb'] = str((Decimal(self.clearMoneyString(mg['SB']))/2).quantize(Decimal("0.01")))
                    info['bb'] = str(Decimal(self.clearMoneyString(mg['SB'])).quantize(Decimal("0.01"))) 
                    #tmp = handText[0:200]
                    #log.error(_("KingsClubToFpdb.determineGameType: Lim_Blinds has no lookup for '%s' - '%s'") % (mg['BB'], tmp))
                    #raise FpdbParseError
            else:
                info['sb'] = str((Decimal(self.clearMoneyString(mg['SB']))/2).quantize(Decimal("0.01")))
                info['bb'] = str(Decimal(self.clearMoneyString(mg['SB'])).quantize(Decimal("0.01")))   

        return info

    def readHandInfo(self, hand):
        #First check if partial
        if hand.handText.count('*** SUMMARY *')!=1:
            raise FpdbHandPartial(_("Hand is not cleanly split into pre and post Summary"))
        
        hand.pointsGame = hand.gametype['category'] in self.points_games
        info = {}
        m  = self.re_HandInfo.search(hand.handText,re.DOTALL)
        m1  = self.re_DateTime.finditer(hand.handText,re.DOTALL)
        m2 = self.re_GameInfo.search(hand.handText)
        m3 = self.re_TourNo.search(hand.handText)
        if m is None or m1 is None or m2 is None:
            tmp = hand.handText[0:200]
            log.error(_("KingsClubToFpdb.readHandInfo: '%s'") % tmp)
            raise FpdbParseError

        info.update(m.groupdict())
        info.update(m2.groupdict())
        if m3 is not None:
            info.update(m3.groupdict())
        #2008/11/12 10:00:48 CET [2008/11/12 4:00:48 ET] # (both dates are parsed so ET date overrides the other)
        #2008/08/17 - 01:14:43 (ET)
        #2008/09/07 06:23:14 ET     
        #2021-01-02 15:39:12           
        datetimestr = "2000/01/01 00:00:00"  # default used if time not found
        for a in m1:
            datetimestr = "%s/%s/%s %s:%s:%s" % (a.group('Y'), a.group('M'),a.group('D'),a.group('H'),a.group('MIN'),a.group('S'))
            #tz = a.group('TZ')  # just assume ET??
            #print "   tz = ", tz, " datetime =", datetimestr
        hand.startTime = datetime.datetime.strptime(datetimestr, "%Y/%m/%d %H:%M:%S") # also timezone at end, e.g. " ET"
        hand.startTime = HandHistoryConverter.changeTimezone(hand.startTime, "ET", "UTC")

        #log.debug("readHandInfo: %s" % info)
        for key in info:
            if key == 'HID':
                hand.handid = info[key]
            if key == 'TOURNO':
                hand.tourNo = info[key]
            if key == 'TABLE':
                if 'TABLENO' in info:
                    hand.tablename = info['TABLENO']
                else:
                    hand.tablename = info[key]
            if key == 'BUTTON':
                hand.buttonpos = info[key]
        if self.re_Cancelled.search(hand.handText):
            raise FpdbHandPartial(_("Hand '%s' was cancelled.") % hand.handid)
    
    def readButton(self, hand):
        m = self.re_Button.search(hand.handText)
        if m:
            hand.buttonpos = int(m.group('BUTTON'))
        else:
            log.info('readButton: ' + _('not found'))

    def readPlayerStacks(self, hand):
        pre, post = hand.handText.split('*** SUMMARY *')
        m = self.re_PlayerInfo.finditer(pre)
        for a in m:
            hand.addPlayer(
                int(a.group('SEAT')), 
                a.group('PNAME'), 
                str(Decimal(self.clearMoneyString(a.group('CASH')))*100) if hand.tourNo is not None else self.clearMoneyString(a.group('CASH'))
            )

    def markStreets(self, hand):

        # There is no marker between deal and draw in KingsClubPkr A5 single draw
        #  this upsets the accounting, incorrectly sets handsPlayers.cardxx and 
        #  in consequence the mucked-display is incorrect.
        # Attempt to fix by inserting a DRAW marker into the hand text attribute

        if hand.gametype['category'] == 'a5_1draw':
            # isolate the first discard/stand pat line (thanks Carl for the regex)
            discard_split = re.split(r"(?:(.+(?: stands pat| discards| draws).+))", hand.handText,re.DOTALL)
            if len(hand.handText) == len(discard_split[0]):
                # handText was not split, no DRAW street occurred
                pass
            else:
                # DRAW street found, reassemble, with DRAW marker added
                discard_split[0] += "*** 1ST DRAW ***\r\n"
                hand.handText = ""
                for i in discard_split:
                    hand.handText += i

        if hand.gametype['category'] == 'ari':
            # Up to three draws, each a block of draws / stands pat lines: mark where each one starts
            hand.handText = self.insertMarkers(hand.handText, self.re_DrawLine, ('1ST DRAW', '2ND DRAW', '3RD DRAW'))
        elif hand.gametype['category'] == 'archie':
            hand.handText = self.insertMarkers(hand.handText, self.re_PlayerDraw, ('1ST DRAW', '2ND DRAW', '3RD DRAW'), byPlayer=True)
        elif hand.gametype['category'] == 'sstudhilo':
            # Fourth to seventh street are blocks of one-card "Dealt to" lines
            hand.handText = self.insertMarkers(hand.handText, self.re_SingleCard, ('4TH STREET', '5TH STREET', '6TH STREET', '7TH STREET'), byPlayer=True)

        # PREFLOP = ** Dealing down cards **
        # This re fails if,  say, river is missing; then we don't get the ** that starts the river.
        if hand.gametype['category'] in self.ofc_games:
            m = re.search(r"(?P<PREFLOP>.+)", hand.handText, re.DOTALL)
        elif hand.gametype['split']:
            # Two boards (split pot games, run it twice, Taiwanese). Some hands (Big O, Taiwanese) have
            # no HOLE CARDS line: PREFLOP then starts at the top of the hand
            m =  re.search(r"(?:.*?\*\*\* HOLE CARDS \*\*\*)?(?P<PREFLOP>.+(?=\*\*\* BOARD 1 - FLOP \*\*\*)|.+)"
                       r"(\*\*\* BOARD 1 - FLOP \*\*\* (?P<FLOP1>\[(\S\S ?)?\S\S \S\S\].+(?=\*\*\* BOARD 2 - FLOP \*\*\*)|.+))?"
                       r"(\*\*\* BOARD 2 - FLOP \*\*\* (?P<FLOP2>\[(\S\S ?)?\S\S \S\S\].+(?=\*\*\* BOARD 1 - TURN \*\*\*)|.+))?"
                       r"(\*\*\* BOARD 1 - TURN \*\*\* \[\S\S \S\S \S\S] (?P<TURN1>\[\S\S\].+(?=\*\*\* BOARD 2 - TURN \*\*\*)|.+))?"
                       r"(\*\*\* BOARD 2 - TURN \*\*\* \[\S\S \S\S \S\S] (?P<TURN2>\[\S\S\].+(?=\*\*\* BOARD 1 - RIVER \*\*\*)|.+))?" 
                       r"(\*\*\* BOARD 1 - RIVER \*\*\* \[\S\S \S\S \S\S \S\S] (?P<RIVER1>\[\S\S\].+?(?=\*\*\* BOARD 2 - RIVER \*\*\*)|.+))?"
                       r"(\*\*\* BOARD 2 - RIVER \*\*\* \[\S\S \S\S \S\S \S\S] (?P<RIVER2>\[\S\S\].+))?", hand.handText,re.DOTALL)
        elif hand.gametype['category'] in ('drawmaha', 'dramadugi'):
            m =  re.search(r"(?P<DEAL>.+(?=\*\*\* FLOP \*\*\*)|.+)"
                       r"(\*\*\* FLOP \*\*\*(?P<DRAWONE> (\[\S\S\] )?\[(\S\S ?)?\S\S \S\S\].+(?=\*\*\* TURN \*\*\*)|.+))?"
                       r"(\*\*\* TURN \*\*\* \[\S\S \S\S \S\S] (?P<DRAWTWO>\[\S\S\].+(?=\*\*\* RIVER \*\*\*)|.+))?"
                       r"(\*\*\* RIVER \*\*\* \[\S\S \S\S \S\S \S\S] (?P<DRAWTHREE>\[\S\S\].+))?", hand.handText,re.DOTALL)
        elif hand.gametype['base'] in ("hold"):
            arr = hand.handText.split('*** HOLE CARDS ***')
            if len(arr) > 1:
                pre, post = arr
            else:
                post = arr[0]
            m =  re.search(r"(?P<PREFLOP>(.+(?P<FLOPET>\[\S\S\]))?.+(?=\*\*\* FLOP \*\*\*)|.+)"
                       r"(\*\*\* FLOP \*\*\*(?P<FLOP> (\[\S\S\] )?\[(\S\S ?)?\S\S \S\S\].+(?=\*\*\* TURN \*\*\*)|.+))?"
                       r"(\*\*\* TURN \*\*\* \[\S\S \S\S \S\S] (?P<TURN>\[\S\S\].+(?=\*\*\* RIVER \*\*\*)|.+))?"
                       r"(\*\*\* RIVER \*\*\* \[\S\S \S\S \S\S \S\S] (?P<RIVER>\[\S\S\].+))?", post,re.DOTALL)
            
        elif hand.gametype['category'] == 'sstudhilo':
            m =  re.search(r"(?P<THIRD>.+(?=\*\*\* 4TH STREET \*\*\*)|.+)"
                           r"(\*\*\* 4TH STREET \*\*\*(?P<FOURTH>.+(?=\*\*\* 5TH STREET \*\*\*)|.+))?"
                           r"(\*\*\* 5TH STREET \*\*\*(?P<FIFTH>.+(?=\*\*\* 6TH STREET \*\*\*)|.+))?"
                           r"(\*\*\* 6TH STREET \*\*\*(?P<SIXTH>.+(?=\*\*\* 7TH STREET \*\*\*)|.+))?"
                           r"(\*\*\* 7TH STREET \*\*\*(?P<SEVENTH>.+))?", hand.handText,re.DOTALL)
        elif hand.gametype['base'] in ("stud"):
            arr = hand.handText.split('*** 3RD STREET ***')
            # The markers are one street behind when the cards are dealt before the first of them.
            # The low card may complete at once, so there isn't always a bring-in
            if self.re_BringIn.search(arr[0]) or self.re_HeroCards.search(arr[0]):
                m =  re.search(r"(?P<THIRD>.+(?=\*\*\* 3RD STREET \*\*\*)|.+)"
                               r"(\*\*\* 3RD STREET \*\*\*(?P<FOURTH>.+(?=\*\*\* 4TH STREET \*\*\*)|.+))?"
                               r"(\*\*\* 4TH STREET \*\*\*(?P<FIFTH>.+(?=\*\*\* 5TH STREET \*\*\*)|.+))?"
                               r"(\*\*\* 5TH STREET \*\*\*(?P<SIXTH>.+(?=\*\*\* 6TH STREET \*\*\*)|.+))?"
                               r"(\*\*\* 6TH STREET \*\*\*(?P<SEVENTH>.+))?", hand.handText,re.DOTALL)
            else:
                m =  re.search(r"(?P<ANTES>.+(?=\*\*\* 3RD STREET \*\*\*)|.+)"
                               r"(\*\*\* 3RD STREET \*\*\*(?P<THIRD>.+(?=\*\*\* 4TH STREET \*\*\*)|.+))?"
                               r"(\*\*\* 4TH STREET \*\*\*(?P<FOURTH>.+(?=\*\*\* 5TH STREET \*\*\*)|.+))?"
                               r"(\*\*\* 5TH STREET \*\*\*(?P<FIFTH>.+(?=\*\*\* 6TH STREET \*\*\*)|.+))?"
                               r"(\*\*\* 6TH STREET \*\*\*(?P<SIXTH>.+(?=\*\*\* 7TH STREET \*\*\*)|.+))?"
                               r"(\*\*\* 7TH STREET \*\*\*(?P<SEVENTH>.+))?", hand.handText,re.DOTALL)
        elif hand.gametype['base'] in ("draw"):
            if hand.gametype['category'] in ('27_1draw', 'fivedraw'):
                m =  re.search(r"(?P<PREDEAL>.+(?=\*\*\* 1ST BETTING ROUND \*\*\*)|.+)"
                           r"(\*\*\* 1ST BETTING ROUND \*\*\*(?P<DEAL>.+(?=\*\*\* 1ST DRAW \*\*\*)|.+))?"
                           r"(\*\*\* 1ST DRAW \*\*\*(?P<DRAWONE>.+))?", hand.handText,re.DOTALL)
            elif hand.gametype['category'] == 'a5_1draw':
                m =  re.search(r"(?P<DEAL>.+(?=\*\*\* 1ST DRAW \*\*\*)|.+)"
                           r"(\*\*\* 1ST DRAW \*\*\*(?P<DRAWONE>.+))?", hand.handText,re.DOTALL)
            elif hand.gametype['category'] in ('ari', 'archie'):
                m =  re.search(r"(?P<DEAL>.+(?=\*\*\* 1ST DRAW \*\*\*)|.+)"
                           r"(\*\*\* 1ST DRAW \*\*\*(?P<DRAWONE>.+(?=\*\*\* 2ND DRAW \*\*\*)|.+))?"
                           r"(\*\*\* 2ND DRAW \*\*\*(?P<DRAWTWO>.+(?=\*\*\* 3RD DRAW \*\*\*)|.+))?"
                           r"(\*\*\* 3RD DRAW \*\*\*(?P<DRAWTHREE>.+))?", hand.handText,re.DOTALL)
            else:
                m =  re.search(r"(?P<PREDEAL>.+(?=\*\*\* 1ST BETTING ROUND \*\*\*)|.+)"
                           r"(\*\*\* 1ST BETTING ROUND \*\*\*(?P<DEAL>.+(?=\*\*\* 1ST DRAW \*\*\*)|.+))?"
                           r"(\*\*\* 1ST DRAW \*\*\*(?P<DRAWONE>.+(?=\*\*\* 2ND DRAW \*\*\*)|.+))?"
                           r"(\*\*\* 2ND DRAW \*\*\*(?P<DRAWTWO>.+(?=\*\*\* 3RD DRAW \*\*\*)|.+))?"
                           r"(\*\*\* 3RD DRAW \*\*\*(?P<DRAWTHREE>.+))?", hand.handText,re.DOTALL)
        hand.addStreets(m)
        if hand.gametype['category'] == 'ari':
            # Ari's one community card, shown before the first betting round
            m1 = self.re_FlopCard.search(hand.handText)
            if m1:
                hand.setCommunityCards('FLOPET', [m1.group('CARD')])
        if hand.gametype['base'] in ("hold") and not hand.gametype['split'] and not hand.pointsGame:
            m1 =  re.search(
                r"(\*\*\* BOARD 1 - RIVER \*\*\* \[(?P<FLOP1>\S\S \S\S \S\S) (?P<TURN1>\S\S)] (?P<RIVER1>\[\S\S\].+(?=\*\*\* BOARD 2 - RIVER \*\*\*)|.+))"
                r"(\*\*\* BOARD 2 - RIVER \*\*\* \[(?P<FLOP2>(\S\S|\-) (\S\S|\-) (\S\S|\-)) (?P<TURN2>(\S\S|\-))] (?P<RIVER2>\[\S\S\].+))", post,re.DOTALL)
            if m1:
                if hand.streets.get('FLOP') is None or re.search(r"\*\*\* BOARD 1 - FLOP \*\*\*", post,re.DOTALL):
                    hand.streets.update({'FLOP1': m1.group('FLOP1'),'FLOP2': m1.group('FLOP2')})
                    hand.streets['FLOP'] = []
                if hand.streets.get('TURN') is None or re.search(r"\*\*\* BOARD 1 - TURN \*\*\*", post,re.DOTALL):
                    hand.streets.update({'TURN1': m1.group('TURN1'),'TURN2': m1.group('TURN2')})
                    hand.streets['TURN'] = []
                hand.streets.update({'RIVER1': m1.group('RIVER1'),'RIVER2': m1.group('RIVER2')})
                hand.streets['RIVER'] = []
            else:
                m2 =  re.search(
                    r"(\*\*\* RIVER \*\*\* \[(?P<FLOP>\S\S \S\S \S\S) (?P<TURN>\S\S)] (?P<RIVER>\[\S\S\].+(?=\*\*\* SUMMARY \*\s?\*\*)|.+))", post,re.DOTALL)
                if m2:
                    if hand.streets.get('FLOP') is None:
                        hand.streets.update({'FLOP': m2.group('FLOP')})
                    if hand.streets.get('TURN') is None:
                        hand.streets.update({'TURN': m2.group('TURN')})
                    hand.streets.update({'RIVER': m2.group('RIVER')})
            

    def insertMarkers(self, text, regex, markers, byPlayer=False):
        """Insert '*** MARKER ***' lines before each block of lines matching regex, up to len(markers) blocks.
           With byPlayer, a block also ends when a player already in it appears again."""
        pre, sep, post = text.partition('*** SUMMARY *')
        out, n, inblock, players = [], 0, False, set()
        for line in pre.splitlines(True):
            found = regex.match(line)
            if found:
                name = found.group('PNAME') if byPlayer else None
                if (not inblock or (byPlayer and name in players)) and n < len(markers):
                    out.append("*** %s ***\n" % markers[n])
                    n += 1
                    players = set()
                players.add(name)
            inblock = bool(found)
            out.append(line)
        return "".join(out) + sep + post

    def readCommunityCards(self, hand, street): # street has been matched by markStreets, so exists in this hand
        if street!='FLOPET' or hand.streets.get('FLOP')==None:   # a list of streets which get dealt community cards (i.e. all but PREFLOP)
            if street in ('FLOP1', 'TURN1', 'FLOP2', 'TURN2') and not hand.gametype['split']:
                hand.setCommunityCards(street, hand.streets[street].split(' '))
            else:
                m = self.re_Board.search(hand.streets[street])
                if m:
                    hand.setCommunityCards(street, m.group('CARDS').split(' '))
                elif street in ('FLOP', 'TURN'):
                    hand.setCommunityCards(street, hand.streets[street].split(' '))
        if street in ('FLOP1', 'TURN1', 'RIVER1', 'FLOP2', 'TURN2', 'RIVER2'):
            hand.runItTimes = 2
            
    def readSTP(self, hand):
        log.debug(_("read Splash the Pot"))
        m = self.re_STP.search(hand.handText)
        if m:
            hand.addSTP(m.group('AMOUNT'))

    def readAntes(self, hand):
        log.debug(_("reading antes"))
        m = self.re_Antes.finditer(hand.handText)
        pnames = set([])
        for player in m:
            #~ logging.debug("hand.addAnte(%s,%s)" %(player.group('PNAME'), player.group('ANTE')))
            if player.group('PNAME') in pnames and hand.gametype['category'] == '6_holdem':
                hand.addBlind(
                    player.group('PNAME'), 
                    'button blind', 
                    str(Decimal(self.clearMoneyString(player.group('ANTE')))*100) if hand.tourNo is not None else self.clearMoneyString(player.group('ANTE'))
                )
            else:
                hand.addAnte(
                    player.group('PNAME'), 
                    str(Decimal(self.clearMoneyString(player.group('ANTE')))*100) if hand.tourNo is not None else self.clearMoneyString(player.group('ANTE'))
                )
            pnames.add(player.group('PNAME'))
    
    def readBringIn(self, hand):
        m = self.re_BringIn.search(hand.handText,re.DOTALL)
        if m:
            #~ logging.debug("readBringIn: %s for %s" %(m.group('PNAME'),  m.group('BRINGIN')))
            hand.addBringIn(
                m.group('PNAME'), 
                str(Decimal(self.clearMoneyString(m.group('BRINGIN')))*100) if hand.tourNo is not None else self.clearMoneyString(m.group('BRINGIN'))
            )
        
    def readBlinds(self, hand):
        for a in self.re_PostSB.finditer(hand.handText):
            hand.addBlind(
                a.group('PNAME'), 
                'small blind', 
                str(Decimal(self.clearMoneyString(a.group('SB')))*100) if hand.tourNo is not None else self.clearMoneyString(a.group('SB'))
            )
        for a in self.re_PostBB.finditer(hand.handText):
            hand.addBlind(
                a.group('PNAME'), 
                'big blind', 
                str(Decimal(self.clearMoneyString(a.group('BB')))*100) if hand.tourNo is not None else self.clearMoneyString(a.group('BB'))
            )
        for a in self.re_PostDeadSB.finditer(hand.handText):
            # Dead small blind: goes in the pot but counts toward no bet. Not addBlind('secondsb'),
            # which uses the game's small blind, and Lim_Blinds can make that differ from the amount posted
            player = a.group('PNAME')
            hand.checkPlayerExists(player, 'readBlinds')
            amount = Decimal(self.clearMoneyString(a.group('SB')))
            if hand.tourNo is not None:
                amount = amount * 100
            hand.stacks[player] -= amount
            hand.actions['BLINDSANTES'].append((player, 'secondsb', amount, hand.stacks[player]==0))
            hand.bets['BLINDSANTES'][player].append(amount)
            hand.pot.addCommonMoney(player, amount)
            hand.posted = hand.posted + [[player, 'secondsb']]
        for a in self.re_PostBoth.finditer(hand.handText):
            if a.group('PNAME') == '???' and Decimal(self.clearMoneyString(a.group('SBBB'))) == 0:
                continue  # placeholder line some hands carry: "???: posts blind 0"
            hand.addBlind(
                a.group('PNAME'), 
                'big blind', 
                str(Decimal(self.clearMoneyString(a.group('SBBB')))*100) if hand.tourNo is not None else self.clearMoneyString(a.group('SBBB'))
            )
        for a in self.re_PostStraddle.finditer(hand.handText):
            hand.addBlind(
                a.group('PNAME'), 
                'straddle', 
                str(Decimal(self.clearMoneyString(a.group('STRADDLE')))*100) if hand.tourNo is not None else self.clearMoneyString(a.group('STRADDLE'))
            )

    def readHoleCards(self, hand):
#    streets PREFLOP, PREDRAW, and THIRD are special cases beacause
#    we need to grab hero's cards
        if hand.pointsGame:
            return self.readPointsHoleCards(hand)
        if hand.gametype['category'] == 'sstudhilo':
            self.readSuperStudThird(hand)
        for street in ('PREFLOP', 'DEAL'):
            if street in hand.streets.keys():
                m = self.re_HeroCards.finditer(hand.streets[street])
                for found in m:
#                    if m == None:
#                        hand.involved = False
#                    else:
                    newcards = [x for x in found.group('NEWCARDS').split(' ') if x != 'X']
                    if len(newcards)>0: 
                        hand.hero = found.group('PNAME')  
                        _street = 'FLOP' if hand.gametype['category'] == 'aof_omaha' else street
                        hand.addHoleCards(_street, hand.hero, closed=newcards, shown=False, mucked=False, dealt=True)

        for street, text in hand.streets.iteritems():
            if not text or street in ('PREFLOP', 'DEAL'): continue  # already done these
            if street == 'THIRD' and hand.gametype['category'] == 'sstudhilo': continue
            m = self.re_HeroCards.finditer(hand.streets[street])
            for found in m:
                player = found.group('PNAME')
                if found.group('NEWCARDS') is None:
                    newcards = []
                else:
                    newcards = [x for x in found.group('NEWCARDS').split(' ') if x != 'X']
                if found.group('OLDCARDS') is None:
                    oldcards = []
                else:
                    oldcards = [x for x in found.group('OLDCARDS').split(' ') if x != 'X']
                
                if street == 'THIRD' and len(newcards) == 3: # hero in stud game
                    hand.hero = player
                    hand.dealt.add(player) # need this for stud??
                    hand.addHoleCards(street, player, closed=newcards[0:2], open=[newcards[2]], shown=False, mucked=False, dealt=False)
                else:
                    hand.addHoleCards(street, player, open=newcards, closed=oldcards, shown=False, mucked=False, dealt=False)


    def readPointsHoleCards(self, hand):
        """Taiwanese and Open Face: every player's cards are shown face up when placed.
           Taiwanese keeps the 7 cards in placing order (1, 2, 4); Open Face keeps the 13 cards
           bottom, middle, top, with jokers replaced as the shows line gives them."""
        if len(hand.players) < 2:
            raise FpdbHandPartial(_("Less than 2 players - Assuming hand '%s' was cancelled.") % hand.handid)
        for found in self.re_HeroCards.finditer(hand.handText):
            if [x for x in found.group('NEWCARDS').split(' ') if x != 'X']:
                hand.hero = found.group('PNAME')
        cards = {}
        for found in self.re_Places.finditer(hand.handText):
            rows = [found.group('BOTTOM'), found.group('MIDDLE'), found.group('TOP')]
            if hand.gametype['category'] == 'taiwanese':
                rows.reverse()
            cards[found.group('PNAME')] = [c for c in " ".join(rows).split(' ') if c not in ('-', '')]
        strings = {}
        if hand.gametype['category'] in self.ofc_games:
            for found in self.re_OFCShows.finditer(hand.handText):
                cards[found.group('PNAME')] = " ".join([found.group('BOTTOM'), found.group('MIDDLE'), found.group('TOP')]).split(' ')
                strings[found.group('PNAME')] = found.group('STRING')
        for player, hcs in cards.iteritems():
            hcs = [c if c in Card.encodeCardList else '0x' for c in hcs]  # jokers are stored as unknown cards
            hand.addHoleCards('PREFLOP', player, closed=hcs, shown=True, mucked=False, dealt=(player == hand.hero))
            if strings.get(player):
                hand.showdownStrings[player] = strings[player]

    def readSuperStudThird(self, hand):
        """Super Stud Hi-Lo deals five cards on third street; each player then keeps three
           ("discards cards. Updated hand [..]"). Store the three kept, or all five dealt if the player
           folded before the discard."""
        text = hand.streets['THIRD']
        kept = dict((u.group('PNAME'), u.group('CARDS').split(' ')) for u in self.re_UpdatedHand.finditer(text))
        for found in self.re_HeroCards.finditer(text):
            player = found.group('PNAME')
            dealt = found.group('NEWCARDS').split(' ')
            known = [x for x in dealt if x != 'X']
            if len(known) == len(dealt):
                hand.hero = player
            if player in kept:
                closed, opencards = kept[player][0:2], kept[player][2:]
            elif len(known) == len(dealt):
                closed, opencards = known[0:2], known[2:]
            else:
                closed, opencards = ['0x'] * (len(dealt) - len(known)), known
            hand.addHoleCards('THIRD', player, closed=closed, open=opencards, shown=False, mucked=False, dealt=(player == hand.hero))

    def readAction(self, hand, street):
        if hand.gametype['split'] and street in hand.communityStreets:
            s = street + '2'
        else:
            s = street
        if not hand.streets[s]:
            return 
        m = self.re_Action.finditer(hand.streets[s])
        for action in m:
            acts = action.groupdict()
            if action.group('ATYPE') in (' discards', ' stands pat', ' draws') and hand.gametype['category'] in ('drawmaha', 'dramadugi'):
                street = 'DRAWTWO'
            #log.error("DEBUG: %s acts: %s" % (street, acts))
            if action.group('ATYPE') == ' folds':
                hand.addFold( street, action.group('PNAME'))
            elif action.group('ATYPE') == ' checks':
                hand.addCheck( street, action.group('PNAME'))
            elif action.group('ATYPE') == ' calls':
                hand.addCallTo(
                    street, 
                    action.group('PNAME'), 
                    str(Decimal(self.clearMoneyString(action.group('BET')))*100) if hand.tourNo is not None else self.clearMoneyString(action.group('BET'))
                )
            elif action.group('ATYPE') == ' raises':
                if action.group('BETTO') is not None:
                    hand.addRaiseTo(
                        street,
                        action.group('PNAME'),
                        str(Decimal(self.clearMoneyString(action.group('BETTO')))*100) if hand.tourNo is not None else self.clearMoneyString(action.group('BETTO')) 
                    )
                elif action.group('BET') is not None:
                   hand.addCallandRaise(
                       street, 
                       action.group('PNAME'),
                       str(Decimal(self.clearMoneyString(action.group('BET')))*100) if hand.tourNo is not None else self.clearMoneyString(action.group('BET'))
                    ) 
            elif action.group('ATYPE') == ' bets':
                if street in ('PREFLOP', 'THIRD', 'DEAL'):
                    hand.addRaiseTo(
                        street,
                        action.group('PNAME'), 
                        str(Decimal(self.clearMoneyString(action.group('BET')))*100) if hand.tourNo is not None else self.clearMoneyString(action.group('BET'))
                    )
                else:
                    hand.addBet(
                        street,
                        action.group('PNAME'), 
                        str(Decimal(self.clearMoneyString(action.group('BET')))*100) if hand.tourNo is not None else self.clearMoneyString(action.group('BET'))
                    )
            elif action.group('ATYPE') == ' discards':
                hand.addDiscard(street, action.group('PNAME'), len(action.group('CARDS').split(" ")), action.group('CARDS'))
                if action.group('DRAWS1') is not None:
                    player = action.group('PNAME')
                    newcards = [x for x in action.group('DRAWS1').split(' ') if x != 'X']
                    discards = action.group('CARDS').split(' ')
                    laststreet = hand.allStreets[hand.allStreets.index(street)-1]
                    if hand.gametype['category'] in ('drawmaha', 'dramadugi'):
                        laststreet = 'DEAL'  # the one draw is from the dealt hand: no cards change on the flop itself
                    if hand.gametype['category'] == 'archie':
                        # "stands pat" has no cards: the hand is still that of the last draw with cards
                        while laststreet != 'DEAL' and player not in hand.holecards[laststreet]:
                            laststreet = hand.allStreets[hand.allStreets.index(laststreet)-1]
                    oldcards = [x for x in hand.join_holecards(player, True, laststreet) if x not in discards]
                    hand.addHoleCards(street, player, open=newcards, closed=oldcards, shown=False, mucked=False, dealt=False)
            elif action.group('ATYPE') == ' draws':
                hand.addDiscard(street, action.group('PNAME'), self.clearMoneyString(action.group('BET')))
            elif action.group('ATYPE') == ' stands pat':
                hand.addStandsPat( street, action.group('PNAME'), action.group('CARDS'))
            else:
                log.debug(_("DEBUG:") + " " + _("Unimplemented %s: '%s' '%s'") % ("readAction", action.group('PNAME'), action.group('ATYPE')))


    def readShowdownActions(self, hand):
        pass

    def readCollectPot(self,hand):
        if ((hand.gametype['category'] == '27_1draw' and hand.gametype['limitType'] == 'nl')) or hand.pointsGame:
            hand.adjustCollected = False
        else:
            hand.adjustCollected = True
        if hand.pointsGame:
            self.readPointsResults(hand)
        for m in self.re_CollectPot.finditer(hand.handText if not hand.pointsGame else ''):
            pot = str(Decimal(self.clearMoneyString(m.group('POT')))*100) if hand.tourNo is not None else self.clearMoneyString(m.group('POT'))
            hand.addCollectPot(player=m.group('PNAME'),pot=pot)
        for m in self.re_Rake.finditer(hand.handText):
            if hand.rakes.get('rake'):
                hand.rakes['rake'] += Decimal(self.clearMoneyString(m.group('RAKE')))
            else:
                hand.rakes['rake'] = Decimal(self.clearMoneyString(m.group('RAKE')))

    def readPointsResults(self, hand):
        """Points games have no betting: the summary gives each player's net result.
           A loser's loss goes into the pot as common money (like a dead ante, but without the
           uncalled-ante return in Pot.end), a winner collects their net, and the rake is what is left."""
        pre, post = hand.handText.split('*** SUMMARY *')
        seats = dict((p[0], p[1]) for p in hand.players)
        for m in self.re_PointsResult.finditer(post):
            player = seats.get(int(m.group('SEAT')))
            if player is None:
                continue
            sign = m.group('NET') or '0'  # a player who broke even has no result
            net = Decimal(self.clearMoneyString(sign.lstrip('+-')))
            if hand.tourNo is not None:
                net = net * 100
            hand.dealt.add(player)  # no actions: keeps sittingOut() from dropping the player
            if sign.startswith('-') and net > 0:
                hand.pot.addCommonMoney(player, net)
            elif net > 0:
                hand.addCollectPot(player=player, pot=str(net))

    def readNets(self, hand):
        """Each player's net result from the summary ("Seat N: name (stack) -1,050"), by player name."""
        pre, post = hand.handText.split('*** SUMMARY *')
        seats = dict((p[0], p[1]) for p in hand.players)
        nets = {}
        for m in self.re_PointsResult.finditer(post):
            player = seats.get(int(m.group('SEAT')))
            if player is None:
                continue
            net = Decimal(self.clearMoneyString(m.group('NET') or '0'))
            nets[player] = net * 100 if hand.tourNo is not None else net
        return nets

    def reportedRake(self, hand):
        reported = hand.rakes.get('rake') or Decimal(0)
        return reported * 100 if hand.tourNo is not None else reported

    def rebuildCollected(self, hand):
        """Some hands with a side pot leave it out of the "wins" lines, or print the winner's final
           stack as the pot. Rebuild what each player collected from the summary nets:
           collected = net + what the player put in. Only used if the result adds up to the reported rake."""
        nets = self.readNets(hand)
        if not nets:
            return False
        reported = self.reportedRake(hand)
        collected = []
        for p in hand.players:
            player = p[1]
            won = nets.get(player, Decimal(0)) + hand.pot.committed[player] + hand.pot.common[player]
            if won < 0:
                return False
            if won > 0:
                collected.append([player, won])
        total = sum([c[1] for c in collected])
        if total + reported != hand.totalpot:
            return False
        hand.collected = collected
        hand.collectees = dict((c[0], c[1]) for c in collected)
        hand.totalcollected = total
        hand.rake = reported
        return True

    def getRake(self, hand):
        if not hand.pointsGame:
            try:
                HandHistoryConverter.getRake(self, hand)
            except FpdbParseError:
                if self.rebuildCollected(hand):
                    log.info(_("KingsClubToFpdb.getRake: '%s': collected amounts rebuilt from the summary") % hand.handid)
                    return
                raise
            if hand.rake != self.reportedRake(hand) and self.rebuildCollected(hand):
                # The wins lines missed a pot (the rake came out wrong); the summary nets add up
                log.info(_("KingsClubToFpdb.getRake: '%s': collected amounts rebuilt from the summary") % hand.handid)
            return
        hand.rake = hand.totalpot - hand.totalcollected
        reported = self.reportedRake(hand)
        if hand.rake != reported:
            log.error(_("KingsClubToFpdb.getRake: '%s': results do not add up: rake %s, reported %s") % (hand.handid, hand.rake, reported))
            raise FpdbParseError

    def readShownCards(self,hand):
        if hand.pointsGame:
            return  # read with the hole cards
        runIt = False
        for shows in self.re_ShowdownAction.finditer(hand.handText):
            player = shows.group('PNAME').replace('Run 1: ', '')
            if 'Run 2: ' in shows.group('PNAME'):
                runIt = True
            else:
                cards = [x for x in shows.group('CARDS').split(' ') if x != 'X']
                if hand.gametype['category'] == 'sstudhilo' and len(cards) < 7:
                    hand.shown.add(player)  # cards already read street by street
                    continue
                hand.addShownCards(cards, player, shown=True, mucked=False)
        if runIt and 'DRAWTWO' in hand.holeStreets:
            # Run it twice in a triple draw: DRAWTWO is already a real street, and fpdb has
            # no room for a fifth set of hole cards, so keep the first run's cards only
            runIt = False
        if runIt:
            hand.streetList += ['DRAWTWO']
            hand.allStreets += ['DRAWTWO']
            hand.holeStreets += ['DRAWTWO']
            hand.actionStreets += ['DRAWTWO']
            hand.streets['DRAWTWO'] = ""
            hand.actions['DRAWTWO'] = []
            hand.holecards['DRAWTWO'] = {}
            for shows in self.re_ShowdownAction.finditer(hand.handText):
                if 'Run 2: ' in shows.group('PNAME'):
                    cards = [x for x in shows.group('CARDS').split(' ') if x != 'X']
                    hand.addShownCards(cards, shows.group('PNAME').replace('Run 2: ', ''), shown=True, mucked=False)               
                    