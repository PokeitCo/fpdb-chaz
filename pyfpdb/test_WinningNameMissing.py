#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""WinningPoker's old hands in which somebody who just sat down has no name: 'Player  has big blind (50)'."""

import codecs
from decimal import Decimal

import pytest

import Configuration
import WinningToFpdb
from Exceptions import FpdbParseError

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0
FILE = "regression-test-files/cash/Winning/Flop/PLO-6max-USD-25-50-201806.name.missing.HH20180624 G30000001.txt"
HAND = codecs.open(FILE, 'r', 'utf-8').read()


def read(text):
    hhc = WinningToFpdb.Winning(config, in_path=FILE, autostart=False, sitename='WinningPoker')
    hhc.setFileType('', 'utf8')
    return hhc.processHand(text)


def test_the_nameless_player_is_the_one_no_line_is_about():
    hand = read(HAND)
    assert ('Player6', 'big blind', Decimal('50')) in [a[:3] for a in hand.actions['BLINDSANTES']]
    assert [a[1] for a in hand.actions['PREFLOP'] if a[0] == 'Player6'] == ['folds']
    assert [p[1] for p in hand.players] == ['Player1', 'Player2', 'Player3', 'Player4', 'Player6']      # 5 sits out
    assert (hand.collectees, hand.totalpot, hand.rake) == ({'Player4': Decimal('1722')}, Decimal('1725'), Decimal('3'))


def test_the_nameless_player_can_win():
    hand = read(HAND.replace('Player  ', 'Player Player6 ').replace('Player Player4 ', 'Player  '))
    assert hand.collectees == {'Player4': Decimal('1722')}


def test_two_who_could_it_be_is_not_guessed():
    with pytest.raises(FpdbParseError):
        read(HAND.replace('Player Player5 ', 'Player Player4 '))


def test_somebody_who_is_not_in_the_list_of_seats_is_not_somebody_else():
    with pytest.raises(FpdbParseError):
        read(HAND.replace('Player Player5 sitting out\n', '').replace('Player Player5 does', 'Player Stranger does')
                 .replace('Player Player6 ', 'Player  ').replace('Seat 6: Player6 (2000).\n', ''))


def test_fixed_limit_when_the_big_blind_has_no_name():
    text = HAND.replace('25/50 (PRR) Table A (Omaha)', "50/100 (PRR) Table A (Hold'em)")
    assert read(text).gametype['limitType'] == 'fl'
    assert read(HAND).gametype['limitType'] == 'pl'


def test_everybody_folds_to_the_nameless_player():
    start, rest = HAND.split('Player Player1 folds\n')
    text = start + ''.join('Player Player%d folds\n' % n for n in (1, 2, 3, 4)) + """Uncalled bet (25) returned to 
Player  mucks cards
------ Summary ------
Pot: 50. Rake 0
Player Player1 does not show cards.Bets: 0. Collects: 0. Wins: 0.
Player Player2 does not show cards.Bets: 0. Collects: 0. Wins: 0.
Player Player3 does not show cards.Bets: 0. Collects: 0. Wins: 0.
Player Player4 does not show cards.Bets: 25. Collects: 0. Loses: 25.
Player Player5 does not show cards.Bets: 0. Collects: 0. Wins: 0.
*Player  mucks (does not show cards). Bets: 25. Collects: 50. Wins: 25.
Game ended at: 2018/6/24 21:19:3
"""
    hand = read(text)
    assert (hand.collectees, hand.totalpot, hand.rake) == ({'Player6': Decimal('50')}, Decimal('50'), 0)
