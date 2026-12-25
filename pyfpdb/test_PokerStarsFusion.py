#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""PokerStars' Fusion: two cards, a third on the flop, a fourth on the turn, and then ranked as Omaha."""

import codecs

import pytest

import Configuration
import DerivedStats
import PokerStarsToFpdb
from Exceptions import FpdbParseError

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0
TOUR = codecs.open("regression-test-files/tour/Stars/Flop/Fusion-6max-USD-MTT-200-202009.txt", 'r', 'utf-8').read()
CASH = codecs.open("regression-test-files/cash/Stars/Flop/Fusion-6max-USD-2.50-5.00-201811.game.not.named.txt", 'r', 'utf-8').read().split('\n\n\n')


def read(text):
    hhc = PokerStarsToFpdb.PokerStars(config, in_path='x.txt', autostart=False, sitename='PokerStars')
    hhc.setFileType('', 'utf8')
    return hhc.processHand(text)


def stats(text):
    hand = read(text)
    hand.dbid_pids, hand.dbid_hands = dict((p[1], p[1]) for p in hand.players), 1
    hand.tourneysPlayersIds = hand.dbid_pids
    hand.stats.getStats(hand)
    return hand, dict(((s[1], s[2]), s[5:]) for s in hand.stats.getHandsStove())


def test_game():
    for text, kind, currency in ((TOUR, 'tour', 'T$'), (CASH[0], 'ring', 'USD'), (CASH[1], 'ring', 'USD')):
        g = read(text).gametype
        assert (g['type'], g['base'], g['category'], g['limitType'], g['currency']) == (kind, 'hold', 'fusion', 'pl', currency)


def test_cards_that_came_later_belong_to_the_hand():
    assert read(TOUR).join_holecards(u'Hero', asList=True) == ['9s', 'Kh', '2d', 'Ac']
    assert read(TOUR).join_holecards(u'Player3', asList=True) == ['3d', '4d', '5c', '4c']
    assert read(CASH[1]).join_holecards(u'Hero', asList=True) == ['Ad', 'Ts', 'Jh', '0x']
    hand = read(CASH[0])
    assert hand.board['FLOP'] + hand.board['TURN'] + hand.board['RIVER'] == ['Ac', '5h', 'Ad', '9h', 'Ts']


def test_a_game_without_a_name_needs_two_cards_dealt():
    for cards in ('[Jh Th 8c Ah]', '[Jh]'):
        with pytest.raises(FpdbParseError):
            read(CASH[0].replace('HOLE CARDS ***\nDealt to Hero [Jh Th]', 'HOLE CARDS ***\nDealt to Hero ' + cards))


def test_strength_on_each_street():
    if DerivedStats.pokereval is None or not hasattr(DerivedStats.pokereval, 'winners'):
        return
    hand, stove = stats(TOUR)
    # Two of your own cards: the flush on the board isn't Hero's
    assert [stove[(u'Hero', s)][0] for s in range(4)] == [1, 3, 3, 4]
    assert [stove[(u'Player3', s)][0] for s in range(4)] == [1, 3, 7, 7]
    assert hand.collectees == {u'Player3': 19800}


ALL_IN = """PokerStars Hand #190000000003:   Pot Limit ($2.50/$5.00 USD) - 2018/11/22 23:11:30 EET [2018/11/22 16:11:30 ET]
Table 'Testudo' 6-max Seat #4 is the button
Seat 3: Player1 ($100 in chips) 
Seat 4: Hero ($100 in chips) 
Hero: posts small blind $2.50
Player1: posts big blind $5
*** HOLE CARDS ***
Dealt to Hero [As Ah]
Hero: raises $10 to $15
Player1: calls $10
*** FLOP *** [Ac 5h 9d]
Dealt to Hero [As Ah] [8c]
%s*** TURN *** [Ac 5h 9d] [9h]
Dealt to Hero [As Ah 8c] [2c]
%s*** RIVER *** [Ac 5h 9d 9h] [Ts]
*** SHOW DOWN ***
Player1: shows [9s 9c 3d 4d] (four of a kind, Nines)
Hero: shows [As Ah 8c 2c] (a full house, Aces full of Nines)
Player1 collected $198.50 from pot
*** SUMMARY ***
Total pot $200 | Rake $1.50 
Board [Ac 5h 9d 9h Ts]
Seat 3: Player1 (big blind) showed [9s 9c 3d 4d] and won ($198.50) with four of a kind, Nines
Seat 4: Hero (button) (small blind) showed [As Ah 8c 2c] and lost with a full house, Aces full of Nines
"""
CHECKS = "Player1: checks \nHero: checks \n"
BET = "Player1: bets $85 and is all-in\nHero: calls $85 and is all-in\n"


def test_all_in_ev_only_when_all_cards_are_dealt():
    if DerivedStats.pokereval is None or not hasattr(DerivedStats.pokereval, 'winners'):
        return
    ev = lambda text: stats(text)[0].stats.getHandsPlayers()[u'Hero']
    # On the turn only the last ace wins, one card of 40
    turn = ev(ALL_IN % (CHECKS, BET))
    assert round(turn['allInEV']) == round(19850 / 40. - 10000)
    # On the flop another card comes for each player: the result counts
    flop = ev(ALL_IN % (BET, ''))
    assert (flop['totalProfit'], flop['allInEV']) == (-10000, -10000)
