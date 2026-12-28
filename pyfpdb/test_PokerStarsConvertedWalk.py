#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""Converted hands in PokerStars' layout where everybody folds to the big blind, without an 'Uncalled bet' line."""

from decimal import Decimal

import Configuration
from Exceptions import FpdbParseError
from PokerStarsToFpdb import PokerStars

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0

NAMES = u"""PokerStars Hand #3000000001: Hold'em No Limit ($0.50/$1) - 2019/01/01 12:00:00
Table '#10000001' 6-max Seat #3 is the button
Seat 1: Player1 ($105.50 in chips)
Seat 2: Hero ($97 in chips)
Seat 3: Player3 ($114.17 in chips)
Player1: posts small blind $0.50
Hero: posts big blind $1
*** HOLE CARDS ***
Dealt to Hero [8s Qs]
Player3: folds
Player1: folds
Hero: shows [8s Qs]
Hero collected $1.5 from pot
Player1: shows [3d Ts]
Player3: shows [2d 5c]
*** SUMMARY ***
Total pot $1.5 | Rake $0.00
Seat 1: Player1 (small blind) showed [3d Ts]
Seat 2: Hero (big blind) won ($1.5)
Seat 3: Player3 (button) showed [2d 5c]"""

SEATS = u"""PokerStars Zoom Hand #3000000002: Hold'em No Limit ($1/$2) - 2019/01/01 12:00:00
Table '#1000' 6-max Seat #1 is the button
Seat 1: Dealer ($126 in chips)
Seat 2: Small Blind ($129.36 in chips)
Seat 3: Big Blind ($202 in chips)
Seat 4: Hero ($262.72 in chips)
Small Blind: posts small blind $1
Big Blind: posts big blind $2
*** HOLE CARDS ***
Dealt to Hero [9d Ks]
Hero: folds
Dealer: folds
Small Blind: folds
*** SHOW DOWN ***
Big Blind: shows [Qh 6d] (high card Queen)
Big Blind collected $3 from pot
Dealer: shows [Jd 7h]
Small Blind: shows [3c 8s]
Hero: shows [9d Ks]
*** SUMMARY ***
Total pot $3 | Rake $0.00
Seat 1: Dealer (button) showed [Jd 7h]
Seat 2: Small Blind (small blind) showed [3c 8s]
Seat 3: Big Blind (big blind) collected $1
Seat 4: Hero showed [9d Ks]"""


def told(text):
    hhc = PokerStars(config, in_path='x.txt', autostart=False, sitename='PokerStars')
    hhc.setFileType('', 'utf8')
    hand = hhc.processHand(text)
    return dict((k, str(v)) for (k, v) in hand.collectees.items()), str(hand.totalpot), hand.rake


def test_names():
    assert told(NAMES) == ({'Hero': '1.00'}, '1.00', 0)


def test_smallest_stakes():
    text = NAMES.replace('$0.50', '$0.01').replace('/$1)', '/$0.02)').replace('big blind $1', 'big blind $0.02').replace('$1.5', '$0.03')
    assert told(text) == ({'Hero': '0.02'}, '0.02', 0)


def test_seats_and_only_the_win_in_the_summary():
    assert told(SEATS) == ({'Big Blind': '2'}, '2', 0)


def test_two_big_blinds():
    # A new player posted too, so the whole big blind was called: read as before
    text = NAMES.replace("*** HOLE", "Player3: posts big blind $1\n*** HOLE").replace('$1.5 from', '$2.5 from').replace('($1.5)', '($2.5)')
    assert told(text) == ({'Hero': '2.5'}, '2.50', 0)


def test_the_same_in_the_summary():
    assert told(NAMES.replace('won ($1.5)', 'collected ($1.5)')) == ({'Hero': '1.00'}, '1.00', 0)


def test_uncalled_bet_is_there():
    text = NAMES.replace('Hero: shows', 'Uncalled bet ($0.50) returned to Hero\nHero: shows').replace('$1.5 from', '$1 from').replace('won ($1.5)', 'collected ($1)')
    assert told(text) == ({'Hero': '1'}, '1.00', 0)


def test_refused_without_the_fold_of_the_small_blind():
    try:
        told(NAMES.replace('Player1: folds\n', ''))
    except FpdbParseError:
        return
    assert False


def refused(text):
    try:
        told(text)
    except FpdbParseError:
        return True
    return False


def test_refused_when_the_summary_says_something_else():
    assert refused(NAMES.replace('Total pot $1.5 |', 'Total pot $9 |'))
    assert refused(NAMES.replace('Rake $0.00', 'Rake $0.50'))
    assert refused(NAMES.replace('won ($1.5)', 'collected ($9)'))


def test_not_for_tempest_and_showtime():
    assert refused(NAMES.replace("Hold'em No", "Showtime Hold'em No"))


def test_hands_that_were_read_stay_the_same():
    # The small blind is a rake of less than a quarter here
    antes = NAMES.replace('Player1: posts small', ''.join('%s: posts the ante $0.50\n' % p for p in ('Player1', 'Hero', 'Player3')) + 'Player1: posts small')
    antes = antes.replace('$1.5 from', '$3 from').replace('$1.5 |', '$3 |').replace('won ($1.5)', 'collected ($1.90)')
    assert told(antes) == ({'Hero': '1.90'}, '2.50', Decimal('0.60'))
