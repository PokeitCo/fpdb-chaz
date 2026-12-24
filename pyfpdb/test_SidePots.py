#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Who won each pot when the players' cards aren't known (DerivedStats.assembleHandsPots).

An observed hand, or one FPDB wrote out, has no cards to rank. What each player collected
says it then. Made-up amounts.

Run with:  python -m pytest test_SidePots.py
"""

from decimal_wrapper import Decimal
import DerivedStats

A, B, C, D = 'ann', 'bob', 'cat', 'dan'


class FakeHand(object):
    def __init__(self, **collected):
        self.collectees = dict((p, Decimal(a)) for (p, a) in collected.items())


def winners(pots, factor=100, **collected):
    stats = DerivedStats.DerivedStats()
    pots = [(Decimal(amount), set(players)) for (amount, players) in pots]
    return stats.winnersFromCollected(FakeHand(**collected), pots, factor)


def test_the_short_stack_wins_the_main_pot():
    assert winners([('9.27', (A, B, C)), ('6.00', (A, C))], bob='8.90', ann='5.76') == ((B,), (A,))


def test_one_player_wins_both():
    assert winners([('9.27', (A, B, C)), ('6.00', (A, C))], ann='14.66') == ((A,), (A,))


def test_main_pot_split():
    assert winners([('9.00', (A, B, C)), ('6.00', (A, C))], bob='4.50', ann='10.50') == ((A, B), (A,))


def test_three_pots_in_a_tournament():
    pots = [('4000', (A, B, C, D)), ('3000', (A, B, C)), ('1000', (A, B))]
    assert winners(pots, 1, dan='4000', cat='3000', bob='1000') == ((D,), (C,), (B,))


def test_nothing_is_guessed():
    # either could have won either pot
    assert winners([('5.00', (A, B, C)), ('5.00', (A, B))], ann='5.00', bob='5.00') is None
    # more than was in the pots
    assert winners([('5.00', (A, B, C)), ('2.00', (A, B))], ann='9.00') is None
    # nobody who collected was in the side pot
    assert winners([('5.00', (A, B, C)), ('2.00', (A, B))], cat='5.00') is None


def test_odd_cents():
    split = DerivedStats.DerivedStats().splitPot
    assert split(Decimal('1.00'), [A, B, C], 100) == {A: Decimal('0.34'), B: Decimal('0.33'), C: Decimal('0.33')}
    assert split(Decimal('101'), [A, B], 1) == {A: Decimal('51'), B: Decimal('50')}


def test_pots_given_out_twice_are_noticed():
    match = DerivedStats.DerivedStats().potsMatchCollected
    pots = [(Decimal('9.27'), set((A, B, C))), (Decimal('6.00'), set((A, C)))]
    hand = FakeHand(ann='5.76', bob='8.90')
    main, side, both = (Decimal('9.27'), [1]), (Decimal('6.00'), [2]), (Decimal('15.27'), [1, 2])
    none = (Decimal(0), [])
    assert match(hand, pots, {A: side, B: main, C: none}, 100)
    assert not match(hand, pots, {A: both, B: main, C: both}, 100)
    assert not match(hand, pots, {A: both, B: none, C: none}, 100)
    assert not match(hand, pots, {A: main, B: side, C: none}, 100)
