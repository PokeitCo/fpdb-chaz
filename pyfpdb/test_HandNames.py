#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""The finished hand names saved in handString (HandNames.py).

regression-test-files/hand-names-cases.json is the same file as tests/hand-names/cases.json in
pokeit.co, which works out the names of older hands: keep the two alike.

Run with:  python -m pytest test_HandNames.py
"""

import json
import os

import pytest

import Card
import DerivedStats
import HandNames

pokereval = DerivedStats.pokereval
ranked = pytest.mark.skipif(not getattr(pokereval, 'LOW_GAMES', None), reason='needs a pokereval with the low games')
CASES = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'regression-test-files', 'hand-names-cases.json')))
SITE = 26


def names(category, players, board='', allIn=False, siteId=SITE):
    players = dict([(p, (cards and cards.split(), paid)) for (p, (cards, paid)) in players.items()])
    return HandNames.names(pokereval, category, siteId, players, board.split(), allIn)


@ranked
@pytest.mark.parametrize('case', CASES, ids=['%s: %s' % (c['rules'], c['cards']) for c in CASES])
def test_name(case):
    hand = HandNames.best(pokereval, case['rules'], [str(c) for c in case['cards'].split()], [str(c) for c in case.get('board', '').split()])
    assert (hand and HandNames.text(case['rules'], hand, case.get('split', False))) == case['name']


@ranked
def test_both_halves_of_a_split_pot():
    assert names('badeucey', {'a': ('2s 3h 4h 6d 8h', True), 'b': ('2c 4d 7h 9s 5d', True)}) == {
        'a': 'BADUGI: 6-3-2 (3 cards); 2-7: 8-6-4-3-2', 'b': 'BADUGI: 9-7-4-2; 2-7: 9-7-5-4-2'}


@ranked
def test_the_worse_hand_was_paid_so_other_rules_were_played():
    assert names('badugi', {'a': ('Ad 3s 6c 8h', False), 'b': ('2h 4c 7s 7c', True)}) == {}


@ranked
def test_a_side_pot_can_be_won_with_a_worse_hand():
    players = {'a': ('Ad 3s 6c 8h', True), 'b': ('2h 4c 7s 7c', True)}
    assert names('badugi', players) == {}
    assert names('badugi', players, allIn=True) == {'a': 'a badugi, 8-6-3-A', 'b': 'a 3-card badugi, 7-4-2'}


@ranked
def test_drawmaha_with_a_high_draw_hand():
    board = 'Ah 8h 5c Kc 9h'
    # b's aces win the draw half if it is played high, a's 8-7 low if it is played 2-7
    a, b = '2h 3h 7s 8s 4h', 'As Ad Tc 9s 6d'
    assert names('drawmaha', {'a': (a, True), 'b': (b, False)}, board)['a'] == 'OMAHA: a flush, Ace high; 2-7: 8-7-4-3-2'
    assert names('drawmaha', {'a': (a, True), 'b': (b, True)}, board)['b'] == 'OMAHA: three of a kind, Aces; DRAW: a pair of Aces'
    # One hand seen and nothing to tell the two apart: only the half they share
    assert names('drawmaha', {'a': (a, True), 'b': (None, False)}, board) == {'a': 'OMAHA: a flush, Ace high'}


@ranked
def test_badeucey_ace():
    players = {'a': ('Ah 3s 4c 5d 7d', True)}
    assert names('badeucey', players) == {'a': '2-7: A-7-5-4-3'}
    assert names('badeucey', players, siteId=HandNames.PHENOM) == {'a': 'BADUGI: A-5-4-3; 2-7: A-7-5-4-3'}


@ranked
def test_same_words_but_one_wins():
    assert names('sstudhilo', {'a': ('Kh Kd 9s 7c 4d 3h Jh', True), 'b': ('Kc Ks Ts 7d 4c 3d 2h', False)})['a'] == 'HI: a pair of Kings - higher kicker'


@ranked
def test_stud_hi_lo_regular_has_no_qualifier():
    players = {'a': ('Kh Kd 9s 7c 4d 3h Jh', True), 'b': ('Kc Ks Ts Td 6c 5d 2h', True)}
    assert names('studhlreg', players) == {'a': 'HI: a pair of Kings; A-5: J-9-7-4-3', 'b': 'HI: two pair, Kings and Tens; A-5: K-T-6-5-2'}


@ranked
def test_archie():
    players = {'a': ('As 2d 3c 8h 6h', True), 'b': ('9s 9d 9c 4h 4d', True)}
    assert names('archie', players) == {'a': 'HI: high card, Ace; LO: 8-6-3-2-A', 'b': 'HI: a full house, Nines full of Fours'}


@ranked
def test_super_razz():
    assert names('s27_razz', {'a': ('2c 3c 4d 5d 7h Kh Ks', True), 'b': ('2d 3h 4h 6c 8c Td Th', False)})['a'] == '7-5-4-3-2'


class OldPokerEval(object):
    pass


def test_an_older_pokereval_leaves_the_sites_words():
    assert not [c for c in Card.games if c not in ('sstudhilo', 'archie') and HandNames.canRank(OldPokerEval(), c)]


def test_ari_is_left_out():
    assert not HandNames.canRank(pokereval, 'ari')
