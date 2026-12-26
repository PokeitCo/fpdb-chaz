#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""Microgaming hands from PokerTracker with a line "returned": the uncalled bet isn't in the win"""

from decimal import Decimal

from test_PokerTrackerUncalledBet import read

HAND = u"""** Game ID 7910000001 Version:5 starting - 2020-04-13 05:37:19
** Table1 - \u20ac1K Max [Hold'em] (5|10 NL - \u20ac Cash Game seats:6 ) Real Money

- Player1 sitting in seat 1 with \u20ac1000.00 at end \u20ac600.00
- Hero sitting in seat 2 with \u20ac400.00 at end \u20ac812.00 [Dealer]
- Player3 sitting in seat 3 with \u20ac1000.00 at end \u20ac995.00
- Player4 sitting in seat 4 with \u20ac1000.00 at end \u20ac990.00

Player3 posted the small blind - \u20ac5.00
Player4 posted the big blind - \u20ac10.00
** Dealing card to Hero: 9 of c, K of h
Player1 raised - \u20ac40.00
Hero raised - \u20ac120.00
Player3 folded
Player4 folded
Player1 raised - \u20ac960.00
Hero went all-in - \u20ac280.00
Player1 returned - \u20ac600.00
** Dealing the flop: 5 of h, 9 of s, 3 of d
** Dealing the turn: 4 of h
** Dealing the river: 6 of d
Player1 shows: A of s, Q of s
Hero shows: 9 of c, K of h
Hero wins \u20ac812.00 from the main pot

End of game 7910000001"""

FOLDED = HAND[:HAND.index(u'Player1 raised - \u20ac960')] + u"""Player1 called - \u20ac80.00
** Dealing the flop: 5 of h, 9 of s, 3 of d
Player1 checked
Hero bet - \u20ac20.00
Player1 folded
Hero returned - \u20ac20.00
Hero wins \u20ac252.00 from the main pot

End of game 7910000001"""


def check(text, total, rake, won):
    hand = read(text)
    assert (hand.totalpot, hand.rake) == (Decimal(total), Decimal(rake))
    assert dict(hand.collectees) == {'Hero': Decimal(won)}


def test_a_raise_over_an_all_in():
    check(HAND, '815.00', '3.00', '812.00')


def test_a_bet_that_nobody_called():
    check(FOLDED, '255.00', '3.00', '252.00')
