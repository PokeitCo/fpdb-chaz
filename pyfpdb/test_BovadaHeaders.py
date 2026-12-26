#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""The names of 2026 for two games: 'HOLDEM Zone Poker' and 'OMAHA H/L'."""

import codecs
from decimal import Decimal

import BovadaToFpdb
import Configuration

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0
FOLDER = "regression-test-files/cash/Bovada/Flop/"
ZONE = "HH20260314-180000 - 1 - ZONE - $0.02-$0.05 - HOLDEM Zone Poker - NL - ZonePoker No.1.txt"
HILO = "HH20260309-230000 - 1 - RING - $2.50-$5 - OMAHA  HiLo - PL - TBL No.36000001.txt"


def read(name, which):
    text = codecs.open(FOLDER + name, 'r', 'utf-8').read()
    hhc = BovadaToFpdb.Bovada(config, in_path=name, autostart=False, sitename='Bovada')
    hhc.setFileType('', 'utf8')
    hhc.whole_file = text
    return hhc.processHand(text.split('\n\n\n')[which])


def game(hand):
    return [hand.gametype[k] for k in ('type', 'category', 'limitType', 'sb', 'bb', 'fast')]


def test_zone_poker():
    hand = read(ZONE, 0)
    assert game(hand) == ['ring', 'holdem', 'nl', '0.02', '0.05', True]
    assert (hand.totalpot, hand.rake, hand.collectees) == (Decimal('0.10'), 0, {'Seat 1': Decimal('0.10')})
    hand = read(ZONE, 1)
    assert (hand.totalpot, hand.rake, hand.collectees) == (Decimal('0.32'), Decimal('0.01'), {'Hero': Decimal('0.31')})


def test_omaha_hi_lo():
    hand = read(HILO, 0)
    assert game(hand) == ['ring', 'omahahilo', 'pl', '2.50', '5', False]
    assert (hand.totalpot, hand.rake, hand.collectees) == (10, 0, {'Hero': Decimal('10')})
    hand = read(HILO, 1)
    assert (hand.totalpot, hand.rake, hand.collectees) == (175, 1, {'Seat 4': Decimal('174')})
