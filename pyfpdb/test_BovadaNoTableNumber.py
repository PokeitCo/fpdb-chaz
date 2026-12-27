#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""Bovada tournament hands from 2020 that leave out the number of the table: "TBL#,"."""

from decimal import Decimal

import pytest

import BovadaToFpdb
import Configuration
from Exceptions import FpdbHandPartial

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0
FILE = 'HH20200501-120000 - [MVS] - UNKNOWN - (Unknown) - $25-$2.50 - HOLDEM - NL - Tourney No.M-20200501120000.txt'

HAND = u"""Bovada Hand #4080000001: HOLDEM Tournament #M-20200501120000 TBL#, Turbo- Level 3 (25/50) [MVS] - 2020-05-01 12:10:00 UTC
Table Info: Version: 1, Type: MVS, Stakes: 25-50, Table: 00000000-0, Buyin: $25+$2.50, TableType: UNKNOWN
Seat 4: Dealer (2,377 in chips)
Seat 6: Small Blind (2,500 in chips)
Seat 3: Big Blind (2,503 in chips)
Seat 2: UTG (945 in chips)
Seat 1: UTG+1 (1,335 in chips)
Seat 7: UTG+2 [ME] (1,350 in chips)
Seat 9: UTG+3 (2,490 in chips)
Seating Info: 4, 6, 3, 2, 1, 8, 7, 9, 5
Dealer : Set dealer [1]
Small Blind : Small Blind 25
Big Blind : Big Blind 50
*** HOLE CARDS ***
UTG+2 [ME] : Card dealt to a spot [4d Th]
UTG : Folds
UTG+1 : Folds
UTG+2 [ME] : Folds
UTG+3 : Folds
Dealer : Folds
Small Blind : Calls 25
Big Blind : Checks
*** FLOP *** [3s 2d 4c]
Small Blind : Bets 50
Big Blind : Folds
Small Blind : Return uncalled portion of bet 50
Small Blind : Does not show
Small Blind : Hand result 100
*** SUMMARY ***
Total Pot(100)
Board [3s 2d 4c]
Seat+1: Dealer Folded before the FLOP
Seat+2: Small Blind 100 [Does not show]
Seat+3: Big Blind Folded on the FLOP
Seat+4: UTG Folded before the FLOP
Seat+5: UTG+1 Folded before the FLOP
Seat+7: UTG+2 [ME] Folded before the FLOP
Seat+8: UTG+3 Folded before the FLOP"""


def read(text):
    hhc = BovadaToFpdb.Bovada(config, in_path=FILE, autostart=False, sitename='Bovada')
    hhc.setFileType('', 'utf8')
    hhc.whole_file = text
    return hhc.processHand(text)


def test_without_the_number_of_the_table():
    hand = read(HAND)
    assert (hand.tourNo, hand.buyin, hand.fee, hand.buyinCurrency) == (u'20200501120000', 2500, 250, 'USD')
    assert (hand.totalpot, hand.rake, dict(hand.collectees)) == (100, 0, {u'Seat 6': Decimal('100')})
    assert hand.tablename.strip() == u'20200501120000'


def test_with_the_number_it_is_the_same_hand():
    one, two = read(HAND), read(HAND.replace(u'TBL#,', u'TBL#3,'))
    assert two.tablename == u'20200501120000 3'
    assert (one.actions, one.players, one.totalpot) == (two.actions, two.players, two.totalpot)


def test_the_m_before_the_number_without_a_dash():
    one, two = read(HAND), read(HAND.replace(u'#M-2020', u'#M2020').replace(u'TBL#,', u'TBL#24,'))
    assert two.tourNo == u'20200501120000'
    assert two.tablename == u'20200501120000 24'
    assert (one.actions, one.players, one.totalpot, one.buyin) == (two.actions, two.players, two.totalpot, two.buyin)


def test_a_whole_hand_that_does_not_say_who_was_dealt_cards():
    one, two = read(HAND), read(HAND.replace(u'UTG+2 [ME] : Card dealt to a spot [4d Th]\n', u''))
    assert (one.actions, one.players, one.totalpot, one.rake) == (two.actions, two.players, two.totalpot, two.rake)
    with pytest.raises(FpdbHandPartial):                # neither cards nor the line that starts the hand
        read(HAND.replace(u'UTG+2 [ME] : Card dealt to a spot [4d Th]\n', u'').replace(u'*** HOLE CARDS ***\n', u''))
