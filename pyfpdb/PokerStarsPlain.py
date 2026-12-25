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

"""A plain layout under PokerStars' name: 'PokerStars Hand #N: Limit Badugi - 5,000/10,000 - 2026-12-03 10:06:00 UTC'.

PokerStars doesn't write this itself. It is real money, but the text doesn't say in which currency (CURRENCY).
It differs from PokerStars' layout:

- The game and the limit are the other way round, and fixed limit gives the bets.
- 'calls 20000' is what the player has in on that street, as in 'raises to 20000', not what was added.
- 'bets' is also used where there is a blind or a bring-in to raise.
- 'Dealt to' has a line for everybody, with an X for each card nobody saw.
- All-ins and bets that nobody called aren't mentioned.
- The summary has what each player won or lost. The hand is only read when that adds up to the same.

toStars() rewrites such a hand in PokerStars' layout. It raises NotUnderstood for a line it doesn't know.
"""

import re
from decimal_wrapper import Decimal

GAMES = {u'Holdem'              : u"Hold'em",
         u'Omaha'               : u'Omaha',
         u'Omaha Hi-Lo'         : u'Omaha Hi/Lo',
         u'Omaha 5 Card'        : u'5 Card Omaha',
         u'Seven Card Stud'     : u'7 Card Stud',
         u'Seven Card Stud Hi-Lo' : u'7 Card Stud Hi/Lo',
         u'Razz'                : u'Razz',
         u'2-7 Razz'            : u'2-7 Razz',
         u'Badugi'              : u'Badugi',
         u'2-7 Triple Draw'     : u'Triple Draw 2-7 Lowball',
         u'2-7 Single Draw'     : u'Single Draw 2-7 Lowball'}

# What these hands were played in: 'USD', 'EUR' or 'GBP'. Not known yet, and without it no hand is read:
# PokerStars' layout takes amounts without a currency for play money.
CURRENCY = None
SYMBOLS = {'USD': u'$', 'EUR': u'\u20ac', 'GBP': u'\xa3'}

NUM = u'[\\d,]+(?:\\.\\d+)?'
re_Header  = re.compile(u'^[\ufeff\\s]*PokerStars Hand #(?P<HID>\\d+): (?P<LIMIT>(?:No |Pot |)Limit) (?P<GAME>[^\\n]+?) - '
                        u'(?P<SB>' + NUM + u')/(?P<BB>' + NUM + u') - (?P<Y>\\d{4})-(?P<M>\\d\\d)-(?P<D>\\d\\d) (?P<TIME>\\d\\d:\\d\\d:\\d\\d) UTC[ \\t]*\\n')
re_Table   = re.compile(u"^(?P<TABLE>Table '.+' \\d+-max)(?: Seat #(?P<BUTTON>\\d+|\\?) is the button)?$")
re_Seat    = re.compile(u'^Seat (?P<SEAT>\\d+): (?P<PNAME>.+) \\((?P<CASH>' + NUM + u') in chips\\)$')
re_Net     = re.compile(u'^Seat (?P<SEAT>\\d+): (?P<PNAME>.+) \\(' + NUM + u'\\) (?P<NET>[+-]?' + NUM + u')$')
re_Rake    = re.compile(u'^Rake (?P<AMT>' + NUM + u')$')
re_Dealt   = re.compile(u'^Dealt to (?P<PNAME>.+) \\[(?P<CARDS>[^\\]]+)\\]$')
re_Mark    = re.compile(u'^\\*\\*\\* (?P<MARK>[^*]+) \\*\\*\\*(?P<BOARD>(?: \\[[^\\]]+\\])*)$')
re_Post    = re.compile(u'^: posts (?P<WHAT>ante|small blind|big blind) (?P<AMT>' + NUM + u')$')
re_Money   = re.compile(u'^ (?P<WHAT>calls|bets|raises to|brings in for) (?P<AMT>' + NUM + u')$')
re_Draws   = re.compile(u'^ draws (?P<COUNT>\\d+)$')
re_Shows   = re.compile(u'^ shows (?P<CARDS>\\[[^\\]X]+\\])$')
re_Wins    = re.compile(u'^ wins (?:pot )?\\((?P<AMT>' + NUM + u')\\)(?: from pot)?$')

STUD = {u'3RD STREET': u'3rd STREET', u'4TH STREET': u'4th STREET', u'5TH STREET': u'5th STREET',
        u'6TH STREET': u'6th STREET', u'7TH STREET': u'RIVER'}
DRAWS = (u'FIRST DRAW', u'SECOND DRAW', u'THIRD DRAW')


class NotUnderstood(Exception):
    pass


def number(text):
    return Decimal(text.replace(u',', u''))


def plain(amount):
    """Without the zeros at the end: 5000, 4.5"""
    text = u'%f' % amount
    return text.rstrip(u'0').rstrip(u'.')


def toStars(handText):
    """The hand in PokerStars' layout, or the text itself when it has another header."""
    m = re_Header.match(handText)
    if not m:
        return handText
    return Hand(m, handText[m.end():]).text()


class Hand(object):

    def __init__(self, header, body):
        self.header = header
        if CURRENCY not in SYMBOLS:
            raise NotUnderstood(u'the currency is not known')
        if header.group('GAME') not in GAMES:
            raise NotUnderstood(u'game %s' % header.group('GAME'))
        self.lines = [line.rstrip() for line in body.split(u'\n') if line.strip()]
        self.seats, self.posts, self.play, self.shows, self.collected = [], [], [], [], []
        self.stack, self.paid, self.won, self.street = {}, {}, {}, {}
        self.down, self.up = {}, {}
        self.marked, self.stud, self.board, self.rake = False, False, u'', None

    def text(self):
        table = re_Table.match(self.lines[0]) if self.lines else None
        if not table:
            raise NotUnderstood(u'no table')
        body, net = self.lines[1:], []
        if u'*** SUMMARY ***' not in body:
            raise NotUnderstood(u'no summary')
        at = body.index(u'*** SUMMARY ***')
        for line in body[:at]:
            self.line(line)
        self.endStreet()
        for line in body[at + 1:]:
            m = re_Net.match(line)
            if m:
                net.append((m.group('PNAME'), number(m.group('NET').lstrip(u'+'))))
            elif re_Rake.match(line):
                self.rake = number(re_Rake.match(line).group('AMT'))
            else:
                self.wins(line)
        self.check(net)
        pot, rake = sum(self.paid.values()), sum(self.paid.values()) - sum(self.won.values())
        h = self.header
        out = [u'PokerStars Hand #%s: %s %s (%s%s/%s%s %s) - %s/%s/%s %s UTC' % (h.group('HID'), GAMES[h.group('GAME')], h.group('LIMIT'),
                   SYMBOLS[CURRENCY], plain(number(h.group('SB'))), SYMBOLS[CURRENCY], plain(number(h.group('BB'))), CURRENCY,
                   h.group('Y'), h.group('M'), h.group('D'), h.group('TIME')),
               table.group('TABLE')]
        if table.group('BUTTON') not in (None, u'?'):
            out[-1] += u' Seat #%s is the button' % table.group('BUTTON')
        out += self.seats + self.posts + self.play
        if self.shows:
            out += [u'*** SHOW DOWN ***'] + self.shows
        out += self.collected + [u'*** SUMMARY ***', u'Total pot %s | Rake %s' % (plain(pot), plain(rake))]
        if self.board:
            out.append(u'Board [%s]' % self.board)
        return u'\n'.join(out) + u'\n'

    def check(self, net):
        """What was read has to give what the summary says each player won or lost."""
        if not self.won or sorted(p for p, amount in net) != sorted(self.stack):
            raise NotUnderstood(u'the summary is not complete')
        for pname, amount in net:
            if self.won.get(pname, 0) - self.paid[pname] != amount:
                raise NotUnderstood(u'the summary has another result')
        if sum(self.paid.values()) - sum(self.won.values()) != (self.rake or 0):
            raise NotUnderstood(u'the summary has another rake')

    def split(self, line):
        """(player, the rest of the line)"""
        for pname in sorted(self.stack, key=len, reverse=True):
            if line.startswith((pname + u' ', pname + u': ')):
                return pname, line[len(pname):]
        raise NotUnderstood(u'line %s' % line)

    def line(self, line):
        for pattern, read in ((re_Seat, self.seat), (re_Mark, self.mark), (re_Dealt, self.dealt)):
            m = pattern.match(line)
            if m:
                return read(m)
        pname, rest = self.split(line)
        for pattern, read in ((re_Post, self.post), (re_Money, self.money), (re_Draws, self.draws), (re_Shows, self.showed)):
            m = pattern.match(rest)
            if m:
                return read(pname, m)
        if rest not in (u' folds', u' checks', u' stands pat'):
            raise NotUnderstood(u'line PLAYER%s' % rest)
        self.play.append(u'%s:%s' % (pname, rest))

    def seat(self, m):
        pname = m.group('PNAME')
        if pname in self.stack:
            raise NotUnderstood(u'two seats with the same name')
        self.stack[pname], self.paid[pname] = number(m.group('CASH')), Decimal(0)
        self.seats.append(u'Seat %s: %s (%s in chips)' % (m.group('SEAT'), pname, plain(self.stack[pname])))

    def mark(self, m):
        mark = m.group('MARK')
        if mark == u'PRE-DRAW':
            self.start(u'DEALING HANDS')
        elif mark == u'HOLE CARDS':
            self.start(mark)
        elif mark == u'3RD STREET':
            self.stud = True
            self.start(STUD[mark])
        elif re.match(u'\\d(ND|RD|TH) BETTING ROUND$', mark):
            pass                               # the betting after a draw
        elif mark in STUD or mark in DRAWS or mark in (u'FLOP', u'TURN', u'RIVER'):
            self.endStreet()
            if mark == u'FIRST DRAW' and self.header.group('GAME') == u'2-7 Single Draw':
                mark = u'DRAW'
            self.play.append(u'*** %s ***%s' % (STUD.get(mark, mark), m.group('BOARD')))
            if m.group('BOARD'):
                self.board = re.sub(u'[\\[\\]]', u'', m.group('BOARD')).strip()
        else:
            raise NotUnderstood(u'line %s' % m.group(0))

    def start(self, mark):
        """Where the cards are dealt. Blinds of draw games come after it, PokerStars has them before."""
        if self.marked:
            raise NotUnderstood(u'dealt twice')
        self.marked = True
        self.play.append(u'*** %s ***' % mark)

    def dealt(self, m):
        pname, cards = m.group('PNAME'), m.group('CARDS').split(u' ')
        if pname not in self.stack:
            raise NotUnderstood(u'cards for somebody who has no seat')
        if not self.marked:
            self.start(u'HOLE CARDS')
        known = [c for c in cards if c != u'X']
        if self.stud:
            before = self.up.get(pname, [])
            self.up[pname] = before + known
            if before and known:
                self.play.append(u'Dealt to %s [%s] [%s]' % (pname, u' '.join(before), u' '.join(known)))
            elif known:
                self.play.append(u'Dealt to %s [%s]' % (pname, u' '.join(known)))
        elif pname in self.down:
            raise NotUnderstood(u'cards dealt again')
        else:
            self.down[pname] = cards
            if len(known) == len(cards):
                self.play.append(u'Dealt to %s [%s]' % (pname, u' '.join(cards)))
            elif known:
                raise NotUnderstood(u'some of the cards of a hand')

    def pay(self, pname, amount):
        left = self.stack[pname] - self.paid[pname]
        if amount <= 0 or amount > left:
            raise NotUnderstood(u'a bet of more than the player has')
        self.paid[pname] += amount
        return u' and is all-in' if amount == left else u''

    def post(self, pname, m):
        what, amount = m.group('WHAT'), number(m.group('AMT'))
        allin = self.pay(pname, amount)
        if what == u'ante':
            what = u'the ante'
        else:
            self.street[pname] = self.street.get(pname, 0) + amount
        self.posts.append(u'%s: posts %s %s%s' % (pname, what, plain(amount), allin))

    def money(self, pname, m):
        what, to = m.group('WHAT'), number(m.group('AMT'))
        before, top = self.street.get(pname, Decimal(0)), max(list(self.street.values()) + [Decimal(0)])
        allin = self.pay(pname, to - before)
        self.street[pname] = to
        if what == u'calls':
            if to > top or (to < top and not allin):
                raise NotUnderstood(u'a call of another amount than the bet')
            text = u'calls %s' % plain(to - before)
        elif what == u'brings in for':
            text = u'brings in for %s' % plain(to)
        elif to <= top:
            raise NotUnderstood(u'a raise to less than the bet')
        elif top:
            text = u'raises %s to %s' % (plain(to - top), plain(to))
        else:
            text = u'bets %s' % plain(to)
        self.play.append(u'%s: %s%s' % (pname, text, allin))

    def draws(self, pname, m):
        count = int(m.group('COUNT'))
        self.play.append(u'%s: %s' % (pname, u'discards %d card%s' % (count, u's' if count > 1 else u'') if count else u'stands pat'))

    def showed(self, pname, m):
        self.shows.append(u'%s: shows %s' % (pname, m.group('CARDS')))

    def endStreet(self):
        """Gives back the part of a bet nobody called."""
        bets = sorted(self.street.values())
        if bets:
            extra = bets[-1] - (bets[-2] if len(bets) > 1 else 0)
            if extra:
                pname = [p for p in self.street if self.street[p] == bets[-1]][0]
                self.paid[pname] -= extra
                self.play.append(u'Uncalled bet (%s) returned to %s' % (plain(extra), pname))
        self.street = {}

    def wins(self, line):
        pname, rest = self.split(line)
        m = re_Wins.match(rest)
        if not m:
            raise NotUnderstood(u'line PLAYER%s' % rest)
        self.won[pname] = self.won.get(pname, 0) + number(m.group('AMT'))
        self.collected.append(u'%s collected %s from pot' % (pname, plain(number(m.group('AMT')))))
