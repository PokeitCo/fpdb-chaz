#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""iPoker hands from PokerTracker without a client version: is the uncalled bet in the win or not?"""

from decimal import Decimal

import Configuration
import PokerTrackerToFpdb
from Exceptions import FpdbParseError

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0

HAND = u"""GAME #3910000001 Texas Hold'em NL $0.10/$0.25 2020-04-04 01:58:29/BST
Table Table21000001
Seat 1: Player1 ($20.00 in chips)
Seat 5: Hero ($40.00 in chips) DEALER
Seat 8: Player8 ($24.35 in chips)
Player8: Post SB $0.10
Player1: Post BB $0.25
*** HOLE CARDS ***
Dealt to Hero [H4 HA]
Hero: Raise (NF) $1.00
Player8: Fold
Player1: Call $0.75
*** FLOP *** [H3 D2 DJ]
Player1: Check
Hero: Allin $39.00
Player1: Allin $19.00
*** TURN *** [SJ]
*** RIVER *** [C5]
*** SUMMARY ***
Total pot $58.10 Rake $2.00
Player1: Shows [CJ HJ] Four of a Kind, Jacks
Hero: Shows [H4 HA] Straight, Five High
Player1: wins $38.10
Hero: wins $20.00"""


def read(text):
    hhc = PokerTrackerToFpdb.PokerTracker(config, in_path='x.txt', autostart=False, sitename='PokerTracker')
    hhc.setFileType('', 'utf8')
    hhc.whole_file = text
    return hhc.processHand(text)


def test_the_uncalled_bet_is_in_the_win():
    hand = read(HAND)
    assert (hand.totalpot, hand.rake) == (Decimal('40.10'), Decimal('2.00'))
    assert dict(hand.collectees) == {'Player1': Decimal('38.10')}


def test_the_player_with_the_uncalled_bet_wins():
    hand = read(HAND.replace('Player1: wins $38.10\nHero: wins $20.00', 'Hero: wins $58.10'))
    assert (hand.totalpot, hand.rake) == (Decimal('40.10'), Decimal('2.00'))
    assert dict(hand.collectees) == {'Hero': Decimal('38.10')}


def test_the_uncalled_bet_is_not_in_the_win():
    hand = read(HAND.replace('\nHero: wins $20.00', ''))
    assert (hand.totalpot, hand.rake) == (Decimal('40.10'), Decimal('2.00'))
    assert dict(hand.collectees) == {'Player1': Decimal('38.10')}


def refused(old, new):
    assert HAND.count(old) == 1
    try:
        read(HAND.replace(old, new))
    except FpdbParseError:
        return True
    return False


def test_a_client_version_says_it_for_sure():
    assert refused('GAME #3910000001 ', 'GAME #3910000001 Version:25.9.1.14 Uncalled:Y ')


def test_amounts_that_do_not_add_up_are_refused():
    assert refused('Rake $2.00', 'Rake $1.00')
    assert refused(' Rake $2.00', '')
    assert refused('Player1: Allin $19.00\n', '')
    assert refused('Player1: Call $0.75\n', '')
