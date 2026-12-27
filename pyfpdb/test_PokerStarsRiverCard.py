#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""6 Card Omaha hands from 2022 with nothing, or the hero's cards, where the river card belongs. The summary has it."""

from decimal import Decimal

import pytest

import Configuration
import PokerStarsToFpdb
from Exceptions import FpdbParseError

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0

HAND = u"""PokerStars Hand #230000000001:  6 Card Omaha Pot Limit ($0.10/$0.25 USD) - 2022/08/01 19:00:00 EET [2022/08/01 12:00:00 ET]
Table 'Example II' 6-max Seat #1 is the button
Seat 1: Player1 ($50 in chips)
Seat 2: Hero ($50 in chips)
Seat 3: Player3 ($50 in chips)
Hero: posts small blind $0.10
Player3: posts big blind $0.25
*** HOLE CARDS ***
Dealt to Hero [Jh 8d 6h Th 9s 6c]
Player1: calls $0.25
Hero: folds
Player3: checks
*** FLOP *** [3h Qc 7d]
Player3: bets $0.50
Player1: calls $0.50
*** TURN *** [3h Qc 7d] [8s]
Player3: checks
Player1: checks
*** RIVER *** [3h Qc 7d 8s] [6d]
Player3: bets $1
Player1: calls $1
*** SHOW DOWN ***
Player3: shows [7h Ts 5c 9c Td Qd] (a straight, Six to Ten)
Player1: mucks hand
Player3 collected $3.45 from pot
*** SUMMARY ***
Total pot $3.60 | Rake $0.15
Board [3h Qc 7d 8s 6d]
Seat 1: Player1 (button) mucked [Qh 5h 4c 7c Qs 9d]
Seat 2: Hero (small blind) folded before Flop
Seat 3: Player3 (big blind) showed [7h Ts 5c 9c Td Qd] and won ($3.45) with a straight, Six to Ten"""


def read(text):
    hhc = PokerStarsToFpdb.PokerStars(config, in_path='x.txt', autostart=False, sitename='PokerStars')
    hhc.setFileType('', 'utf8')
    return hhc.processHand(text)


def test_the_river_comes_from_the_summary():
    right = read(HAND)
    for river in (u'[]', u'[Jh 8d 6h Th 9s 6c]'):
        hand = read(HAND.replace(u'8s] [6d]', u'8s] ' + river))
        assert hand.board == right.board
        assert hand.board['RIVER'] == ['6d']
        assert (hand.totalpot, hand.rake) == (right.totalpot, right.rake) == (Decimal('3.60'), Decimal('0.15'))
        assert hand.actions == right.actions
        assert hand.join_holecards('Hero', asList=True) == right.join_holecards('Hero', asList=True)


def test_no_river_in_the_summary_or_another_board():
    for board in (u'[3h Qc 7d 8s]', u'[3h Qc 7d 8c 6d]'):
        with pytest.raises(FpdbParseError):
            read(HAND.replace(u'8s] [6d]', u'8s] []').replace(u'Board [3h Qc 7d 8s 6d]', u'Board ' + board))
