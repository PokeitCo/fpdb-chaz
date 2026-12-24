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

# Nobody draws a card
SINGLE_DRAW = """Phenom Poker Hand #00000000b001: Tournament #00000000-0000-4000-8000-000000000001, 2-7 Single Draw No Limit - Level 6 (150/150) - 2026/05/02 11:00:00 ET
Table 'Made Up 2' 6-max Seat #4 is the button
Seat 6: Ann (4000 in chips)
Seat 2: Bob (5000 in chips)
Seat 3: Cid (9250 in chips)
Seat 4: Dee (20000 in chips)
Ann: posts the ante 150
Ann: posts big blind 150
*** DEALING HANDS ***
Dealt to Bob [2s 3d 4h Tc Kd]
Bob: folds
Cid: calls 150
Dee: raises 750 to 900
Ann: folds
Cid: calls 750
*** FIRST DRAW ***
Cid: stands pat
Dee: stands pat
Cid: bets 150
Dee: raises 4850 to 5000
Cid: calls 4850
*** SHOW DOWN ***
Dee: shows [2c 4c 7d 8h 9s]
Cid: shows [3c 4d 5h 8s Ac]
Dee collected 12100 from pot
*** SUMMARY ***
Total pot 12100
Seat 6: Ann (big blind) folded before the Draw
Seat 2: Bob folded before the Draw (didn't bet)
Seat 3: Cid showed [3c 4d 5h 8s Ac] and lost with A,8,5,4,3 low
Seat 4: Dee showed [2c 4c 7d 8h 9s] and won (12100) with 9,8,7,4,2 low
"""

# No 'posts' lines, and the small blind folds
NO_POSTS = """Phenom Poker Hand #00000000b002: 5 Card Omaha Hi/Lo Limit ($20.00/$40.00 USD) - 2026/03/02 12:00:00 ET
Table 'Made Up 3' 6-max
Seat 1: Ann ($1000.59 in chips)
Seat 2: Bob ($1200.72 in chips)
Seat 6: Cid ($1500.75 in chips)
*** HOLE CARDS ***
Dealt to Ann [2c 3c 4d 5d 9h]
Cid: bets $40.00
Ann: folds
Bob: raises $20.00 to $60.00
Cid: calls $20.00
*** FLOP *** [Ah Kh 7c]
Bob: bets $20.00
Cid: raises $20.00 to $40.00
Bob: calls $20.00
*** TURN *** [Ah Kh 7c] [2d]
Bob: checks
Cid: bets $40.00
Bob: folds
Uncalled bet ($40.00) returned to Cid
Cid collected $208.25 from pot
*** SUMMARY ***
Total pot $200.00 | Rake $1.75
Board [Ah Kh 7c 2d]
Seat 1: Ann folded before Flop (didn't bet)
Seat 2: Bob folded on the Turn
Seat 6: Cid collected ($208.25)
"""

# No 'posts' lines, and the big blind folds
NO_POSTS_BIG_BLIND = """Phenom Poker Hand #00000000b003: 5 Card Omaha Hi/Lo Limit ($20.00/$40.00 USD) - 2026/03/02 12:01:00 ET
Table 'Made Up 3' 6-max
Seat 2: Bob ($1200.72 in chips)
Seat 6: Cid ($1500.75 in chips)
Seat 1: Ann ($1000.59 in chips)
*** HOLE CARDS ***
Dealt to Ann [2c 3c 4d 5d 9h]
Ann: bets $40.00
Bob: raises $20.00 to $60.00
Cid: folds
Ann: calls $20.00
*** FLOP *** [Ah Kh 7c]
Bob: bets $20.00
Ann: calls $20.00
*** TURN *** [Ah Kh 7c] [2d]
Bob: checks
Ann: checks
*** RIVER *** [Ah Kh 7c 2d] [3s]
Bob: checks
Ann: checks
*** SHOW DOWN ***
Bob: shows [As Ks 9d 8d Td]
Ann: shows [2c 3c 4d 5d 9h]
Bob collected $178.25 from pot
*** SUMMARY ***
Total pot $160.00 | Rake $1.75
Board [Ah Kh 7c 2d 3s]
Seat 2: Bob showed [As Ks 9d 8d Td] and won with two pair, Aces and Kings
Seat 6: Cid folded before Flop (didn't bet)
Seat 1: Ann showed [2c 3c 4d 5d 9h] and lost with two pair, Threes and Deuces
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


def test_single_draw_bets_after_the_draw(converter):
    for text in (SINGLE_DRAW, SINGLE_DRAW.replace('Cid: stands pat', 'Cid: discards 1 card'),
                 SINGLE_DRAW.replace('Dee: stands pat', 'Dee: discards 1 card')):
        hand = converter.processHand(text)
        assert hand.totalpot == 12100
        assert [len(hand.actions[street]) for street in ('DEAL', 'DRAWONE')] == [5, 5]


@pytest.mark.parametrize('text, pot, winner', [(NO_POSTS, '210.00', ('Cid', '208.25')),
                                               (NO_POSTS_BIG_BLIND, '180.00', ('Bob', '178.25'))])
def test_limit_hand_without_posts(converter, text, pot, winner):
    hand = converter.processHand(text)
    assert (Decimal(hand.gametype['sb']), Decimal(hand.gametype['bb'])) == (10, 20)
    assert (hand.totalpot, hand.rake) == (Decimal(pot), Decimal('1.75'))
    assert dict(hand.collectees) == dict([(winner[0], Decimal(winner[1]))])


def test_no_blinds_are_made_up_when_the_money_does_not_say_so(converter):
    with pytest.raises(PhenomToFpdb.FpdbHandPartial):
        converter.processHand(NO_POSTS.replace('$208.25', '$209.25'))
