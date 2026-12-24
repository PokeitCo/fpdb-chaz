#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Phenom's fixed limit stakes, its draw and stud headers and its mixed games. The names, ids and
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


# Two boards from the start. Each showdown pays half
TWO_BOARDS = """Phenom Poker Hand #00000000c001: FLO/DB ($3.00/$6.00 USD) - 2026/05/02 12:00:00 ET
Table 'Made Up 4' 6-max
Seat 1: Ann ($300.00 in chips)
Seat 2: Bob ($400.00 in chips)
Seat 5: Cid ($500.00 in chips)
Ann: posts small blind $3.00
Bob: posts big blind $6.00
*** HOLE CARDS ***
Dealt to Ann [As Ks 2d 7h]
Cid: raises $6.00 to $12.00
Ann: calls $9.00
Bob: folds
*** FIRST FLOP *** [Ah 9c 4d]
*** SECOND FLOP *** [Qs Js 3h]
Ann: bets $6.00
Cid: calls $6.00
*** FIRST TURN *** [Ah 9c 4d] [8s]
*** SECOND TURN *** [Qs Js 3h] [5c]
Ann: bets $12.00
Cid: calls $12.00
*** FIRST RIVER *** [Ah 9c 4d 8s] [Kd]
*** SECOND RIVER *** [Qs Js 3h 5c] [6d]
Ann: checks
Cid: checks
*** FIRST SHOW DOWN ***
Ann: shows [As Ks 2d 7h]
Cid: shows [Qd Qh Tc 8h]
Ann collected $32.00 from pot
*** SECOND SHOW DOWN ***
Ann: shows [As Ks 2d 7h]
Cid: shows [Qd Qh Tc 8h]
Cid collected $32.00 from pot
*** SUMMARY ***
Total pot $66.00 | Rake $2.00
Hand was run twice
FIRST Board [Ah 9c 4d 8s Kd]
SECOND Board [Qs Js 3h 5c 6d]
Seat 1: Ann showed [As Ks 2d 7h] and won ($32.00) with two pair, Aces and Kings, and lost with high card Ace
Seat 2: Bob folded before Flop
Seat 5: Cid showed [Qd Qh Tc 8h] and lost with a pair of Queens, and won ($32.00) with three of a kind, Queens
"""

# The last bet is not called, and no line says so
SUPER_STUD = """Phenom Poker Hand #00000000c002: Super 7 Card Stud Hi/Lo Limit ($20.00/$40.00 USD) - 2026/05/02 12:00:00 ET
Table 'Made Up 5' 6-max
Seat 1: Ann ($300.00 in chips)
Seat 2: Bob ($400.00 in chips)
Seat 5: Cid ($500.00 in chips)
Ann: posts the ante $3.00
Bob: posts the ante $3.00
Cid: posts the ante $3.00
*** 3rd STREET ***
Dealt to Ann [Ac 3d 5h Kc Qd]
Bob: brings in for $5.00
Cid: raises $15.00 to $20.00
Ann: calls $20.00
Bob: folds
Ann: discards 2 cards [Kc Qd]
Cid: discards 2 cards
*** 4th STREET ***
Dealt to Ann [Ac 5h] [3d 8s]
Ann: bets $20.00
Cid: calls $20.00
*** 5th STREET ***
Dealt to Ann [Ac 5h] [3d 8s 2c]
Ann: bets $40.00
Cid: calls $40.00
*** 6th STREET ***
Dealt to Ann [Ac 5h] [3d 8s 2c Jh]
Ann: bets $40.00
Cid: folds
Ann collected $171.00 from pot
*** SUMMARY ***
Total pot $214.00 | Rake $3.00
Seat 1: Ann collected ($171.00)
Seat 2: Bob folded on the 3rd Street
Seat 5: Cid folded on the 6th Street
"""

SUPER_RAZZ = """Phenom Poker Hand #00000000c003: Super 2-7 Razz Limit ($20.00/$40.00 USD) - 2026/05/02 12:00:00 ET
Table 'Made Up 5' 6-max
Seat 1: Ann ($300.00 in chips)
Seat 2: Bob ($400.00 in chips)
Seat 5: Cid ($500.00 in chips)
Ann: posts the ante $3.00
Bob: posts the ante $3.00
Cid: posts the ante $3.00
*** 3rd STREET ***
Dealt to Ann [Ac 3d 5h Kc Qd]
Bob: brings in for $5.00
Cid: raises $15.00 to $20.00
Ann: folds
Bob: calls $15.00
Bob: discards 2 cards
Cid: discards 2 cards
*** 4th STREET ***
Bob: checks
Cid: checks
*** 5th STREET ***
Bob: checks
Cid: checks
*** 6th STREET ***
Bob: checks
Cid: checks
*** RIVER ***
Dealt to Ann [Ac 3d 5h Kc] [Qd]
Bob: bets $40.00
Cid: calls $40.00
*** SHOW DOWN ***
Bob: shows [2c 3c 4d 5d 7h Kh Ks]
Cid: shows [2d 3h 4h 6c 8c Td Th]
Bob collected $127.00 from pot
*** SUMMARY ***
Total pot $129.00 | Rake $2.00
Seat 1: Ann folded on the 3rd Street
Seat 2: Bob showed [2c 3c 4d 5d 7h Kh Ks] and won with 7,5,4,3,2 low
Seat 5: Cid showed [2d 3h 4h 6c 8c Td Th] and lost with 8,6,4,3,2 low
"""

ARCHIE = """Phenom Poker Hand #00000000c004: Archie 6s Hi/Lo Limit ($10.00/$20.00 USD) - 2026/05/02 12:00:00 ET
Table 'Made Up 6' 6-max
Seat 1: Ann ($300.00 in chips)
Seat 2: Bob ($400.00 in chips)
Ann: posts small blind $10.00
Bob: posts big blind $20.00
*** DEALING HANDS ***
Dealt to Ann [As 2d 3c 8h Kd]
Ann: raises $20.00 to $40.00
Bob: calls $20.00
*** FIRST DRAW ***
Bob: discards 3 cards
Ann: discards 1 card [Kd]
Bob: draws 3 cards
Ann: draws [Qc]
Dealt to Ann [As 2d 3c 8h Qc]
Bob: checks
Ann: bets $20.00
Bob: calls $20.00
*** SECOND DRAW ***
Bob: discards 1 card
Ann: discards 1 card [Qc]
Bob: draws 1 card
Ann: draws [6h]
Dealt to Ann [As 2d 3c 8h 6h]
Bob: checks
Ann: bets $40.00
Bob: calls $40.00
*** THIRD DRAW ***
Bob: stands pat
Ann: stands pat
Bob: checks
Ann: checks
*** SHOW DOWN ***
Bob: shows [9s 9d 9c 4h 4d]
Ann: shows [As 2d 3c 8h 6h]
Bob collected $99.00 from pot
Ann collected $99.00 from pot
*** SUMMARY ***
Total pot $200.00 | Rake $2.00
Seat 1: Ann showed [As 2d 3c 8h 6h] and won with Lo: 8,6,3,2,A
Seat 2: Bob showed [9s 9d 9c 4h 4d] and won with Hi: a full house, Nines full of Fours
"""

DRAMAHA = """Phenom Poker Hand #00000000c005: Dramaha Badugi Limit ($10.00/$20.00 USD) - 2026/05/02 12:00:00 ET
Table 'Made Up 6' 6-max
Seat 1: Ann ($300.00 in chips)
Seat 2: Bob ($400.00 in chips)
Ann: posts small blind $10.00
Bob: posts big blind $20.00
*** HOLE CARDS ***
Dealt to Ann [As 2d 3c Kh Kd]
Ann: raises $20.00 to $40.00
Bob: calls $20.00
*** FLOP *** [Ks 9d 4c]
Bob: checks
Ann: bets $20.00
Bob: calls $20.00
Bob: stands pat
Ann: discards 2 cards [Kh Kd]
Ann: draws [4h 7h]
Dealt to Ann [As 2d 3c 4h 7h]
*** TURN *** [Ks 9d 4c] [5s]
Bob: checks
Ann: bets $40.00
Bob: calls $40.00
*** RIVER *** [Ks 9d 4c 5s] [Jc]
Bob: checks
Ann: checks
*** SHOW DOWN ***
Bob: shows [9h 9s Jd 6c 6d]
Ann: shows [As 2d 3c 4h 7h]
Bob collected $99.00 from pot
Ann collected $99.00 from pot
*** SUMMARY ***
Total pot $200.00 | Rake $2.00
Board [Ks 9d 4c 5s Jc]
Seat 1: Ann showed [As 2d 3c 4h 7h] and won with Badugi: a badugi 4,3,2,A
Seat 2: Bob showed [9h 9s Jd 6c 6d] and won with Hi: three of a kind, Nines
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


@pytest.mark.parametrize('name, category, limit', [('FLO/DB', 'omahahi', 'fl'), ('6 Card PLO/DB', '6_omahahi', 'pl')])
def test_two_boards(converter, name, category, limit):
    text = TWO_BOARDS.replace('FLO/DB', name)
    if name.startswith('6'):
        text = text.replace('2d 7h]', '2d 7h 3c 4c]').replace('Tc 8h]', 'Tc 8h 5d 6h]')
    hand = converter.processHand(text)
    assert (hand.gametype['category'], hand.gametype['limitType'], hand.gametype['split']) == (category, limit, True)
    assert (Decimal(hand.gametype['sb']), Decimal(hand.gametype['bb'])) == (3, 6)
    assert (hand.totalpot, hand.rake) == (66, 2)
    assert dict(hand.collectees) == {'Ann': 32, 'Cid': 32}
    assert [len(hand.actions[street]) for street in ('PREFLOP', 'FLOP', 'TURN', 'RIVER')] == [3, 2, 2, 2]
    assert (hand.board['RIVER1'], hand.board['RIVER2']) == (['Kd'], ['6d'])


def test_super_stud(converter):
    hand = converter.processHand(SUPER_STUD)
    assert (hand.gametype['category'], hand.gametype['limitType']) == ('sstudhilo', 'fl')
    assert (hand.totalpot, hand.rake, dict(hand.collectees)) == (174, 3, {'Ann': 171})
    # The three cards kept, the open one last, then a card a street
    assert hand.join_holecards('Ann', asList=True)[:6] == ['Ac', '5h', '3d', '8s', '2c', 'Jh']


def test_super_razz_folded_before_the_discard(converter):
    hand = converter.processHand(SUPER_RAZZ)
    assert (hand.gametype['category'], hand.gametype['limitType']) == ('s27_razz', 'fl')
    assert (hand.totalpot, hand.rake, dict(hand.collectees)) == (129, 2, {'Bob': 127})
    assert [len(hand.actions[street]) for street in ('THIRD', 'FOURTH', 'SEVENTH')] == [4, 2, 2]
    assert hand.join_holecards('Ann', asList=True)[:5] == ['Ac', '3d', '5h', 'Kc', 'Qd']
    assert hand.join_holecards('Cid', asList=True) == ['2d', '3h', '4h', '6c', '8c', 'Td', 'Th']


@pytest.mark.parametrize('name, category', [('Archie 6s Hi/Lo', 'archie'), ('Badacey', 'badacey')])
def test_triple_draws(converter, name, category):
    hand = converter.processHand(ARCHIE.replace('Archie 6s Hi/Lo', name))
    assert (hand.gametype['category'], hand.gametype['limitType']) == (category, 'fl')
    assert (hand.totalpot, hand.rake, dict(hand.collectees)) == (200, 2, {'Ann': 99, 'Bob': 99})
    assert sorted(hand.join_holecards('Ann', asList=True, street='DRAWTWO')) == ['2d', '3c', '6h', '8h', 'As']


@pytest.mark.parametrize('name, category', [('Dramaha Badugi', 'dramadugi'), ('Dramaha 2-7', 'drawmaha'),
                                            ('Dramaha High', 'drawmaha')])
def test_dramaha(converter, name, category):
    hand = converter.processHand(DRAMAHA.replace('Dramaha Badugi', name))
    assert (hand.gametype['category'], hand.gametype['limitType']) == (category, 'fl')
    assert (hand.totalpot, hand.rake, dict(hand.collectees)) == (200, 2, {'Ann': 99, 'Bob': 99})
    assert [hand.board[street] for street in hand.communityStreets] == [['Ks', '9d', '4c'], ['5s'], ['Jc']]
    assert [act[1] for act in hand.actions['DRAWONE']] == ['checks', 'bets', 'calls']
    assert [act[1] for act in hand.actions['DRAWTWO']] == ['stands pat', 'discards', 'checks', 'bets', 'calls']
    assert sorted(hand.join_holecards('Ann', asList=True, street='DRAWTWO')) == ['2d', '3c', '4h', '7h', 'As']


def test_stud_hi_lo_regular(converter):
    text = RAZZ_27.replace('2-7 Razz', '7 Card Stud Hi/Lo Regular')
    hand = converter.processHand(text)
    assert (hand.gametype['category'], hand.gametype['limitType']) == ('studhlreg', 'fl')
    assert hand.totalpot == Decimal('3.00')
