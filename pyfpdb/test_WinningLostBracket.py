#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""WinningPoker hands that went through another program: a tab took the place of '[' before the cards, tabs
end the lines, and what a player does has '(ByUserSelection)' behind it."""

import re
from decimal import Decimal

import pytest

import Configuration
import WinningToFpdb
from Exceptions import FpdbParseError

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0

HAND = u"""Hand #900000001 - Holdem(No Limit) - $0.02/$0.05 - 2020/03/26 21:57:01 UTC
Sampletown 6-max Seat #6 is the button
Seat 1: Hero ($5.05)
Seat 6: Villain ($1.95)
Villain posts the small blind $0.02
Hero posts the big blind $0.05
*** HOLE CARDS ***
Dealt to Hero [4s 2s]
Villain calls $0.03
Hero raises $0.10 to $0.15
Villain calls $0.10
*** FLOP *** [Qh 8s 6s]
Main pot $0.29
Hero checks
Villain checks
*** TURN *** [Qh 8s 6s] [2h]
Main pot $0.29
Hero checks
Villain checks
*** RIVER *** [Qh 8s 6s 2h] [2d]
Main pot $0.29
Hero checks
Villain checks
*** SHOW DOWN ***
Hero shows [4s 2s] (three of a kind, Twos [2s 2h 2d Qh 8s])
Villain shows [Kc Qd] (two pair, Queens and Twos [Qd Qh 2h 2d Kc])
Hero collected $0.29 from main pot
*** SUMMARY ***
Total pot $0.29
Board [Qh 8s 6s 2h 2d]
Seat 1: Hero (big blind) showed [4s 2s] and won $0.29 with three of a kind, Twos [2s 2h 2d Qh 8s]
Seat 6: Villain (button) showed [Kc Qd] and lost with two pair, Queens and Twos [Qd Qh 2h 2d Kc]
"""


def read(text):
    hhc = WinningToFpdb.Winning(config, in_path='sample.txt', autostart=False, sitename='WinningPoker')
    hhc.setFileType('', 'utf8')
    return hhc.processHand(text)


def facts(hand):
    return (hand.handid, hand.tablename, hand.players, hand.board, hand.actions, hand.collectees, hand.totalpot, hand.rake,
            sorted(hand.shown), dict((street, dict(found)) for (street, found) in hand.holecards.items()))


def damage(text):
    text = re.sub(r'(?m)^((?:Hero|Villain) (?:posts|calls|raises|checks|folds).*)$', r'\1 (ByUserSelection)', text)
    return u'\t\t\n'.join(text.replace('[', '\t').split('\n'))


def test_it_reads_the_same_as_the_undamaged_hand():
    good = read(HAND)
    assert good.collectees == {'Hero': Decimal('0.29')} and good.board['TURN'] == ['2h']
    damaged = damage(HAND)
    assert damaged.count('(ByUserSelection)') == 11
    assert facts(read(damaged)) == facts(good)
    assert facts(read(damaged.replace('\n', '\r\n'))) == facts(good)


def test_tabs_alone_change_nothing():
    text = HAND.replace('Seat 1: Hero ($5.05)', 'Seat 1: Hero ($5.05)\t')
    assert read(text).handText == text.strip() or read(text).handText == text


def test_a_hand_that_ends_before_the_flop():
    start = HAND[:HAND.index('Villain calls $0.03')]
    walk = start + u"""Villain folds
Uncalled bet ($0.03) returned to Hero
Hero does not show
*** SUMMARY ***
Total pot $0.04
Seat 1: Hero (big blind) did not show and won $0.04
Seat 6: Villain (button) folded on the Pre-Flop
"""
    hand = read(damage(walk))
    assert facts(hand) == facts(read(walk))
    assert ('Villain', 'folds') in [action[:2] for action in hand.actions['PREFLOP']] and hand.holecards['PREFLOP']['Hero'][1] == ['4s', '2s']


def test_an_unknown_ending_is_an_error():
    with pytest.raises(FpdbParseError):
        read(damage(HAND).replace('checks (ByUserSelection)', 'checks (By Something Else)', 1))
