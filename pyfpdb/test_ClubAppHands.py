#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Hands from club apps (PokerMaster, PokerBros, SupremaPoker, MPLPoker, ClubGG) that
used to be refused. The names, ids and amounts are made up.

Run with:  python -m pytest test_ClubAppHands.py
"""

from __future__ import unicode_literals

import pytest

import Configuration
import DerivedStats
import PokerStarsToFpdb
from decimal_wrapper import Decimal

# Bet and dealt twice from the flop. Antes and blinds come to $80 for everybody
TWICE_BOMB_POT = """PokerMaster Hand #1000000000000001: Omaha Pot Limit ($10/$20 USD) - 2020/04/01 12:00:00 UTC
Table 'made up one two' 6-max Seat #2 is the button
Seat 1: Ann ($2100 in chips)
Seat 2: Bob ($1600 in chips)
Seat 3: Cid ($2300 in chips)
Seat 4: Dee ($2400 in chips)
Seat 5: Eve ($2500 in chips)
Cid: posts the ante $70
Dee: posts the ante $60
Eve: posts the ante $80
Ann: posts the ante $80
Bob: posts the ante $80
Cid: posts small blind $10
Dee: posts big blind $20
*** HOLE CARDS ***
Dealt to Cid [2c 3c 4d 5d]
*** FIRST FLOP *** [Ah Kh 7c]
Cid: checks
Dee: checks
Eve: checks
Ann: checks
Bob: bets $400
Cid: folds
Dee: folds
Eve: folds
Ann: calls $400
*** FIRST TURN *** [Ah Kh 7c] [8d]
Ann: bets $1200
Bob: calls $1120 and is all-in
Uncalled bet ($80) returned to Ann
*** FIRST RIVER *** [Ah Kh 7c 8d] [2s]
*** SECOND FLOP *** [Jh Th 6c]
*** SECOND TURN *** [Jh Th 6c] [9d]
*** SECOND RIVER *** [Jh Th 6c 9d] [2h]
*** SHOW DOWN ***
Ann: shows [As Ks 9s 9c] (two pair, Aces and Kings)
Bob: shows [Ad Kd Qs Jc] (two pair, Aces and Jacks)
Ann collected $1700 from pot
Bob collected $1700 from pot
*** SUMMARY ***
Total pot $3440 | Rake $40
Hand was run twice
FIRST Board [Ah Kh 7c 8d 2s]
SECOND Board [Jh Th 6c 9d 2h]
Seat 1: Ann showed [As Ks 9s 9c] and won ($1700)
Seat 2: Bob (button) showed [Ad Kd Qs Jc] and won ($1700)
Seat 3: Cid (small blind) folded on the Flop
Seat 4: Dee (big blind) folded on the Flop
Seat 5: Eve folded on the Flop (didn't bet)
"""

# The same, won without a showdown
TWICE_FOLDED = """PokerMaster Hand #1000000000000002: Omaha Pot Limit ($10/$20 USD) - 2020/04/01 12:01:00 UTC
Table 'made up one two' 6-max Seat #4 is the button
Seat 1: Ann ($2100 in chips)
Seat 2: Bob ($2200 in chips)
Seat 3: Cid ($2300 in chips)
Seat 4: Dee ($2400 in chips)
Seat 5: Eve ($2500 in chips)
Eve: posts the ante $70
Ann: posts the ante $60
Bob: posts the ante $80
Cid: posts the ante $80
Dee: posts the ante $80
Eve: posts small blind $10
Ann: posts big blind $20
*** HOLE CARDS ***
Dealt to Cid [2c 3c 4d 5d]
*** FIRST FLOP *** [Ah Kh 7c]
Eve: bets $100
Ann: calls $100
Bob: folds
Cid: folds
Dee: folds
*** FIRST TURN *** [Ah Kh 7c] [8d]
Eve: checks
Ann: checks
*** FIRST RIVER *** [Ah Kh 7c 8d] [2s]
Eve: checks
Ann: bets $500
Eve: folds
Uncalled bet ($500) returned to Ann
*** SECOND FLOP *** [Jh Th 6c]
*** SECOND TURN *** [Jh Th 6c] [9d]
*** SECOND RIVER *** [Jh Th 6c 9d] [2h]
Ann collected $570 from pot
*** SUMMARY ***
Total pot $600 | Rake $30
Hand was run twice
FIRST Board [Ah Kh 7c 8d 2s]
SECOND Board [Jh Th 6c 9d 2h]
Seat 1: Ann (big blind) collected ($570)
Seat 2: Bob folded on the Flop (didn't bet)
Seat 3: Cid folded on the Flop (didn't bet)
Seat 4: Dee (button) folded on the Flop (didn't bet)
Seat 5: Eve (small blind) folded on the River
"""

# Raised before the flop, then bet and dealt twice from the flop
TWICE_RAISED = """PokerMaster Hand #1000000000000007: Omaha Pot Limit ($10/$20 USD) - 2020/04/01 12:06:00 UTC
Table 'made 10/20 up' 6-max Seat #3 is the button
Seat 1: Ann ($2100 in chips)
Seat 2: Bob ($2200 in chips)
Seat 3: Cid ($2300 in chips)
Seat 4: Dee ($2000 in chips)
Seat 5: Eve ($2500 in chips)
Dee: posts the ante $6
Eve: posts the ante $6
Ann: posts the ante $6
Bob: posts the ante $6
Cid: posts the ante $6
Dee: posts small blind $10
Eve: posts big blind $20
*** HOLE CARDS ***
Dealt to Cid [2c 3c 4d 5d]
Ann: folds
Bob: raises $70 to $90
Cid: folds
Dee: folds
Eve: calls $70
*** FIRST FLOP *** [Ah Kh 7c]
Eve: checks
Bob: checks
*** FIRST TURN *** [Ah Kh 7c] [8d]
Eve: bets $200
Bob: calls $200
*** FIRST RIVER *** [Ah Kh 7c 8d] [2s]
Eve: bets $600
Bob: calls $600
*** SECOND FLOP *** [Jh Th 6c]
*** SECOND TURN *** [Jh Th 6c] [9d]
*** SECOND RIVER *** [Jh Th 6c 9d] [2h]
*** SHOW DOWN ***
Bob: shows [As Ks 9s 9c] (a pair of Aces)
Eve: shows [Ad Kd Qs Jc] (a pair of Aces)
Eve collected $880 from pot
Bob collected $880 from pot
*** SUMMARY ***
Total pot $1820 | Rake $60
Hand was run twice
FIRST Board [Ah Kh 7c 8d 2s]
SECOND Board [Jh Th 6c 9d 2h]
Seat 1: Ann folded before Flop (didn't bet)
Seat 2: Bob showed [As Ks 9s 9c] and won ($880)
Seat 3: Cid (button) folded before Flop (didn't bet)
Seat 4: Dee (small blind) folded before Flop
Seat 5: Eve (big blind) showed [Ad Kd Qs Jc] and won ($880)
"""

# Nobody posts the small blind; the summary names two blinds for one player
NO_SMALL_BLIND = """PokerMaster Hand #1000000000000003: Omaha Pot Limit ($10/$20 USD) - 2020/04/01 12:02:00 UTC
Table 'made_up_10' 6-max Seat #3 is the button
Seat 1: pp1001 ($2100 in chips)
Seat 2: pp1002 ($2200 in chips)
Seat 3: pp1003 ($2300 in chips)
Seat 5: pp1004 ($2400 in chips)
# {"gt":"PLO","tn":"made_up_10","tid":1,"pn":{"0":"Ann","1":"Bob","2":"Cid","4":"Dee"},"pids":{"0":1001,"1":1002,"2":1003,"4":1004}}
pp1004: posts big blind $20
*** HOLE CARDS ***
Dealt to pp1002 [2c 3c 4d 5d]
pp1001: raises $30 to $50
pp1002: folds
pp1003: calls $50
pp1004: calls $30
*** FLOP *** [Ah Kh 7c]
pp1004: checks
pp1001: bets $80
pp1003: calls $80
pp1004: raises $320 to $400
pp1001: folds
pp1003: folds
Uncalled bet ($320) returned to pp1004
pp1004 collected $370.50 from pot
*** SUMMARY ***
Total pot $390 | Rake $19.50
Board [Ah Kh 7c]
Seat 1: pp1001 folded on the Flop
Seat 2: pp1002 folded before Flop (didn't bet)
Seat 3: pp1003 (button) folded on the Flop
Seat 5: pp1004 (big blind) (small blind) collected ($370.50)
"""

# The same, with nothing to win
WALK = """PokerMaster Hand #1000000000000004: Omaha Pot Limit ($3/$6 USD) - 2020/04/01 12:03:00 UTC
Table 'made_up_3' 6-max Seat #2 is the button
Seat 1: pp1001 ($2100 in chips)
Seat 2: pp1002 ($2200 in chips)
Seat 6: pp1003 ($2300 in chips)
pp1003: posts big blind $6
*** HOLE CARDS ***
Dealt to pp1001 [2c 3c 4d 5d]
pp1001: folds
pp1002: folds
Uncalled bet ($6) returned to pp1003
*** SUMMARY ***
Total pot $0 | Rake $0
Seat 1: pp1001 folded before Flop (didn't bet)
Seat 2: pp1002 (button) folded before Flop (didn't bet)
Seat 6: pp1003 (big blind) (small blind) collected ($0)
"""

# 'Bomb Pot' in the header, and the rake so far on every street line
BOMB_POT = """SupremaPoker Hand #1000005:  Bomb Pot 6 Card Omaha Pot Limit (¥2/¥4 CNY) - 2025/04/01 12:04:00 UTC
Table 'AAAA:made,Table:up one' 8-max Seat #3 is the button
Seat 1: 90001 (¥2100 in chips)
Seat 2: Bob (¥2200 in chips)
Seat 3: Cid (¥2300 in chips)
Seat 4: Dee (¥70 in chips)
90001: posts the ante ¥10
Bob: posts the ante ¥10
Cid: posts the ante ¥10
Dee: posts the ante ¥10
*** HOLE CARDS ***
*** FLOP *** [Ah Kh 7c] {Rake: ¥0}
Dee: checks
90001: checks
Bob: checks
Cid: checks
*** TURN *** [Ah Kh 7c] [8d] {Rake: ¥0}
Dee: bets ¥20
90001: folds
Bob: calls ¥20
Cid: folds
*** RIVER *** [Ah Kh 7c 8d] [2s] {Rake: ¥0}
Dee: bets ¥40 and is all-in
Bob: calls ¥40
*** SHOW DOWN ***
Dee: mucks hand
Bob: mucks hand
Dee collected ¥76 from pot
Bob collected ¥76 from pot
*** SUMMARY ***
Total pot ¥160 | Rake ¥8
Board [Ah Kh 7c 8d 2s]
Seat 1: 90001 (big blind) folded on the Turn
Seat 2: Bob showed [As Ks 9s 9c 3h 4h]
Seat 3: Cid (button) folded on the Turn
Seat 4: Dee (small blind) showed [Ad Kd Qs Jc 5h 6h]
"""

# The summary leaves out one of the two winners, who mucked
MUCKED_WINNER = """SupremaPoker Hand #1000006:  5 Card Omaha Pot Limit (¥2/¥4 CNY) - 2025/04/01 12:05:00 UTC
Table 'AAAA:12345,Table:up one' 8-max Seat #5 is the button
Seat 3: Cid (¥2100 in chips)
Seat 4: Dee (¥2200 in chips)
Seat 5: Eve (¥2300 in chips)
Seat 6: Fay (¥2400 in chips)
Seat 7: Gus (¥2500 in chips)
Fay: posts small blind ¥2
Gus: posts big blind ¥4
*** HOLE CARDS ***
Dealt to Cid [As Ks 9s 9c 3h]
Cid: raises ¥8 to ¥12
Dee: folds
Eve: folds
Fay: folds
Gus: calls ¥8
*** FLOP *** [Ah Kh 7c] {Rake: ¥0}
Gus: checks
Cid: checks
*** TURN *** [Ah Kh 7c] [8d] {Rake: ¥0}
Gus: checks
Cid: checks
*** RIVER *** [Ah Kh 7c 8d] [2s] {Rake: ¥0}
Gus: bets ¥16
Cid: calls ¥16
*** SHOW DOWN ***
Gus: mucks hand
Cid: shows [As Ks 9s 9c 3h] (two pair, Aces and Kings)
Gus collected ¥27 from pot
Cid collected ¥27 from pot
*** SUMMARY ***
Total pot ¥58 | Rake ¥4
Board [Ah Kh 7c 8d 2s]
Seat 3: Cid showed [As Ks 9s 9c 3h] and won (¥27) with two pair, Aces and Kings
Seat 4: Dee folded before Flop (didn't bet)
Seat 5: Eve (button) folded before Flop (didn't bet)
Seat 6: Fay (small blind) folded before Flop
Seat 7: Gus (big blind) showed [Ad Kd Qs Jc 5h]
"""

# One player 'collected' nothing
WON_NOTHING = """ClubGG Hand #1000008:  5 Card Omaha Pot Limit (¥2/¥4 CNY) - 2025/04/01 12:05:00 UTC
Table 'AAAA:12345,Table:up one' 8-max Seat #5 is the button
Seat 3: Cid (¥2100 in chips)
Seat 4: Dee (¥2200 in chips)
Seat 5: Eve (¥2300 in chips)
Seat 6: Fay (¥2400 in chips)
Seat 7: Gus (¥2500 in chips)
Fay: posts small blind ¥2
Gus: posts big blind ¥4
*** HOLE CARDS ***
Dealt to Cid [As Ks 9s 9c 3h]
Cid: raises ¥8 to ¥12
Dee: folds
Eve: folds
Fay: folds
Gus: calls ¥8
*** FLOP *** [Ah Kh 7c] {Rake: ¥0}
Gus: checks
Cid: checks
*** TURN *** [Ah Kh 7c] [8d] {Rake: ¥0}
Gus: checks
Cid: checks
*** RIVER *** [Ah Kh 7c 8d] [2s] {Rake: ¥0}
Gus: bets ¥16
Cid: calls ¥16
*** SHOW DOWN ***
Gus: mucks hand
Cid: shows [As Ks 9s 9c 3h] (two pair, Aces and Kings)
Gus collected ¥58 from pot
Cid collected ¥0 from pot
*** SUMMARY ***
Total pot ¥54 | Rake ¥4
Board [Ah Kh 7c 8d 2s]
Seat 3: Cid showed [As Ks 9s 9c 3h] and won (¥27) with two pair, Aces and Kings
Seat 4: Dee folded before Flop (didn't bet)
Seat 5: Eve (button) folded before Flop (didn't bet)
Seat 6: Fay (small blind) folded before Flop
Seat 7: Gus (big blind) showed [Ad Kd Qs Jc 5h]
"""



@pytest.fixture(scope='module')
def read():
    config = Configuration.Config(file='HUD_config.test.xml')
    config.get_site_id = lambda name: 0

    def read(text):
        hhc = PokerStarsToFpdb.PokerStars(config, in_path='-', autostart=False, sitename='PokerStars')
        hhc.setFileType('', 'utf8')
        return hhc.processHand(text)
    return read


def won(hand):
    return dict((player, Decimal(amount)) for player, amount in hand.collectees.items())


@pytest.mark.parametrize('text, pot, rake, winners', [
    (TWICE_BOMB_POT, '3440', '40', {'Ann': '1700', 'Bob': '1700'}),
    (TWICE_FOLDED, '600', '30', {'Ann': '570'}),
    (TWICE_RAISED, '1820', '60', {'Bob': '880', 'Eve': '880'}),
    (NO_SMALL_BLIND, '390', '19.50', {'pp1004': '370.50'}),
    (WALK, '0', '0', {'pp1003': '0'}),
    (BOMB_POT, '160', '8', {'Dee': '76', 'Bob': '76'}),
    (MUCKED_WINNER, '58', '4', {'Gus': '27', 'Cid': '27'}),
    (WON_NOTHING, '58', '4', {'Gus': '54', 'Cid': '0'}),
], ids=['twice, bomb pot', 'twice, folded', 'twice, raised', 'no small blind', 'walk', 'bomb pot', 'mucked winner', 'won nothing'])
def test_pot_rake_and_winners(read, text, pot, rake, winners):
    hand = read(text)
    assert (hand.totalpot, hand.rake) == (Decimal(pot), Decimal(rake))
    assert won(hand) == dict((player, Decimal(amount)) for player, amount in winners.items())


def test_both_boards_and_the_bets_are_kept(read):
    hand = read(TWICE_BOMB_POT)
    assert hand.runItTimes == 2
    assert (hand.board['RIVER1'], hand.board['RIVER2']) == (['2s'], ['2h'])
    assert [len(hand.actions[street]) for street in ('PREFLOP', 'FLOP', 'TURN', 'RIVER')] == [0, 9, 2, 0]


@pytest.mark.parametrize('text, seen', [(TWICE_FOLDED, 5), (TWICE_BOMB_POT, 5), (BOMB_POT, 4), (TWICE_RAISED, 2)])
def test_everybody_who_paid_the_ante_sees_the_flop_of_a_bomb_pot(read, text, seen):
    hand = read(text)
    hand.dbid_pids = dict((player[1], player[0]) for player in hand.players)
    stats = DerivedStats.DerivedStats()
    stats.getStats(hand)
    assert stats.getHands()['playersAtStreet1'] == seen
