#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""Fixed limit: older file names give the bets, those of 2025 give the blinds. The hand is made up."""

from decimal import Decimal

import BovadaToFpdb
import Configuration

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0
NAME = "HH20251001-120000 - 1 - RING - $%s-$%s - HOLDEM - FIXED - TBL No.30000001.txt"
HAND = u"""Bovada Hand #4000000001 TBL#30000001 HOLDEM Fixed Limit - 2025-10-01 12:00:00
Seat 3: Big Blind ($0.95 in chips)
Seat 5: Dealer [ME] ($4.95 in chips)
Dealer [ME] : Set dealer [5]
Dealer [ME] : Small Blind $0.02
Big Blind : Big blind $0.05
*** HOLE CARDS ***
Big Blind : Card dealt to a spot [9s As]
Dealer [ME] : Card dealt to a spot [8s Js]
Dealer [ME] : Raises $0.08 to $0.10
Big Blind : Calls $0.05
*** FLOP *** [3d 2c 3c]
Big Blind : Checks
Dealer [ME] : Bets $0.05
Big Blind : Folds
Dealer [ME] : Return uncalled portion of bet $0.05
Dealer [ME] : Does not show [8s Js] (One pair)
Dealer [ME] : Hand result $0.19
*** SUMMARY ***
Total Pot($0.20)
Board [3d 2c 3c  ]
Seat+3: Big Blind Folded on the FLOP
Seat+5: Dealer $0.19 [Does not show]"""


def read(text, name):
    hhc = BovadaToFpdb.Bovada(config, in_path=name, autostart=False, sitename='Bovada')
    hhc.setFileType('', 'utf8')
    hhc.whole_file = text
    return hhc.processHand(text)


def blinds(hand):
    return [hand.gametype[k] for k in ('type', 'limitType', 'sb', 'bb')]


def test_the_blinds_in_the_name():
    hand = read(HAND, NAME % ('0.02', '0.05'))
    assert blinds(hand) == ['ring', 'fl', '0.02', '0.05']
    assert (hand.totalpot, hand.rake, hand.collectees) == (Decimal('0.20'), Decimal('0.01'), {'Hero': Decimal('0.19')})


def test_the_bets_in_the_name():
    assert blinds(read(HAND, NAME % ('0.05', '0.10'))) == ['ring', 'fl', '0.02', '0.05']


def test_blinds_that_could_also_be_bets():
    text = HAND.replace(u'Small Blind $0.02', u'Small Blind $0.05').replace(u'Big blind $0.05', u'Big blind $0.10') \
               .replace(u'Raises $0.08 to $0.10', u'Raises $0.15 to $0.20').replace(u'Calls $0.05', u'Calls $0.10') \
               .replace(u'$0.19', u'$0.38').replace(u'Pot($0.20)', u'Pot($0.40)')
    assert blinds(read(text, NAME % ('0.05', '0.10'))) == ['ring', 'fl', '0.05', '0.10']
