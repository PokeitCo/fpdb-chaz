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

"""The XML the WinningPoker client saved before mid 2019, one hand in a file:
<hh:game_list xmlns:hh="http://www.dobrosoft.com/HandHistory/"><game start_time=...>...</game></hh:game_list>

- 'money' of a call, a bet and a raise is what the player adds, also for a raise.
- The betting before the flop is in the round 'Ante', and the flop is 'ThirdStreet'.
- start_time has no time zone. It is the player's own time, as in the text files of the same client.
- 'AllIn' is a bet, a call or a raise. The amounts tell which.
- Tables without a bad beat jackpot have no 'bbj' in the summary.
- The summary has what everybody bet and collected. The hand is only read when that adds up to the same.

toText() rewrites such a hand in WinningPoker's later text layout. It raises NotUnderstood for what it doesn't know.
"""

import re
import xml.etree.ElementTree as ElementTree
from decimal_wrapper import Decimal

re_Game     = re.compile(r'<game\s.*?</game>', re.DOTALL)
re_Name     = re.compile(r"^(?P<TABLE>.+?)\s*\((?P<GAME>[^()]+)\)$")
re_Start    = re.compile(r'^(\d{4})-(\d\d)-(\d\d)T(\d\d:\d\d:\d\d)$')

GAMES   = {(u'Holdem', u"Hold'em"): u'Holdem'}
STREETS = {u'ThirdStreet': (u'FLOP', 3), u'FourthStreet': (u'TURN', 1), u'FifthStreet': (u'RIVER', 1)}
RANKS   = {u'Deuce': u'2', u'Trey': u'3', u'Four': u'4', u'Five': u'5', u'Six': u'6', u'Seven': u'7', u'Eight': u'8',
           u'Nine': u'9', u'Ten': u'T', u'Jack': u'J', u'Queen': u'Q', u'King': u'K', u'Ace': u'A'}
SUITS   = {u'Club': u'c', u'Diamond': u'd', u'Heart': u'h', u'Spade': u's'}
BLINDS  = {u'SmallBlind': u'small blind', u'BigBlind': u'big blind'}


class NotUnderstood(Exception):
    pass


def isXml(handText):
    return u'<dealid>' in handText


def toText(handText):
    m = re_Game.search(handText)
    if not m:
        raise NotUnderstood(u'the hand is cut off')
    try:
        game = ElementTree.fromstring(m.group().encode('utf8'))
    except ElementTree.ParseError as e:
        raise NotUnderstood(u'%s' % e)
    try:
        return Hand(game).text()
    except (TypeError, AttributeError, KeyError, ValueError, ArithmeticError) as e:
        # Something isn't where it always was. Any other error would stop the import of the whole file
        raise NotUnderstood(u'%s %s' % (type(e).__name__, e))


def money(element, name='money'):
    return Decimal(element.get(name))


def dollars(amount):
    return u'$%.2f' % amount


def cards(element):
    """[] when nobody saw them"""
    found = [(c.get('sign'), c.get('color')) for c in (element.findall('card') if element is not None else [])]
    if set(found) == set([('s_none', 'c_none')]):
        return []
    if [c for c in found if c[0] not in RANKS or c[1] not in SUITS]:
        raise NotUnderstood(u'cards %s' % found)
    return [RANKS[sign] + SUITS[color] for (sign, color) in found]


class Hand(object):

    def __init__(self, game):
        self.game  = game
        self.info  = dict((e.tag, (e.text or u'').strip()) for e in game.find('table_info'))
        self.seat  = {}        # player: the number of the seat
        self.stack = {}        # player: what is left
        self.bet   = {}        # player: what went into the pot
        self.street = {}       # player: what went in on this street
        self.folded, self.hero, self.dealt = set(), None, set()
        self.board = []
        self.blinds, self.play = [], []

    def text(self):
        start = re_Start.match(self.game.get('start_time') or u'')
        name  = re_Name.match(self.info['name'])
        kind  = GAMES.get((self.info['game_type'], name.group('GAME'))) if name else None
        if not start or not kind or set(self.info) != set(['dealid', 'dealer', 'lobet', 'hibet', 'name', 'game_type', 'seats_count']):
            raise NotUnderstood(u'game %s' % self.info)
        if re.match(r'PM\s', self.info['name']) or u', Table ' in self.info['name']:
            raise NotUnderstood(u'play money or a tournament: %s' % self.info['name'])

        seats = []
        for seat in self.game.find('seat_list'):
            player = seat.get('player')
            if player in self.stack:
                raise NotUnderstood(u'two seats with the same name')
            self.stack[player], self.bet[player] = money(seat), Decimal(0)
            self.seat[player] = seat.get('number')
            seats.append(u'Seat %s: %s (%s)' % (self.seat[player], player, dollars(self.stack[player])))
        for number, betround in enumerate(self.game.find('betround_list')):
            self.round(number, betround)
        collected, showed, total, rake, fee = self.summary()

        sb, bb = Decimal(self.info['lobet']), Decimal(self.info['hibet'])
        out = [u'Hand #%s - %s(No Limit) - %s/%s - %s/%s/%s %s' % ((self.info['dealid'], kind, dollars(sb), dollars(bb)) + start.groups()),
               u'%s %s-max Seat #%s is the button' % (name.group('TABLE'), self.info['seats_count'], self.info['dealer'])]
        out += seats + self.blinds + [u'*** HOLE CARDS ***'] + self.play
        out += [u'%s collected %s from main pot' % (player, dollars(amount)) for (player, amount) in collected]
        out += [u'*** SUMMARY ***', u'Total pot %s | Rake %s | JP Fee %s' % (dollars(total), dollars(rake), dollars(fee))]
        if self.board:
            out.append(u'Board [%s]' % u' '.join(self.board))
        return u'\n'.join(out + showed) + u'\n'

    def round(self, number, betround):
        state = betround.get('game_state')
        if (state == u'FirstTurn') != (number == 0) or (state == u'Ante') != (number == 1):
            raise NotUnderstood(u'round %s in place %d' % (state, number))
        if state in STREETS:
            self.street = {}
        elif state not in (u'FirstTurn', u'Ante', u'ShowMuckRound'):
            raise NotUnderstood(u'round %s' % state)
        for line in betround:
            if line.tag == 'player_action':
                self.action(state, line)
            elif line.tag == 'uncalled_bet':
                self.uncalled(line)
            elif line.tag == 'player_cards_deal' and state == u'Ante':
                self.dealHand(line)
            elif line.tag == 'pot_cards_deal' and state in STREETS:
                self.dealBoard(state, line)
            else:
                raise NotUnderstood(u'%s in round %s' % (line.tag, state))

    def dealHand(self, line):
        player, new = line.get('player'), cards(line.find('new_cards'))
        if player not in self.stack or player in self.dealt or (new and self.hero):
            raise NotUnderstood(u'cards for %s' % player)
        self.dealt.add(player)
        if new:
            self.hero = player
            self.play.append(u'Dealt to %s [%s]' % (player, u' '.join(new)))

    def dealBoard(self, state, line):
        street, count = STREETS[state]
        old, new = cards(line.find('old_cards')), cards(line.find('new_cards'))
        if len(new) != count or old != self.board or len(old) != {u'FLOP': 0, u'TURN': 3, u'RIVER': 4}[street]:
            raise NotUnderstood(u'the cards of the %s' % street)
        self.play.append(u' '.join([u'*** %s ***' % street] + [u'[%s]' % u' '.join(c) for c in (old, new) if c]))
        self.board = old + new

    def action(self, state, line):
        player, what, amount = line.get('player'), line.get('action'), money(line)
        if player not in self.stack:
            raise NotUnderstood(u'%s by somebody without a seat' % what)
        if what in (u'TimedOut', u'MuckCards') and not amount:
            return                             # what the player does after the time is up has its own line
        if state == u'ShowMuckRound':
            raise NotUnderstood(u'%s in round %s' % (what, state))
        if state == u'FirstTurn':
            if what not in BLINDS or amount != Decimal(self.info[{u'SmallBlind': 'lobet', u'BigBlind': 'hibet'}[what]]):
                raise NotUnderstood(u'%s of %s before the cards' % (what, amount))
            self.pay(player, amount)
            self.blinds.append(u'%s posts the %s %s' % (player, BLINDS[what], dollars(amount)))
            return
        if what in (u'Fold', u'Check') and not amount:
            if what == u'Fold':
                self.folded.add(player)
            self.play.append(u'%s %ss' % (player, what.lower()))
            return
        top = max(self.street.values() + [Decimal(0)])
        self.pay(player, amount)
        to, allin = self.street[player], u' and is all-in' if not self.stack[player] else u''
        if what == u'AllIn' and allin:
            what = u'Bet' if not top else u'Raise' if to > top else u'Call'
        if what == u'Call' and (to == top or (to < top and allin)):
            text = u'calls %s' % dollars(amount)
        elif what == u'Bet' and not top:
            text = u'bets %s' % dollars(amount)
        elif what == u'Raise' and top and to > top:
            text = u'raises %s to %s' % (dollars(to - top), dollars(to))
        else:
            raise NotUnderstood(u'%s of %s to %s after %s' % (what, amount, to, top))
        self.play.append(u'%s %s%s' % (player, text, allin))

    def pay(self, player, amount):
        if amount <= 0 or amount > self.stack[player]:
            raise NotUnderstood(u'a bet of more than the player has')
        self.stack[player] -= amount
        self.bet[player] += amount
        self.street[player] = self.street.get(player, Decimal(0)) + amount

    def uncalled(self, line):
        player, amount = line.get('player'), money(line)
        others = [bet for (name, bet) in self.street.items() if name != player]
        if player not in self.street or amount != self.street[player] - max(others + [Decimal(0)]):
            raise NotUnderstood(u'an uncalled bet of %s' % amount)
        self.bet[player] -= amount
        self.play.append(u'Uncalled bet (%s) returned to %s' % (dollars(amount), player))

    def summary(self):
        summary = self.game.find('summary')
        pot, players = summary.find('pot_summary'), summary.find('player_summary_list')
        rake, fee, seen, collected, showed = money(pot, 'rake'), Decimal(pot.get('bbj', '0')), [], [], []
        showdown = len(self.dealt - self.folded) > 1
        for line in players:
            player = line.get('player')
            seen.append(player)
            if self.bet.get(player) != money(line, 'bet'):
                raise NotUnderstood(u'the summary has another bet')
            if money(line, 'collect'):
                collected.append((player, money(line, 'collect')))
            shown = cards(line.find('player_cards'))
            if shown and showdown and player not in self.folded:
                showed.append(u'Seat %s: %s %s [%s]' % (self.seat[player], player, u'mucked' if line.get('muck') == '1' else u'showed', u' '.join(shown)))
        total = sum(self.bet.values())
        if (sorted(seen) != sorted(self.stack) or not collected or cards(summary.find('board_cards_summary')) != self.board
                or sum(c[1] for c in collected) != money(pot) or total != money(pot) + rake + fee):
            raise NotUnderstood(u'the summary does not add up')
        return collected, showed, total, rake, fee
