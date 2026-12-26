#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""Unibet: 'posts missed small blind' is in the pot, but no part of the player's bet."""

import codecs
from decimal import Decimal

import Configuration
import UnibetToFpdb

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0
HANDS = "regression-test-files/cash/Unibet/Flop/PLO-6max-EUR-1.00-2.00-202605.missed.small.blind.txt"


def read(which):
    text = codecs.open(HANDS, 'r', 'utf-8').read()
    hhc = UnibetToFpdb.Unibet(config, in_path='x.txt', autostart=False, sitename='Unibet')
    hhc.setFileType('', 'utf8')
    hhc.whole_file = text
    return hhc.processHand(text.split('\n\n\n')[which])


def test_raise_after_a_missed_blind():
    # raised to 30 and called 44.69: 74.69, and the missed blind of 1
    hand = read(0)
    assert (hand.totalpot, hand.rake, hand.collectees) == (Decimal('153.38'), 4, {'Player3': Decimal('149.38')})
    assert hand.stacks['Player4'] == Decimal('100') - Decimal('75.69')


def test_winner_who_missed_a_blind():
    hand = read(1)
    assert (hand.totalpot, hand.rake, hand.collectees) == (Decimal('9.68'), Decimal('0.61'), {'Player6': Decimal('9.07')})
    assert hand.stacks['Player6'] == Decimal('100') - Decimal('4.84')
