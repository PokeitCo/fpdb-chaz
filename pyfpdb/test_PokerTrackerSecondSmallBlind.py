#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""iPoker hands exported from PokerTracker in which a new player posts a small blind."""

from decimal import Decimal

import Configuration
import PokerTrackerToFpdb

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0

HAND = u"""GAME #1000000001 Version:25.9.1.14 Uncalled:Y Omaha PL €0.25/€0.50 2026-03-13 21:14:14/GMT
Table Info: Size: 6, Blinds: 0.25/0.50
Table Anytown, 500000001
Seat 1: Player1 (€34.25 in chips)  DEALER
Seat 3: Player3 (€58.28 in chips)
Seat 5: Player5 (€92.87 in chips)
Seat 6: Player6 (€91.89 in chips)
Seat 8: Player8 (€50.00 in chips)
Seat 10: Player10 (€40.00 in chips)
Player3: Post SB €0.25
Player5: Post BB €0.50
Player10: Post SB €0.25
*** HOLE CARDS ***
Dealt to Player8 [S10 D4 CJ SQ]
Player6: Fold
Player8: Fold
Player10: Call €0.25
Player1: Fold
Player3: Fold
Player5: Check
*** FLOP *** [C8 C6 DQ]
Player5: Check
Player10: Check
*** TURN *** [DA]
Player5: Check
Player10: Check
*** RIVER *** [H4]
Player5: Check
Player10: Check
*** SUMMARY ***
Total pot €1.17 Rake €0.08
Player10: Shows [SJ S4 H3 C3] One Pair, Fours
Player5: Shows [H6 SK C2 CK] One Pair, Kings
Player5: wins €1.17
"""


def read(text):
    hhc = PokerTrackerToFpdb.PokerTracker(config, in_path='x.txt', autostart=False, sitename='PokerTracker')
    hhc.setFileType('', 'utf8')
    return hhc.processHand(text)


def blinds(hand):
    return [action[:2] for action in hand.actions['BLINDSANTES']]


def test_a_small_blind_alone_counts_towards_the_call():
    hand = read(HAND)
    assert blinds(hand) == [('Player3', 'small blind'), ('Player10', 'small blind'), ('Player5', 'big blind')]
    # the rake is what the hand says
    assert (hand.totalpot, hand.rake) == (Decimal('1.25'), Decimal('0.08'))


def test_a_small_blind_next_to_a_big_blind_is_dead():
    text = HAND.replace(u'Player10: Post SB €0.25\n', u'Player10: Post SB €0.25\nPlayer10: Post BB €0.50\n')
    text = text.replace(u'Player10: Call €0.25', u'Player10: Check').replace(u'1.17', u'1.42')
    hand = read(text)
    assert ('Player10', 'secondsb') in blinds(hand)
    assert (hand.totalpot, hand.rake) == (Decimal('1.50'), Decimal('0.08'))
