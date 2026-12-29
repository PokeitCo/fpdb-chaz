#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""Betfair: blinds posted by players who come back to the table. Made-up hands."""

import Configuration
from decimal import Decimal
from Exceptions import FpdbParseError
from BetfairToFpdb import Betfair

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0

HEAD = u"""***** Betfair Poker Hand History for Game 100000001 *****
NL $0.10/$0.20 Texas Hold'em - Sunday, October 04, 12:00:00 GMT 2009
Table Example 1 6-max (Real Money)
Seat 4 is the button
Total number of active players : 5
Seat 1: Player1 ( $20 )
Seat 3: Player3 ( $20 )
Seat 4: Hero ( $20 )
Seat 5: Player5 ( $20 )
Seat 6: Player6 ( $20 )
"""

DEAD = HEAD + u"""Player5 posts small blind [$0.10]
Player6 posts big blind [$0.20]
Player3 posts big blind + dead [$0.30]
** Dealing down cards **
Dealt to Hero [ 2c, 4s ]
Player1 folds
Player3 checks
Hero folds
Player5 calls [$0.10]
Player6 raises to [$0.90]
Player3 folds
Player5 folds
Returning uncalled bet [$0.70] to Player6
** Hand Conclusion **
Player6 wins $0.70 from main pot
************  Game 100000001 ends  ************
"""

SECOND = HEAD + u"""Player5 posts small blind [$0.10]
Player3 posts small blind [$0.10]
Player6 posts big blind [$0.20]
** Dealing down cards **
Dealt to Hero [ 6h, Kd ]
Player1 calls [$0.20]
Player3 calls [$0.20]
Hero folds
Player5 folds
Player6 checks
** Dealing Flop ** [ 5d, Jd, 8c ]
Player6 checks
Player1 bets [$0.60]
Player3 folds
Player6 folds
Returning uncalled bet [$0.60] to Player1
** Hand Conclusion **
Player1 wins $0.76 from main pot
************  Game 100000001 ends  ************
"""


def read(text):
    hhc = Betfair(config, in_path='x.txt', autostart=False, sitename='Betfair')
    hhc.setFileType('', 'utf8')
    return hhc.processHand(text)


def refused(text):
    try:
        read(text)
    except FpdbParseError:
        return True


def blinds(hand):
    return [(a[0], a[1], a[2]) for a in hand.actions['BLINDSANTES']]


def test_big_blind_and_dead_small_blind():
    hand = read(DEAD)
    assert blinds(hand) == [('Player5', 'small blind', Decimal('0.10')), ('Player6', 'big blind', Decimal('0.20')),
                            ('Player3', 'both', Decimal('0.30'))]
    assert (hand.totalpot, hand.rake) == (Decimal('0.70'), Decimal('0'))
    assert hand.stacks['Player3'] == Decimal('19.70')


def test_dead_blind_counts_as_one_big_blind():
    text = DEAD.replace('Player3 folds\nPlayer5', 'Player3 calls [$0.70]\nPlayer5')
    text = text.replace('Returning uncalled bet [$0.70] to Player6\n', '').replace('wins $0.70', 'wins $2.10')
    hand = read(text)
    assert (hand.totalpot, hand.stacks['Player3']) == (Decimal('2.10'), Decimal('19.00'))


def test_second_small_blind_is_dead():
    hand = read(SECOND)
    assert blinds(hand) == [('Player5', 'small blind', Decimal('0.10')), ('Player3', 'secondsb', Decimal('0.10')),
                            ('Player6', 'big blind', Decimal('0.20'))]
    assert (hand.totalpot, hand.rake) == (Decimal('0.80'), Decimal('0.04'))
    assert hand.stacks['Player3'] == Decimal('19.70')


def test_other_amounts_and_seats_are_refused():
    assert refused(DEAD.replace('dead [$0.30]', 'dead [$0.25]').replace('wins $0.70', 'wins $0.65'))
    assert refused(SECOND.replace('Player3 posts small blind [$0.10]', 'Player3 posts small blind [$0.05]'))
    assert refused(SECOND.replace('Player5 posts small blind [$0.10]\nPlayer3 posts small blind [$0.10]',
                                  'Player3 posts small blind [$0.10]\nPlayer5 posts small blind [$0.10]'))
