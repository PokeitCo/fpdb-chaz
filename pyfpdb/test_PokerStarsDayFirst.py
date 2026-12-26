#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""Converted PokerStars hands dated year/day/month, with a comma between the hole cards."""

from decimal import Decimal

import Configuration
import PokerStarsToFpdb

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0

# 1544905525518 is December 15, 2018, 20:25:25 UTC in milliseconds
HAND = u"""PokerStars Hand #1381544905525518: Hold'em No Limit (100000/200000) - 2018/15/12 20:25:25
Table '138' 5-max Seat #1 is the button
Seat 1: Player1 (11956428.24 in chips)
Seat 3: Player3 (64575163.74 in chips)
Player3: posts small blind 100000
Player1: posts big blind 200000
*** HOLE CARDS ***
Dealt to Player1 [7s,Kc]
Player3: calls 100000
Player1: checks
*** FLOP *** [6d 4d 7c]
Player3: checks
Player1: bets 600000
Player3: calls 600000
*** TURN *** [6d 4d 7c] [Ts]
Player3: checks
Player1: checks
*** RIVER *** [6d 4d 7c Ts] [6s]
Player3: checks
Player1: checks
*** SHOW DOWN ***
Player1 shows [7s Kc]
Player3 shows [Kd Ad]
Player1 collected 1552000 from pot
*** SUMMARY ***
Total pot 1600000 | Rake 48000
"""


def read(text):
    hhc = PokerStarsToFpdb.PokerStars(config, in_path='x.txt', autostart=False, sitename='PokerStars')
    hhc.setFileType('', 'utf8')
    return hhc.processHand(text)


def time(text):
    return read(text).startTime.strftime('%Y-%m-%d %H:%M:%S')


def test_day_before_month():
    hand = read(HAND)
    assert hand.startTime.strftime('%Y-%m-%d %H:%M:%S') == '2018-12-15 20:25:25'
    assert (hand.totalpot, hand.rake) == (Decimal('1600000'), Decimal('48000'))


def test_a_day_that_could_be_a_month():
    # 1544214325518 is December 7, 2018, 20:25:25 UTC
    assert time(HAND.replace('1544905525518', '1544214325518').replace('2018/15/12', '2018/07/12')) == '2018-12-07 20:25:25'


def test_a_hand_number_that_does_not_say_the_time_leaves_the_date_alone():
    assert time(HAND.replace('#1381544905525518', '#206478263737').replace('2018/15/12', '2018/07/12')) == '2018-07-13 00:25:25'
    assert time(HAND.replace('2018/15/12', '2018/07/12')) == '2018-07-13 00:25:25'


def test_hole_cards_with_a_comma():
    hand = read(HAND)
    assert hand.join_holecards('Player1', asList=True) == ['7s', 'Kc']
    assert read(HAND.replace('7s,Kc', '7s Kc')).join_holecards('Player1', asList=True) == ['7s', 'Kc']
