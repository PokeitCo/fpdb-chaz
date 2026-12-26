#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""iPoker hands from PokerTracker where a raise is written "Raise (NF) Allin": the amount is the whole bet"""

from decimal import Decimal

from test_PokerTrackerUncalledBet import read

HAND = u"""GAME #3910000002 Version:20.1.3.3 Uncalled:Y Texas Hold'em NL \u20ac10/\u20ac20 2020-05-02 22:57:52/BST
Table Table22000001
Seat 1: Player1 (\u20ac139.75 in chips)
Seat 7: Player7 (\u20ac100.00 in chips)
Seat 9: Hero (\u20ac980.29 in chips) DEALER
Player1: Post SB \u20ac10.00
Player7: Post BB \u20ac20.00
*** HOLE CARDS ***
Dealt to Hero [S2 C8]
Hero: Fold
Player1: Raise (NF) Allin \u20ac139.75
Player7: Allin \u20ac80.00
*** FLOP *** [DA C2 D5]
*** TURN *** [S10]
*** RIVER *** [D9]
*** SUMMARY ***
Total pot \u20ac196.00 Rake \u20ac4.00
Player1: Shows [SA S9] Two Pair, Aces and Nines
Player7: Shows [D8 SQ] High Card, Ace
Player1: wins \u20ac196.00"""


def test_the_raise_is_called():
    hand = read(HAND)
    assert (hand.totalpot, hand.rake) == (Decimal('200.00'), Decimal('4.00'))
    assert dict(hand.collectees) == {'Player1': Decimal('196.00')}
    assert [a[:2] for a in hand.actions['PREFLOP']] == [('Hero', 'folds'), ('Player1', 'raises'), ('Player7', 'calls')]
    assert hand.actions['PREFLOP'][1][3] == Decimal('139.75')


def test_everybody_folds():
    text = HAND.replace(u'Player7: Allin \u20ac80.00', u'Player7: Fold')
    text = text[:text.index(u'*** FLOP')] + u'*** SUMMARY ***\nTotal pot \u20ac40.00 Rake \u20ac0.00\nPlayer1: wins \u20ac40.00'
    hand = read(text)
    assert (hand.totalpot, hand.rake) == (Decimal('40.00'), Decimal('0.00'))
    assert dict(hand.collectees) == {'Player1': Decimal('40.00')}
