#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""Older WinningPoker hands: the summary also names the player who had the seat before."""

from decimal import Decimal

import Configuration
from Exceptions import FpdbParseError
import WinningToFpdb

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0

HAND = u"""Game started at: 2018/9/2 18:29:42
Game ID: 1258000001 350/700 $250 GTD, Table 2 (Hold'em)
Seat 1 is the button
Seat 1: Hero (43400).
Seat 2: Player2 (22550).
Seat 3: Player3 (70237).
Player Player2 has small blind (350)
Player Player3 has big blind (700)
Player Hero received card: [2h]
Player Hero received card: [7c]
Player Player2 received a card.
Player Player2 received a card.
Player Player3 received a card.
Player Player3 received a card.
Player Hero folds
Player Player2 allin (22200)
Player Player3 calls (21850)
*** FLOP ***: [4s 4d Ks]
*** TURN ***: [4s 4d Ks] [10c]
*** RIVER ***: [4s 4d Ks 10c] [2d]
------ Summary ------
Pot: 45100
Board: [4s 4d Ks 10c 2d]
Player Hero does not show cards. Bets: 0. Collects: 0. Loses: 0.
Player Player2 shows: Two pairs. 10s and 4s [10h 9d]. Bets: 22550. Collects: 0. Loses: 22550.
*Player Player3 shows: Two pairs. Ks and 4s [Kc As]. Bets: 22550. Collects: 45100. Wins: 22550.
Player Player9 shows: Two pairs. Ks and 4s [Kc As]. Bets: 0. Collects: 0. Loses: 0.
Game ended at: 2018/9/2 18:30:45
"""


def read(text):
    hhc = WinningToFpdb.Winning(config, in_path='HH20180902 T8900001-G57100001.txt', autostart=False, sitename='WinningPoker')
    hhc.setFileType('', 'utf8')
    return hhc.processHand(text)


def test_cards_of_a_player_without_a_seat():
    hand = read(HAND)
    assert [p[1] for p in hand.players] == ['Hero', 'Player2', 'Player3']
    assert dict(hand.collectees) == {'Player3': Decimal('45100')}
    assert hand.join_holecards('Player3', asList=True)[:2] == ['Kc', 'As']
    assert hand.join_holecards('Player2', asList=True)[:2] == ['Th', '9d']
    assert 'Player9' not in hand.shown


def refused(old, new):
    assert HAND.count(old) == 1
    try:
        read(HAND.replace(old, new))
    except FpdbParseError:
        return True
    return False


def test_a_player_without_a_seat_is_not_left_out_when_it_could_matter():
    # a loser's name that differs from the seat's
    assert refused('Player Player2 shows', 'Player Player22 shows')
    # the seated player's own line is missing
    assert refused("Player Player2 shows: Two pairs. 10s and 4s [10h 9d]. Bets: 22550. Collects: 0. Loses: 22550.",
                   "Player Player8 shows: Two pairs. 10s and 4s [10h 9d]. Bets: 0. Collects: 0. Loses: 0.")
    # money, or cards that nobody at the table has
    assert refused('[Kc As]. Bets: 0. Collects: 0. Loses: 0.', '[Kc As]. Bets: 700. Collects: 0. Loses: 700.')
    assert refused('[Kc As]. Bets: 0. Collects: 0. Loses: 0.', '[Qc Js]. Bets: 0. Collects: 0. Loses: 0.')


def test_the_rest_reads_as_before():
    hand = read('\n'.join(l for l in HAND.split('\n') if 'Player9' not in l))
    assert hand.join_holecards('Player3', asList=True)[:2] == ['Kc', 'As']
    assert (hand.totalpot, hand.rake) == (Decimal('45100'), Decimal('0'))
