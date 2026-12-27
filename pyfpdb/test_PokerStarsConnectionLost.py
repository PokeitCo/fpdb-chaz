#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""Hands that PokerStars wrote twice over because the player's connection was lost: only the second telling counts."""

import codecs
from decimal import Decimal

import pytest

import Configuration
import PokerStarsToFpdb
from Exceptions import FpdbParseError

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0
FILE = "regression-test-files/cash/Stars/Flop/PLO6-6max-USD-0.10-1.00-202207.connection.lost.txt"
PREFLOP, FLOP, TURN = codecs.open(FILE, 'r', 'utf-8').read().split('\n\n\n')


def reader():
    hhc = PokerStarsToFpdb.PokerStars(config, in_path='x.txt', autostart=False, sitename='PokerStars')
    hhc.setFileType('', 'utf8')
    return hhc


def test_money_and_board():
    for text, pot, rake, board in ((PREFLOP, '4', '0.20', '8d Ah Qh'), (FLOP, '2.55', '0.11', '3s 6d Tc 5h'),
                                   (TURN, '26.50', '1', 'Js 2c Qs Kc 3c')):
        hand = reader().processHand(text)
        assert (hand.totalpot, hand.rake) == (Decimal(pot), Decimal(rake))
        assert hand.board['FLOP'] + hand.board['TURN'] + hand.board['RIVER'] == board.split()
        assert len(hand.join_holecards('Hero', asList=True)) == 6
        assert len(hand.actions['BLINDSANTES']) == 2


def test_each_action_once():
    hand = reader().processHand(TURN)
    assert [a[:2] for a in hand.actions['PREFLOP']] == [
        ('Player1', 'folds'), ('Player2', 'raises'), ('Player3', 'calls'), ('Hero', 'calls')]
    assert [a[:2] for a in hand.actions['TURN']] == [('Player3', 'bets'), ('Hero', 'folds'), ('Player2', 'calls')]
    # 'raises $42949667.96 to $3.50' the second time
    assert hand.actions['PREFLOP'][1][2:4] == (Decimal('2.50'), Decimal('3.50'))


def test_two_tellings_that_differ_are_left_alone():
    first, second = TURN.split('Player3: bets $8', 1)
    differs = first + 'Player3: bets $9' + second
    assert reader().toldOnce(differs) == differs
    with pytest.raises(FpdbParseError):
        reader().processHand(differs)


def test_a_card_that_was_not_shown_before():
    differs = FLOP.replace('*** TURN *** [3s 6d Tc 3s 6d Tc]', '*** TURN *** [3s 6d Tc 3s 6d 9c]')
    assert reader().toldOnce(differs) == differs


def test_a_street_or_card_that_is_not_the_same_the_second_time():
    for old, new in (('*** FLOP *** [3s 6d Tc] [3s 6d Tc]\n', ''), ('*** FLOP *** [3s 6d Tc] [3s 6d Tc]', '*** FLOP *** [3s 6d Tc] [3s 6d Th]'),
                     (' [7d 9s 9d 7c Ah Qd] [7d 9s 9d 7c Ah Qd]', ' [7d 9s 9d 7c Ah Qd] [7d 9s 9d 7c Ah Qh]')):
        assert old in FLOP
        differs = FLOP.replace(old, new)
        assert reader().toldOnce(differs) == differs


def test_a_hand_told_once_is_not_touched():
    once = reader().toldOnce(FLOP)
    assert once != FLOP and once.count('posts big blind') == 1
    assert reader().toldOnce(once) == once


def three_tellings():
    """The connection is lost before the flop, and again on the turn: the third telling is the whole hand."""
    start, end = TURN.index('Player3: posts small blind'), TURN.index('Player5 leaves the table')
    cards = '[Jh 6h 5d 7c 8c 8h]'
    rest = TURN[start:].replace(cards + ' ' + cards, '[Jh 6h 5d 7c 8c 8h Jh 6h 5d 7c 8c 8h] ' + cards)
    return TURN[:end] + rest.replace('Dealt to Hero ' + cards, 'Dealt to Hero ' + cards + ' ' + cards, 1)


def test_told_three_times():
    assert three_tellings().count('posts small blind') == 3
    one, two = reader().processHand(TURN), reader().processHand(three_tellings())
    assert (one.actions, one.board, one.totalpot, one.rake) == (two.actions, two.board, two.totalpot, two.rake)
    assert one.join_holecards('Hero', asList=True) == two.join_holecards('Hero', asList=True)


def test_three_tellings_of_which_one_differs():
    text = three_tellings()
    for old, new in (('Player1: folds', 'Player1: calls $1'), ('Player3: bets $8', 'Player3: bets $9'),
                     ('Dealt to Hero [Jh', 'Dealt to Hero [Jd')):
        differs = text.replace(old, new, 1)
        assert differs != text
        assert reader().toldOnce(differs) == differs
