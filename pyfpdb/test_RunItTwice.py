#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Boards on each street of a hand run twice (DerivedStats.getBoardsDict).

Hand names and odds are saved from these. The same hands in full are in
regression-test-files/cash/Stars/Flop/NLHE-3max-USD-0.50-1-202612.run.it.twice.each.street.txt.

Run with:  python -m pytest test_RunItTwice.py
"""

import DerivedStats

DEALT = {'FLOP': ['2c 7d 8h', '2d 7h 9s'], 'TURN': ['Js', 'Kc'], 'RIVER': ['3c', '4c']}
STREETS = ('FLOP', 'TURN', 'RIVER')


class FakeHand(object):
    """All in on a street: everything dealt after it is dealt twice."""
    runItTimes = 2
    communityStreets = list(STREETS)

    def __init__(self, allIn, streets=('PREFLOP',) + STREETS):
        self.allStreets = ['BLINDSANTES'] + list(streets)
        self.players = [[1, 'ann', '50']]
        self.actions = dict((s, []) for s in streets)
        self.board = dict((s, []) for s in streets)
        once = STREETS.index(allIn) + 1 if allIn in STREETS else 0
        for i, street in enumerate(STREETS):
            if i < once:
                self.board[street] = DEALT[street][0].split()
            else:
                for n in (1, 2):
                    self.board[street + str(n)] = DEALT[street][n - 1].split()


def boards(hand):
    stats = DerivedStats.DerivedStats()
    stats.handsplayers = {'ann': {'sawShowdown': True}}
    streets = dict((s, i) for (i, s) in enumerate(hand.allStreets[1:]))
    found = stats.getBoardsDict(hand, 'hold', streets)
    return [[' '.join(b) for b in found[s]['board']] for s in STREETS]


ALL_TWICE = [['2c 7d 8h', '2d 7h 9s'], ['2c 7d 8h Js', '2d 7h 9s Kc'], ['2c 7d 8h Js 3c', '2d 7h 9s Kc 4c']]


def test_all_in_preflop():
    assert boards(FakeHand('PREFLOP')) == ALL_TWICE


def test_all_in_on_the_flop():
    assert boards(FakeHand('FLOP')) == [
        ['2c 7d 8h'], ['2c 7d 8h Js', '2c 7d 8h Kc'], ['2c 7d 8h Js 3c', '2c 7d 8h Kc 4c']]


def test_all_in_on_the_turn():
    assert boards(FakeHand('TURN')) == [
        ['2c 7d 8h'], ['2c 7d 8h Js'], ['2c 7d 8h Js 3c', '2c 7d 8h Js 4c']]
