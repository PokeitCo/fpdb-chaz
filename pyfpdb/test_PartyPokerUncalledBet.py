#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""PartyPoker showdowns with an uncalled bet: part of the win until 2025, not listed since."""

from decimal import Decimal

import Configuration
import PartyPokerToFpdb

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0

HAND = u"""***** Hand History for Game 24800000001 *****
€200 EUR PL Omaha - Saturday, January 11, 02:13:39 CET 2025
Table Anytown (Real Money)
Seat 6 is the button
Total number of players : 4/6
Seat 2: Player2 ( €31.34 EUR )
Seat 1: Player1 ( €200 EUR )
Seat 6: Player6 ( €298.44 EUR )
Seat 4: Player4 ( €202.33 EUR )
Player1 posts small blind [€1 EUR].
Player2 posts big blind [€2 EUR].
** Dealing down cards **
Dealt to Player6 [  9h Ac 2c Js ]
Player4 calls [€2 EUR]
Player6 calls [€2 EUR]
Player1 calls [€1 EUR]
Player2 raises [€5 EUR]
Player4 calls [€5 EUR]
Player6 calls [€5 EUR]
Player1 calls [€5 EUR]
** Dealing Flop ** [ Qd, 7d, 8s ]
Player1 checks
Player2 bets [€17.42 EUR]
Player4 calls [€17.42 EUR]
Player6 folds
Player1 raises [€95.82 EUR]
Player2 is all-In  [€6.92 EUR]
Player4 folds
** Dealing Turn ** [ Tc ]
** Dealing River ** [ 4s ]
Player1 shows [ Jd, Qh, Ks, 8d ]two pairs.
Player2 shows [ Ah, 3d, Ad, 4c ]one pair.
%s
"""


def read(wins):
    hhc = PartyPokerToFpdb.PartyPoker(config, in_path='x.txt', autostart=False, sitename='PartyPoker')
    hhc.setFileType('', 'utf8')
    return hhc.processHand(HAND % wins)


def check(hand):
    assert hand.collectees == {'Player1': Decimal('91.10')}
    assert (hand.totalpot, hand.rake) == (Decimal('94.10'), Decimal('3.00'))


def test_uncalled_bet_not_listed():
    check(read(u'Player1 wins €91.10 EUR from the main pot with two pairs'))


def test_uncalled_bet_as_a_side_pot():
    check(read(u'Player1 wins €71.48 EUR from the side pot 1 with two pairs\nPlayer1 wins €91.10 EUR from the main pot with two pairs'))


def test_uncalled_bet_in_one_amount():
    check(read(u'Player1 wins €162.58 EUR from the main pot with two pairs'))
