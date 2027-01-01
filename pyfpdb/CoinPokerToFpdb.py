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

"""CoinPoker hand histories.

CoinPoker writes PokerStars-style text with its own header, all-in, straddle and
run-it-twice lines, so this converter rewrites each hand into the PokerStars
layout (toStars) and lets PokerStarsToFpdb read it. The headers seen so far:

  CoinPoker Hand #N: NLH (₮0.25/₮0.50/₮0.13) 2026/11/11 12:31:32 EST
      The client's own export (2026). The third number is the ante. 'PLO 4' is
      4 card Omaha. The time is the player's own: 'EST', 'CEST', or just '-03'.
      A tournament is named on the second line, which has no table number:
      Tournament '₮8.80 Thursday Asia Grind' '118021' 7-max Seat #7 is the button
      'PLO 4 BombPot' is a hand where everybody antes and there are two boards from the flop on.
      Also seen without 'CoinPoker', and with each player's number and the times of each action.
  CoinPoker Hand #N: Hold'em No Limit (50/100 ante 20) - 2025/09/05 11:30:34 GMT
  CoinPoker Hand #N: Tournament #N, ₮22 Mini Sunday Special Hold'em No Limit (600/1200 ante 150 play) ...
      The older client (2024 to early 2026). It leaves the ₮ off the amounts.
  Poker Hand #N: Hold'em No Limit (50/100) 2024/12/02 23:23:40 GMT
      The same, from 2022 to 2025, without the site's name. GGPoker's header starts
      the same way: re_Identify tells them apart.
  Hand #N: Hold'em No Limit (€0.01/€0.02 ante €0.00 eur) 2024/11/18 17:34:19 GMT
      The same again, without 'Poker'. The € is only a label: the tables are ₮ tables.
      The same software also ran a euro room. Its cash hands, from 2017 to 2020, have
      no ₮ in the table's name: they keep their euros.
  CoinPoker Hand #N: Omaha Pot Limit (₮0.50/₮1.00 - Ante ₮0.20 CPCC) - 2026/02/22 18:28:09 UTC
      Made by a hand history converter (CPCC), from any year.

Choices that are not in the text:

- ₮ is USDT, a token pegged to the US dollar, and is stored as USD.
- Before October 2020 the cash tables were played in CHP, CoinPoker's own token. The
  text gives no currency, so it goes by the date. CHP was worth cents: it is not USD.
- Tournament buy-ins are only in the tournament's name, as one amount: it is
  stored as the buy-in with no fee. The bounty part of a PKO is not given.
- The 2026 export has no tournament table number. Its hand ids are a table's
  number followed by a five digit count of that table's hands (from 00001), so
  the table is the hand id without the last five digits.
"""

import L10n
_ = L10n.get_translation()

import re
import datetime
from HandHistoryConverter import *
from PokerStarsToFpdb import PokerStars
from decimal_wrapper import Decimal


class CoinPoker(PokerStars):

    sitename = "CoinPoker"
    filetype = "text"
    codepage = ("utf8", "cp1252")
    siteId   = 33  # Needs to match id entry in Sites database

    # An unbranded header is CoinPoker's when it has a ₮ in it, no ' - ' before the date, or a time in GMT
    re_Identify = re.compile(u'(Coin[Pp]oker\\sHand\\s?\\#\\d+:'
                             u'|(?<!\\S)Poker\\sHand\\s\\#\\d+:(?=[^\\n]*(\u20ae|\\)\\s\\d{4}/\\d\\d/\\d\\d\\s|:\\d\\d\\sGMT))'
                             # the client's own export of 2026, copied without the site's name
                             u'|^[\ufeff \\t]*Hand\\s\\#\\d+:\\s(NLH|PLO\\s?[456]?)\\s\\([^\\n]+\\n\\s*(Table|Tournament)\\s\\x27'
                             u'|^[\ufeff \\t]*Hand\\s\\#\\d+:(?=[^\\n]*\\)\\s(-\\s)?\\d{4}/\\d\\d/\\d\\d\\s[\\d:]+\\sGMT))', re.MULTILINE)

    # Some texts have blank lines inside a hand: a new hand starts at its header
    re_SplitHands = re.compile(u'\\n\\s*(?=(?:(?:Coin[Pp]oker|Poker)\\s)?Hand\\s?\\#\\d+:|\\Z)')

    # Also reads the site's own text, for Anonymise.py
    re_PlayerInfo = re.compile(PokerStars.re_PlayerInfo.pattern
                               .replace(u'\\((', u'\\((\u20ae|[\u0432\u00e2]\u201a[\u00ae\u00ac]|', 1)
                               .replace(u'(?P<CASH>[,.0-9]+)', u'(?P<CASH>[,.0-9]+(e\\+\\d\\d)?)', 1), PokerStars.re_PlayerInfo.flags)

    # PokerStars' header regex, for the header toStars() writes
    re_GameInfo = re.compile(
        PokerStars.re_GameInfo.pattern.replace(
            u'(?P<SITE>PokerStars|', u'(?P<SITE>CoinPoker|PokerStars|', 1),
        PokerStars.re_GameInfo.flags)

    re_Header = re.compile(u"""
        ^\\s*((Coin[Pp]oker|Poker)\\s)?Hand\\s?\\#(?P<HID>\\d+):\\s+
        (Tournament\\s\\#(?P<TOURNO>\\d+),\\s+(?P<TNAME>[^\\n]*?)\\s*)?
        (?P<GAME>(NLH|PLO(\\s?[456])?)(?=\\s(BombPot\\s)?\\()|Hold'em\\sNo\\sLimit|([56]\\sCard\\s)?Omaha(\\sHi/Lo)?\\sPot\\sLimit)\\s(BombPot\\s)?
        (-\\s)?(Level\\??\\s([^\\s(]+\\s)?)?
        \\([\u20ae$\u20ac]?(?P<SB>[,.\\d]+)/[\u20ae$\u20ac]?(?P<BB>[,.\\d]+)
        (/[\u20ae$]?[,.\\d]+|\\s(-\\s)?[Aa]nte(\\s[\u20ae$\u20ac]?[,.\\d]+)?|\\s(-\\s)?[.\\d]+)?
        (\\s(CPCC|USD|EUR|eur|play))?\\s*\\)
        ([^\\w\\n]{0,8}|_)\\s*(-\\s*)*
        (?P<DATE>\\d{4}/\\d\\d/\\d\\d)\\s-?(?P<TIME>\\d+:\\d+:\\d+)([ ](?P<TZ>[A-Z]{2,5}\\b|[+-]\\d{2}(:?\\d{2})?))?
        [^\\n]*\\n""", re.VERBOSE)
    # The day the cash tables went from CHP to USDT
    usdtFrom     = u'2020/10/01'
    re_StarsDate = re.compile(u' - (?P<DATE>\\d{4}/\\d\\d/\\d\\d) [\\d:]+ UTC$', re.MULTILINE)
    re_TourneyLine = re.compile(u"^Tournament '(?P<TNAME>.*)' '(?P<TOURNO>\\d+)' ")
    re_TableLine   = re.compile(u"^Table '")

    gameNames = {'NLH'  : u"Hold'em No Limit",
                 'PLO'  : u'Omaha Pot Limit',
                 'PLO4' : u'Omaha Pot Limit',
                 'PLO5' : u'5 Card Omaha Pot Limit',
                 'PLO6' : u'6 Card Omaha Pot Limit'}

    # Hours from GMT. The name says whether summer time was on, so these are fixed: 'MST' in
    # July is Arizona, not the summer time changeTimezone would give it. Names not listed go there.
    # CST could also be China's and IST Israel's; GMT, UTC and offsets like '-03' need no guess.
    timezones = {'GMT': 0, 'UTC': 0, 'WET': 0, 'WEST': 1, 'BST': 1, 'CET': 1, 'CEST': 2, 'EET': 2, 'EEST': 3,
                 'MSK': 3, 'IST': 5.5, 'KST': 9, 'JST': 9, 'AWST': 8, 'ACST': 9.5, 'ACDT': 10.5,
                 'AEST': 10, 'AEDT': 11, 'NZST': 12, 'NZDT': 13,
                 'NST': -3.5, 'NDT': -2.5, 'AST': -4, 'ADT': -3, 'EST': -5, 'EDT': -4, 'CST': -6, 'CDT': -5,
                 'MST': -7, 'MDT': -6, 'PST': -8, 'PDT': -7, 'AKST': -9, 'AKDT': -8, 'HST': -10}

    # A buy-in in a tournament's name. '₮4.40 Sat to ₮44 ...', '₮8.88 Turbo *₮88 ADDED*' and
    # '20 Seats to ₮150 ...' also name prizes and target tournaments.
    re_BuyIn = re.compile(u'(?<!to )(?<!To )\u20ae(?P<BUYIN>\\d[\\d,]*(\\.\\d+)?)(?![,.]?\\d|[KkMm]\\b)'
                          u'(\\+\u20ae?(?P<FEE>\\d[\\d,]*(\\.\\d+)?))?(?!\\s*(ADDED|Added|added|GTD|Gtd|gtd))')

    # Text copied from some web pages loses the asterisks of the street lines
    re_BareStreet = re.compile(u'^(?P<STREET>HOLE CARDS|FLOP(?= \\[)|TURN(?= \\[)|RIVER(?= \\[)|SHOW ?DOWN|SUMMARY)'
                               u'(?P<REST>( \\[.*)?)$')
    re_Street   = re.compile(u'^\\*\\*\\* ((?P<RUN>FIRST|SECOND) )?(?P<STREET>FLOP|TURN|RIVER|SHOW ?DOWN) \\*\\*\\*')
    re_Seat     = re.compile(u'^Seat (?P<SEAT>\\d+): (?P<PNAME>.+) \\([,.\\d]+ in chips(, [,.\\d]+ bounty)?\\)')
    re_Label    = re.compile(u'\u20ac(?=[\\d,.])')
    # A ₮ or € that was saved as UTF-8 and read as Windows-1251 or Windows-1252
    re_Garbled  = re.compile(u'[\u0432\u00e2]\u201a([\u00ae\u00ac])')
    re_Chips    = re.compile(u'\u20ae(?=[\\d,.])')
    re_BigNumber = re.compile(u'(?<![\\w.])\\d\\.\\d+e\\+\\d\\d(?!\\w)')
    re_Blinds   = re.compile(u'^posts (auto )?(?P<TYPE>small blind|big blind|straddle)(?P<DEAD> \\(dead\\))? (?P<AMT>[,.\\d]+)')
    re_AnteAllIn = re.compile(u'^posts (the )?ante [,.\\d]+ (ALLIN|and is all-in)$')
    re_DeadSmall = re.compile(u'^posts small blind \\(dead\\) and big blind (?P<AMT>[,.\\d]+)')
    # A seat line with the player's number, and the times some texts add to each line
    re_NumberedSeat = re.compile(u'^Seat \\d+: (?P<PNAME>.+) (?P<NUMBER>\\(\\d{5,9}\\)) \\([\u20ae$\u20ac]?[,.\\d]+ in chips', re.MULTILINE)
    re_Stamps   = re.compile(u'( \\[(\\d\\d:\\d\\d:\\d\\d|init:[^\\]\\n]*)\\])+[ ]*$', re.MULTILINE)
    re_Straddle = re.compile(u'^STRADDLE (?P<AMT>[,.\\d]+)')
    re_Bets     = re.compile(u'^(?P<ACT>bets|calls) (?P<AMT>[,.\\d]+)')
    re_RaiseTo  = re.compile(u'^raises [,.\\d]+ to (?P<AMT>[,.\\d]+)')
    # 'ALLIN X' and the older 'raises X and is all-in' give only the chips added
    re_AllIn    = re.compile(u'^(ALLIN|raises) (?P<AMT>[,.\\d]+)( and is all-in)?$')
    re_Return   = re.compile(u'^RETURN (?P<AMT>[,.\\d]+)')
    re_Splash   = re.compile(u'^(MEGA )?SPLASH dropped (?P<AMT>[,.\\d]+)')
    re_Showed   = re.compile(u'^(?P<HEAD>Seat \\d+: (?P<PNAME>.+?)( \\([a-z /]+\\))*) showed (?P<CARDS>\\[[^\\]]*\\])(?P<REST>.*)$')
    re_Totals   = re.compile(u'^Total pot [$\u20ac]?(?P<POT>[,.\\d]+)( \\| (Rake|CC) [$\u20ac]?(?P<RAKE>[,.\\d]+))?'
                             u'( \\| Splash Fee [$\u20ac]?(?P<FEE>[,.\\d]+))?', re.MULTILINE)
    re_Uncalled = re.compile(u'^Uncalled bet \\(', re.MULTILINE)
    re_AllInLine = re.compile(u'^.+: (bets|calls|raises) .* and is all-in$', re.MULTILINE)

    def processHand(self, handText):
        handText = handText.lstrip(u'\ufeff')   # the first hand of a file can start with a byte order mark
        if self.isPartial(handText):
            raise FpdbHandPartial(_("Could not identify as a %s hand") % self.sitename)
        return PokerStars.processHand(self, self.toStars(handText))

    def toStars(self, handText):
        """Rewrite one CoinPoker hand into the PokerStars layout."""
        handText = self.re_Garbled.sub(lambda m: u'\u20ae' if m.group(1) == u'\u00ae' else u'\u20ac', handText)
        m = self.re_Header.match(handText)
        if not m:
            log.error(_("CoinPokerToFpdb.toStars: '%s'") % handText[0:200])
            raise FpdbParseError
        text = self.re_BigNumber.sub(self.plainNumber, self.re_Label.sub(u'\u20ae', handText[m.end():]))
        text = self.re_Stamps.sub(u'', text)
        for seat in self.re_NumberedSeat.finditer(text):
            text = text.replace(u'%s %s' % seat.group('PNAME', 'NUMBER'), seat.group('PNAME'))
        lines = [line.strip() for line in text.split(u'\n') if line.strip()]
        tourNo, name = m.group('TOURNO'), m.group('TNAME')
        for i, line in enumerate(lines):
            t = self.re_TourneyLine.match(line)
            if t:
                tourNo, name = t.group('TOURNO'), t.group('TNAME')
                table = u'%s %d' % (tourNo, int(m.group('HID')) // 100000)
                lines[i] = u"Table '%s' %s" % (table, line[t.end():])
                break
            elif self.re_TableLine.match(line):
                break

        game = m.group('GAME')
        head = u'CoinPoker Hand #%s: ' % m.group('HID')
        money = u''
        if tourNo:
            head += u'Tournament #%s, %s' % (tourNo, self.buyIn(name))
        else:
            money = u'\u20ac' if self.isEuros(m.group(0), lines) else u'$'
        head += u'%s (%s%s/%s%s) - %s' % (self.gameNames.get(game.replace(u' ', u''), game),
                                          money, m.group('SB').replace(u',', u''),
                                          money, m.group('BB').replace(u',', u''),
                                          self.utcTime(u'%s %s' % (m.group('DATE'), m.group('TIME')), m.group('TZ')))
        body = self.streets(lines)
        return u'\n'.join([head] + self.summary(self.actions(body, money)))

    def determineGameType(self, handText):
        info = PokerStars.determineGameType(self, handText)
        m = self.re_StarsDate.search(handText)
        if info['type'] == 'ring' and info['currency'] == 'USD' and m and m.group('DATE') < self.usdtFrom \
                and u'\u20ae' not in handText:
            info['currency'] = 'CHP'
        return info

    def isEuros(self, header, lines):
        """The euro room's cash hands have no site name in the header and no ₮ in the table's name."""
        table = u''.join([line for line in lines if self.re_TableLine.match(line)][:1])
        return u'\u20ac' in header and u'Coin' not in header and u'\u20ae' not in table

    @staticmethod
    def plainNumber(m):
        """The older client writes stacks and pots of a million and more as '1.11328e+06'."""
        return u'{0:f}'.format(Decimal(m.group(0)))

    def buyIn(self, name):
        """PokerStars' '$8.80+$0 USD ' from a tournament's name, 'Freeroll ', or nothing when it is not given."""
        m = self.re_BuyIn.search(name)
        if m:
            return u'$%s+$%s USD ' % (m.group('BUYIN').replace(u',', u''), (m.group('FEE') or u'0').replace(u',', u''))
        if u'freeroll' in name.lower():
            return u'Freeroll '
        return u''

    def utcTime(self, time, tz):
        """'2026/11/11 17:31:32 UTC' from the player's local time. No zone given means GMT."""
        time = datetime.datetime.strptime(time, "%Y/%m/%d %H:%M:%S")
        if tz and tz[0] in u'+-':
            digits = tz[1:].replace(u':', u'').ljust(4, u'0')
            offset = datetime.timedelta(hours=int(digits[:2]), minutes=int(digits[2:]))
            time = time - offset if tz[0] == u'+' else time + offset
        elif tz in self.timezones:
            time = time - datetime.timedelta(hours=self.timezones[tz])
        elif tz:
            time = HandHistoryConverter.changeTimezone(time, str(tz), "UTC")
        return u'%s UTC' % time.strftime("%Y/%m/%d %H:%M:%S")

    def boardByBoard(self, lines):
        """A bomb pot has two boards from the flop on. Each street gives both, and then the
        betting. Put the second board after the first one, as in a hand that is run twice."""
        if not lines or not [line for line in lines if line == u'Hand was run with two boards']:
            return lines
        second = [line for line in lines if re.match(u'^\\*\\*\\* SECOND (FLOP|TURN|RIVER) ', line)]
        lines = [line for line in lines if line not in second]
        ends = [i for i, line in enumerate(lines) if re.match(u'^\\*\\*\\* (FIRST )?SHOW ?DOWN|^\\*\\*\\* SUMMARY', line)]
        return lines[:ends[0]] + second + lines[ends[0]:] if ends else lines + second

    def streets(self, lines):
        """Give the street lines PokerStars' names.
        CoinPoker calls a street FIRST as soon as a later one is run twice, so
        'FIRST FLOP' is a plain FLOP when no SECOND FLOP follows. The older
        client repeats the plain TURN, RIVER and SHOW DOWN lines for the second run."""
        out = []
        for line in lines:
            if line.startswith(u'*** RNG ***') or line == u'RNG':
                break   # the shuffle's proof, after the hand
            m = self.re_BareStreet.match(line)
            if m:
                line = u'*** %s ***%s' % (m.group('STREET'), m.group('REST'))
            line = line.replace(u'*** SHOWDOWN ***', u'*** SHOW DOWN ***').replace(u' SHOWDOWN ***', u' SHOW DOWN ***')
            m = self.re_Street.match(line)
            if m:
                line = re.sub(u'\\s*\\{Rake:[^}]*\\}', u'', line)
            out.append(line)
        out = self.boardByBoard(out)
        runs = {}
        for i, line in enumerate(out):
            m = self.re_Street.match(line)
            if m:
                runs.setdefault(m.group('STREET'), []).append(i)
        for street, places in runs.items():
            for i, run in zip(places, (u'FIRST ', u'SECOND ')):
                plain = out[i].replace(u'*** FIRST ', u'*** ', 1).replace(u'*** SECOND ', u'*** ', 1)
                out[i] = plain if len(places) == 1 else plain.replace(u'*** ', u'*** ' + run, 1)
        return out

    def actions(self, lines, money):
        """Rewrite the lines CoinPoker words its own way. ALLIN is a bet, a call or
        a raise, so this keeps count of what each player has put in on the street."""
        out, players, street, last, summary, autos = [], [], {}, Decimal(0), False, {}
        broke = set()   # who went all-in with the ante
        for line in lines:
            if summary or self.re_TableLine.match(line):
                out.append(self.re_Chips.sub(money, line) if summary else line)
                continue
            if line.startswith(u'*** '):
                if self.re_Street.match(line):
                    street, last, autos = {}, Decimal(0), {}
                summary = line.startswith(u'*** SUMMARY ***')
                out.append(line)
                continue
            line = re.sub(u'[\u20ae$\u20ac](?=[\\d,.])', u'', line)
            m = self.re_Seat.match(line)
            if m:
                players.append(m.group('PNAME'))
                out.append(line.replace(u') out of hand', u') is sitting out'))
                continue
            m = self.re_Splash.match(line)
            if m:
                out.append(u'STP added: %s' % (money + m.group('AMT')))
                continue
            pname, act = self.splitPlayer(line, players)
            if pname is None:
                if not (line.startswith(u'Dealt to ') and not line.endswith(u']')):
                    out.append(line)
                continue
            put = street.get(pname, Decimal(0))
            if act.startswith(u'AUTOBB '):   # a player who comes in posts a big blind
                act = u'posts big blind ' + act[len(u'AUTOBB '):]
                autos[pname] = self.amount(self.re_Blinds.match(act))
            elif act.startswith(u'mucks hand ['):
                act = u'mucks hand'
            if self.re_AnteAllIn.match(act):
                broke.add(pname)
            elif pname in broke and act.startswith(u'posts '):
                continue   # the client writes the whole blind for them too, but no chips are left to post
            m = self.re_Blinds.match(act)
            if m:
                act = u'posts %s %s' % (m.group('TYPE'), m.group('AMT'))
                if not m.group('DEAD'):   # a dead blind goes to the pot, not towards a call
                    put += self.amount(m)
            elif self.re_DeadSmall.match(act):
                act = u'posts small & big blinds %s' % self.re_DeadSmall.match(act).group('AMT')
                put += last   # only the big blind goes towards a call
            elif act.startswith(u'posts ante '):
                act = u'posts the ante ' + act[len(u'posts ante '):]
            elif self.re_Straddle.match(act):
                m = self.re_Straddle.match(act)
                act = u'posts straddle %s' % m.group('AMT')
                put += self.amount(m)
            elif self.re_Bets.match(act):
                put += self.amount(self.re_Bets.match(act))
            elif self.re_RaiseTo.match(act):
                put = self.amount(self.re_RaiseTo.match(act))
                if pname in autos:
                    # 'raises 0.03 to 0.05' leaves out the blind the player came in with:
                    # the next player calls 0.07
                    put += autos[pname]
                    act = u'raises %s to %s%s' % (put - last, put, u' and is all-in' if act.endswith(u' and is all-in') else u'')
            elif self.re_AllIn.match(act):
                m = self.re_AllIn.match(act)
                put += self.amount(m)
                if last == 0:
                    act = u'bets %s and is all-in' % m.group('AMT')
                elif put <= last:
                    act = u'calls %s and is all-in' % m.group('AMT')
                else:
                    act = u'raises %s to %s and is all-in' % (put - last, put)
            elif self.re_Return.match(act):
                out.append(u'Uncalled bet (%s%s) returned to %s'
                           % (money, self.re_Return.match(act).group('AMT'), pname))
                continue
            street[pname], last = put, max(put, last)
            out.append(u'%s: %s' % (pname, act))
        return out

    @staticmethod
    def splitPlayer(line, players):
        """('name', 'folds') from 'name: folds', or (None, None). Names can hold a colon."""
        for pname in players:
            if line.startswith(pname + u': '):
                return pname, line[len(pname) + 2:]
        return None, None

    def amount(self, m):
        return Decimal(self.clearMoneyString(m.group('AMT')))

    def summary(self, lines):
        """The summary says 'showed' for every hand it knows, also for a hand that
        was mucked at the showdown and for the hero's when nobody called."""
        try:
            end = lines.index(u'*** SUMMARY ***')
        except ValueError:
            return lines
        body = lines[:end]
        for i in range(end + 1, len(lines)):
            m = self.re_Showed.match(lines[i])
            if not m or [l for l in body if l.startswith(m.group('PNAME') + u': shows [')]:
                continue
            if m.group('PNAME') + u': mucks hand' in body:
                lines[i] = u'%s mucked %s' % (m.group('HEAD'), m.group('CARDS'))
            else:
                lines[i] = m.group('HEAD') + m.group('REST').replace(u' and', u'', 1)
        return lines

    def siteTotals(self, hand):
        """The summary's total pot and rake. In a tournament there is no rake.
        A splash fee (the price of the splashed pots) leaves the table like rake."""
        m = self.re_Totals.search(hand.handText)
        if not m:
            return None, None
        pot, rake, fee = [Decimal(self.clearMoneyString(m.group(g) or u'0')) for g in ('POT', 'RAKE', 'FEE')]
        return pot, rake + fee

    def readCollectPot(self, hand):
        """Who got what is in the 'collected' lines: the summary gives only one of
        the pots of a player who wins several. Two things need working out:

        - The money of a splashed pot is in the total pot but not in the
          'collected' lines. The next hand's stacks show the winner of the main
          pot got it.
        - A player who is all-in can cash out: the site pays them for their
          chance to win, and takes their place in the pot. The text does not say
          so, but what was collected no longer adds up to the total pot."""
        pre = hand.handText.split('*** SUMMARY ***')[0]
        boards = []   # the 'collected' lines, by showdown: two when the hand was run twice
        for part in re.split(u'\*\*\* (?:FIRST |SECOND )?SHOW DOWN \*\*\*', pre):
            found = [[m.group('PNAME'), Decimal(self.clearMoneyString(m.group('POT')))]
                     for m in self.re_CollectPot2.finditer(part)]
            if found:
                boards.append(found)
        total, rake = self.siteTotals(hand)
        collected = sum([amount for found in boards for (pname, amount) in found])

        if boards and hand.pot.stp and total is not None and collected + rake != total:
            share = (hand.pot.stp / len(boards)).quantize(Decimal('0.01'))
            for i, found in enumerate(boards):
                if i == len(boards) - 1:
                    share = hand.pot.stp - share * i
                winners = [line for line in found if line[1] == found[0][1]]
                part = (share / len(winners)).quantize(Decimal('0.01'))
                for line in winners[1:]:
                    line[1] += part
                winners[0][1] += share - part * (len(winners) - 1)
            collected += hand.pot.stp

        for found in boards:
            for (pname, amount) in found:
                hand.addCollectPot(player=pname, pot=str(amount))

        # The older client leaves out 'Uncalled bet' when everyone folds before the
        # flop, and has the bet in the collected amount. An ante that nobody else posted
        # is returned before the cards, and says nothing about the bets
        hand.uncalledbets = not self.re_Uncalled.search(pre.split(u'*** HOLE CARDS ***')[-1])
        hand.roundPenny = True
        if total is not None and self.re_AllInLine.search(pre) and u'*** SHOW DOWN ***' in pre.replace(u'FIRST ', u''):
            if abs(total - rake - collected) > self.rounding(total) * (len(boards) + 1):
                hand.cashedOut = True
                hand.rake = rake

    @staticmethod
    def rounding(amount):
        """The older client writes amounts with six digits: 27707.5 is '27707.5', but 27707.46 also is."""
        digits = len(str(int(amount)))
        return Decimal(10) ** (digits - 6) if digits > 4 else Decimal('0.01')

    def getRake(self, hand):
        """Take out the rounding of large amounts, so the rake is what the site says."""
        total, rake = self.siteTotals(hand)
        if total is not None and hand.collectees and not hand.cashedOut:
            step = self.rounding(total)
            off = (hand.totalpot - hand.totalcollected) - rake
            if step > Decimal('0.01') and off != 0 and abs(off) <= step * (len(hand.collectees) + 1):
                hand.collected = [[pname, Decimal(amount)] for (pname, amount) in hand.collected]
                top = max(hand.collected, key=lambda line: line[1])
                top[1] += off
                hand.collectees[top[0]] += off
                hand.totalcollected += off
        PokerStars.getRake(self, hand)
