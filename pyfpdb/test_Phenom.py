#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Phenom's fixed limit stakes, and two draw and stud headers. The names, ids and
amounts are made up.

Run with:  python -m pytest test_Phenom.py
"""

from __future__ import unicode_literals

import pytest

import Configuration
import PhenomToFpdb
from decimal_wrapper import Decimal

LIMIT_FLOP = """Phenom Poker Hand #00000000a001: Omaha Hi/Lo Limit ($1.50/$3.00 USD) - 2026/05/02 10:00:00 ET
Table 'Made Up 1' 6-max Seat #1 is the button
Seat 1: Player1 ($100.00 in chips)
Seat 2: Player2 ($100.00 in chips)
Player1: posts small blind $1.50
Player2: posts big blind $3.00
*** HOLE CARDS ***
Dealt to Player1 [As 2s 3d Kh]
Player1: raises $3.00 to $6.00
Player2: calls $3.00
*** FLOP *** [4c 5d 9h]
Player2: checks
Player1: bets $3.00
Player2: folds
Uncalled bet ($3.00) returned to Player1
Player1 collected $11.75 from pot
Player1: doesn't show hand
*** SUMMARY ***
Total pot $12.00 | Rake $0.25
Board [4c 5d 9h]
Seat 1: Player1 (button) (small blind) collected ($11.75)
Seat 2: Player2 (big blind) folded on the Flop
"""

TOURNEY_LIMIT_FIRST = """Phenom Poker Hand #00000000a002: Tournament #00000000-0000-4000-8000-000000000001, Pot Limit 2-7 Triple Draw - Level 4 (100/200) - 2026/05/02 11:00:00 ET
Table 'Made Up 2' 6-max Seat #1 is the button
Seat 1: Player1 (5000 in chips)
Seat 2: Player2 (5000 in chips)
Player1: posts small blind 100
Player2: posts big blind 200
*** DEALING HANDS ***
Dealt to Player1 [2s 3d 4h 7c Kd]
Player1: raises 400 to 600
Player2: folds
Uncalled bet (400) returned to Player1
Player1 collected 400 from pot
Player1: doesn't show hand
*** SUMMARY ***
Total pot 400
Seat 1: Player1 (button) (small blind) collected (400)
Seat 2: Player2 (big blind) folded before Draw
"""

RAZZ_27 = """Phenom Poker Hand #00000000a003: 2-7 Razz Limit ($2.00/$4.00 USD) - 2026/05/02 12:00:00 ET
Table 'Made Up 3' 6-max
Seat 1: Player1 ($100.00 in chips)
Seat 2: Player2 ($100.00 in chips)
Player1: posts the ante $0.50
Player2: posts the ante $0.50
*** 3rd STREET ***
Dealt to Player1 [2c 3d] [5h]
Dealt to Player2 [Kc]
Player2: brings in for $1.00
Player1: raises $1.00 to $2.00
Player2: folds
Uncalled bet ($1.00) returned to Player1
Player1 collected $3.00 from pot
Player1: doesn't show hand
*** SUMMARY ***
Total pot $3.00 | Rake $0.00
Seat 1: Player1 collected ($3.00)
Seat 2: Player2 folded on the 3rd Street (didn't bet)
"""


@pytest.fixture
def converter():
    config = Configuration.Config(file='HUD_config.test.xml')
    config.get_site_id = lambda name: 31
    return PhenomToFpdb.Phenom(config, in_path='made up', autostart=False, sitename='Phenom')


def test_limit_header_gives_the_blinds(converter):
    hand = converter.processHand(LIMIT_FLOP)
    assert (hand.gametype['sb'], hand.gametype['bb']) == ('1.50', '3.00')
    assert (hand.totalpot, hand.rake) == (Decimal('12.00'), Decimal('0.25'))


def test_limit_tournament_header_gives_the_bets(converter):
    text = (LIMIT_FLOP.replace('Omaha Hi/Lo Limit ($1.50/$3.00 USD)',
                               'Tournament #00000000-0000-4000-8000-000000000001, Omaha Hi/Lo Limit - Level 3 (300/600)'))
    gametype = converter.determineGameType(converter.toStars(text))
    assert (gametype['sb'], gametype['bb']) == ('150.00', '300.00')


def test_limit_before_the_game(converter):
    hand = converter.processHand(TOURNEY_LIMIT_FIRST)
    assert (hand.gametype['category'], hand.gametype['limitType']) == ('27_3draw', 'pl')
    assert hand.totalpot == 400


def test_27_razz(converter):
    hand = converter.processHand(RAZZ_27)
    assert (hand.gametype['category'], hand.gametype['limitType']) == ('27_razz', 'fl')
    assert hand.totalpot == Decimal('3.00')
