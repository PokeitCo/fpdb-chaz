#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""The WinningPoker client's text files up to 2019: the tournament's number is only in the name of the file."""

from decimal import Decimal

import pytest

import Configuration
import WinningToFpdb
from Exceptions import FpdbHandPartial

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0

HAND = u"""Game started at: 2014/9/24 5:50:47
Game ID: 310000001 30/60 $10 Freeroll - On Demand, Table 16 (Hold'em)
Seat 1 is the button
Seat 1: Hero (1150).
Seat 2: Villain (1035).
Seat 3: Other (2000).
Player Villain has small blind (30)
Player Other has big blind (60)
Player Hero received card: [5s]
Player Hero received card: [8h]
Player Villain received a card.
Player Villain received a card.
Player Other received a card.
Player Other received a card.
Player Hero raises (120)
Player Villain folds
Player Other folds
Uncalled bet (60) returned to Hero
------ Summary ------
Pot: 150
Player Hero does not show cards.Bets: 60. Collects: 150. Wins: 90.
Player Villain does not show cards.Bets: 30. Collects: 0. Loses: 30.
Player Other does not show cards.Bets: 60. Collects: 0. Loses: 60.
Game ended at: 2014/9/24 5:51:18
"""
CUT = u"""Game started at: 2014/9/24 5:44:47
Game ID: 310000000 30/60 $10 Freeroll - On Demand, Table 16 (Hold'em)
Seat 2 is the button
Seat 1: Hero (1150).
Seat 2: Villain (1035)."""


def read(text, name):
    hhc = WinningToFpdb.Winning(config, in_path=name, autostart=False, sitename='WinningPoker')
    hhc.setFileType('', 'utf8')
    return hhc.processHand(text)


def test_numbers_with_something_behind_them():
    for name in ('HH20140924 T1800001-G17000001.txt', 'HH20140924 T1800001@@81-G17000001@@81.txt'):
        hand = read(HAND, name)
        assert (hand.tourNo, hand.gametype['type'], hand.gametype['currency']) == ('1800001', 'tour', 'T$')
        assert (hand.totalpot, hand.collectees) == (Decimal('150'), {'Hero': Decimal('150')})


def test_a_cash_game_stays_one():
    text = HAND.replace("30/60 $10 Freeroll - On Demand, Table 16 (Hold'em)", "30/60 Fairview (Hold'em)")
    for name in ('HH20140924 G17000001.txt', 'HH20140924 G17000001@@81.txt'):
        hand = read(text, name)
        assert (hand.tourNo, hand.gametype['type'], hand.gametype['currency']) == (None, 'ring', 'USD')


def test_a_whole_hand_right_behind_one_that_was_cut_off():
    name = 'HH20140924 T1800001-G17000001.txt'
    assert read(CUT + HAND, name).handid == '310000001'
    for text in (CUT, HAND + CUT, HAND.strip() + HAND):
        with pytest.raises(FpdbHandPartial):
            read(text, name)
