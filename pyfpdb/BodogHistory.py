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

"""Bodog's hands from around 2010, with the players' names: 'Bodog History for Hand #1938607421'.

Bodog is Bovada now, and its own later files (BovadaToFpdb) have no names. This text is close to PokerStars' layout:

- 'goes all in $127.00' is what the player adds, whether that is a bet, a call or a raise.
- 'uncalled return $2.00' comes at the end, and the cards at the showdown can be told twice.
- There is no rake: it is what went into the pot and nobody won.
- The number of the button's seat can be missing.
- 'posts the big blind $3.00 + dead small blind $1.00' is $3.00 in all.

toStars() rewrites such a hand in PokerStars' layout. It raises NotUnderstood for a line it doesn't know.
"""

import re
from decimal_wrapper import Decimal

IDENTIFY = u'Bodog\\sHistory\\sfor\\sHand\\s\\#\\d+'

MAX_RAKE = Decimal('0.1')      # of the pot. With more missing than that, a winner is
AMT = u'\\$(?P<AMT>[\\d,]+(?:\\.\\d+)?)'
re_Header  = re.compile(u"^[\ufeff\\s-]*Bodog History for Hand #(?P<HID>\\d+)[ \\t]*\\n"
                        u"(?P<GAME>(?:Hold'em|Omaha|Omaha Hi/Lo)(?: No| Pot)? Limit) \\((?P<SB>\\$[\\d,.]+)/(?P<BB>\\$[\\d,.]+)\\) - "
                        u"(?P<Y>\\d{4})-(?P<M>\\d\\d)-(?P<D>\\d\\d) (?P<TIME>\\d\\d:\\d\\d:\\d\\d)[ \\t]*\\n"
                        u"Table '(?P<TABLE>.+)' (?P<MAX>\\d+)-max Seat #(?P<BUTTON>\\d*) is the button[ \\t]*\\n")
re_Seat    = re.compile(u'^Seat (?P<SEAT>\\d+): (?P<PNAME>.+) \\(' + AMT + u'\\)$')
re_Street  = re.compile(u'^--- DEALING (?P<STREET>POCKETS|FLOP|TURN|RIVER)(?: \\[(?P<CARDS>[^\\]]+)\\])?$')
re_Dealt   = re.compile(u'^ is dealt \\[(?P<CARDS>[^\\]]+)\\]$')
re_Post    = re.compile(u'^: posts the (?P<WHAT>small blind|big blind) ' + AMT + u'$')
re_Dead    = re.compile(u'^: posts the big blind ' + AMT + u' \\+ dead small blind \\$(?P<DEAD>[\\d,]+(?:\\.\\d+)?)$')
re_Money   = re.compile(u'^: (?P<WHAT>calls|bets|goes all in|raises \\$[\\d,.]+ to) ' + AMT + u'$')
re_Back    = re.compile(u'^: uncalled return ' + AMT + u'$')
re_Shows   = re.compile(u'^: shows \\[(?P<CARDS>[^\\]]+)\\]$')
re_Wins    = re.compile(u'^: wins (?P<POT>(?:main|side) pot(?: \\d+)?) ?\\(' + AMT + u'\\)$')
re_Card    = re.compile(u'^[2-9TJQKA][cdhs]$')
BOARD      = {u'FLOP': 3, u'TURN': 1, u'RIVER': 1}


class NotUnderstood(Exception):
    pass


def isHistory(handText):
    return re.search(IDENTIFY, handText) is not None


def toStars(handText):
    """The hand in PokerStars' layout, or the text itself when it has another header."""
    if not isHistory(handText):
        return handText
    m = re_Header.match(handText)
    if not m:
        raise NotUnderstood(u'the header')
    return Hand(m, handText[m.end():]).text()


def amount(m):
    return Decimal(m.group('AMT').replace(u',', u''))


def dollars(value):
    return u'$%.2f' % value


def cards(m):
    found = re.split(u'[ ,]+', m.group('CARDS').strip())
    if [c for c in found if not re_Card.match(c)]:
        raise NotUnderstood(u'cards %s' % m.group('CARDS'))
    return found


class Hand(object):

    def __init__(self, header, body):
        self.header = header
        self.lines  = [line.rstrip() for line in body.split(u'\n') if line.strip(u' \t\r-')]
        self.seats  = {}         # player: number
        self.stack, self.paid, self.street = {}, {}, {}
        self.board, self.hero, self.small = [], None, None
        self.posts, self.play, self.shows, self.won = [], [], [], []

    def text(self):
        h, out = self.header, []
        for line in self.lines:
            self.line(line)
        pot = sum(self.paid.values())
        rake = pot - sum(value for (pname, name, value) in self.won)
        if not self.won or rake < 0 or rake > pot * MAX_RAKE:
            raise NotUnderstood(u'the pot does not add up')
        button = h.group('BUTTON')
        if not button and len(self.seats) == 2 and self.small:
            button = self.seats[self.small]      # with two players the button has the small blind
        out.append(u'IgnitionCasino Hand #%s:  %s (%s/%s USD) - %s/%s/%s %s ET' % h.group('HID', 'GAME', 'SB', 'BB', 'Y', 'M', 'D', 'TIME'))
        out.append(u"Table '%s' %s-max" % h.group('TABLE', 'MAX') + (u' Seat #%s is the button' % button if button else u''))
        out += [u'Seat %s: %s (%s in chips)' % (self.seats[p], p, dollars(self.start[p])) for p in sorted(self.seats, key=lambda p: int(self.seats[p]))]
        out += self.posts + self.play
        if self.shows:
            out += [u'*** SHOW DOWN ***'] + self.shows
        out += [u'%s collected %s from %s' % (pname, dollars(value), name) for (pname, name, value) in self.won]
        out += [u'*** SUMMARY ***', u'Total pot %s | Rake %s' % (dollars(pot), dollars(rake))]
        if self.board:
            out.append(u'Board [%s]' % u' '.join(self.board))
        return u'\n'.join(out) + u'\n'

    def line(self, line):
        if line == u'NEW HAND':
            self.start = dict(self.stack)
            return
        if line == u'Hand %s:' % self.header.group('HID'):
            return
        m = re_Seat.match(line)
        if m and not self.posts:
            return self.seat(m)
        m = re_Street.match(line)
        if m:
            return self.deal(m)
        for pname in sorted(self.seats, key=len, reverse=True):
            if line.startswith((pname + u': ', pname + u' is dealt ')):
                return self.player(pname, line[len(pname):])
        if not line.endswith(u': has left the table'):        # somebody who isn't in the hand
            raise NotUnderstood(u'line %s' % line)

    def seat(self, m):
        pname = m.group('PNAME')
        if pname in self.seats or m.group('SEAT') in self.seats.values():
            raise NotUnderstood(u'two players with the same name or seat')
        self.seats[pname], self.stack[pname], self.paid[pname] = m.group('SEAT'), amount(m), Decimal(0)

    def deal(self, m):
        street = m.group('STREET')
        if street == u'POCKETS':
            self.play.append(u'*** HOLE CARDS ***')
            return
        new = cards(m) if m.group('CARDS') else []
        if len(new) != BOARD[street] or len(self.board) != {u'FLOP': 0, u'TURN': 3, u'RIVER': 4}[street]:
            raise NotUnderstood(u'the cards of the %s' % street)
        self.play.append(u' '.join([u'*** %s ***' % street] + [u'[%s]' % u' '.join(c) for c in (self.board, new) if c]))
        self.board, self.street = self.board + new, {}

    def player(self, pname, rest):
        for (pattern, read) in ((re_Dealt, self.dealt), (re_Post, self.post), (re_Dead, self.dead), (re_Money, self.money), (re_Back, self.back),
                                (re_Shows, self.showed), (re_Wins, self.wins)):
            m = pattern.match(rest)
            if m:
                return read(pname, m)
        if rest in (u': folds', u': checks'):
            self.play.append(pname + rest)
        elif rest not in (u': mucks', u': has left the table'):
            raise NotUnderstood(u'line PLAYER%s' % rest)

    def dealt(self, pname, m):
        if self.hero:
            raise NotUnderstood(u'cards for a second player')
        self.hero = pname
        self.play.append(u'Dealt to %s [%s]' % (pname, u' '.join(cards(m))))

    def pay(self, pname, value):
        """Whether that is all the player has"""
        if value <= 0 or value > self.stack[pname]:
            raise NotUnderstood(u'a bet of more than the player has')
        self.stack[pname] -= value
        self.paid[pname]  += value
        self.street[pname] = self.street.get(pname, Decimal(0)) + value
        return u' and is all-in' if not self.stack[pname] else u''

    def post(self, pname, m):
        if self.play:
            raise NotUnderstood(u'a blind after the cards')
        if m.group('WHAT') == u'small blind':
            self.small = pname
        self.posts.append(u'%s: posts %s %s%s' % (pname, m.group('WHAT'), dollars(amount(m)), self.pay(pname, amount(m))))

    def dead(self, pname, m):
        """'posts the big blind $3.00 + dead small blind $1.00' is $3.00 in all, and $2.00 of it counts as a bet"""
        if self.play:
            raise NotUnderstood(u'a blind after the cards')
        value, dead = amount(m), Decimal(m.group('DEAD').replace(u',', u''))
        blinds = [paid for (name, paid) in self.street.items() if name != self.small]
        if value - dead not in blinds or self.paid.get(self.small) != dead:
            raise NotUnderstood(u'a dead small blind of %s with %s' % (dead, value))
        self.posts.append(u'%s: posts small & big blinds %s%s' % (pname, dollars(value), self.pay(pname, value)))
        self.street[pname] -= dead

    def money(self, pname, m):
        what, value = m.group('WHAT'), amount(m)
        top = max(self.street.values() + [Decimal(0)])
        if what.startswith(u'raises'):
            value -= self.street.get(pname, Decimal(0))        # the text has what it comes to
        allin = self.pay(pname, value)
        to = self.street[pname]
        if what in (u'calls', u'goes all in') and top and (to == top or (to < top and allin)):
            text = u'calls %s' % dollars(value)
        elif what in (u'bets', u'goes all in') and not top:
            text = u'bets %s' % dollars(value)
        elif (what.startswith(u'raises') or what == u'goes all in') and top and to > top:
            text = u'raises %s to %s' % (dollars(to - top), dollars(to))
        else:
            raise NotUnderstood(u'%s of %s to %s after %s' % (what, value, to, top))
        if what == u'goes all in' and not allin:
            raise NotUnderstood(u'all in for less than the player has')
        self.play.append(u'%s: %s%s' % (pname, text, allin))

    def back(self, pname, m):
        others = [bet for (name, bet) in self.street.items() if name != pname]
        if self.street.get(pname, 0) - max(others + [Decimal(0)]) != amount(m):
            raise NotUnderstood(u'an uncalled bet of %s' % amount(m))
        self.paid[pname] -= amount(m)
        self.street[pname] -= amount(m)
        self.play.append(u'Uncalled bet (%s) returned to %s' % (dollars(amount(m)), pname))

    def showed(self, pname, m):
        line = u'%s: shows [%s]' % (pname, u' '.join(cards(m)))
        if line not in self.shows:
            self.shows.append(line)

    def wins(self, pname, m):
        self.won.append((pname, m.group('POT'), amount(m)))
