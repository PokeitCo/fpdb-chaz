#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""WinningPoker hands from 2016 write "posts straddle (0.10)", other years "straddle (0.10)"."""

from decimal import Decimal

import Configuration
import WinningToFpdb

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0

HAND = u"""Game started at: 2016/1/29 22:38:17
Game ID: 560000001 0.02/0.05 Table1 - 6-Max (PRR) - 16 (Hold'em)
Seat 3 is the button
Seat 1: Player1 (2.43).
Seat 2: Player2 (6.98).
Seat 3: Hero (11.43).
Seat 4: Player4 (8.73).
Seat 6: Player6 (5.53).
Player Player4 has small blind (0.02)
Player Player6 has big blind (0.05)
Player Player1 posts straddle (0.10)
Player Player4 received a card.
Player Player4 received a card.
Player Player6 received a card.
Player Player6 received a card.
Player Player1 received a card.
Player Player1 received a card.
Player Player2 received a card.
Player Player2 received a card.
Player Hero received card: [3s]
Player Hero received card: [Qh]
Player Player2 folds
Player Hero folds
Player Player4 calls (0.08)
Player Player6 folds
Player Player1 checks
*** FLOP ***: [4h 9d 6s]
Player Player4 checks
Player Player1 bets (0.16)
Player Player4 folds
Uncalled bet (0.16) returned to Player1
Player Player1 mucks cards
------ Summary ------
Pot: 0.24. Rake 0.01
Board: [4h 9d 6s]
*Player Player1 mucks (does not show cards). Bets: 0.10. Collects: 0.24. Wins: 0.14.
Player Player2 does not show cards. Bets: 0. Collects: 0. Loses: 0.
Player Hero does not show cards. Bets: 0. Collects: 0. Loses: 0.
Player Player4 does not show cards. Bets: 0.10. Collects: 0. Loses: 0.10.
Player Player6 does not show cards. Bets: 0.05. Collects: 0. Loses: 0.05.
Game ended at: 2016/1/29 22:38:54"""


def read(text):
    hhc = WinningToFpdb.Winning(config, in_path='HH20160129 G1000001.txt', autostart=False, sitename='WinningPoker')
    hhc.setFileType('', 'utf8')
    return hhc.processHand(text)


def result(hand):
    return (hand.totalpot, hand.rake, dict(hand.collectees), hand.actions['PREFLOP'], hand.actions['FLOP'])


def test_the_straddle_is_paid():
    hand = read(HAND)
    assert (hand.totalpot, hand.rake) == (Decimal('0.25'), Decimal('0.01'))
    assert dict(hand.collectees) == {u'Player1': Decimal('0.24')}
    assert len(hand.players) == 5


def test_it_is_the_same_as_without_posts():
    assert result(read(HAND)) == result(read(HAND.replace(u'posts straddle', u'straddle')))


def test_a_name_that_ends_in_posts():
    named = HAND.replace(u'Player1', u'Player2 posts')
    assert result(read(named)) == result(read(named.replace(u' posts straddle', u' straddle')))
    assert dict(read(named).collectees) == {u'Player2 posts': Decimal('0.24')}
    assert dict(read(named.replace(u'posts posts straddle', u'posts straddle')).collectees) == {u'Player2 posts': Decimal('0.24')}
