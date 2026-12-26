#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""Merge writes some rounds with a space at the end of the tag: '<round id="PRE_FIRST_DRAW" sequence="2" >'."""

import codecs
from decimal import Decimal

import Configuration
import MergeToFpdb

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0
FILE = "regression-test-files/cash/Merge/Draw/A5-3-Draw-PL-USD-0.05-0.10-201502.fold.before.draw.txt"


def test_a_triple_draw_hand_that_ends_before_the_first_draw():
    hhc = MergeToFpdb.Merge(config, in_path=FILE, autostart=False, sitename='Merge')
    hhc.setFileType('', 'utf8')
    hhc.whole_file = codecs.open(FILE, 'r', 'utf-8').read()
    hand = hhc.processHand(hhc.whole_file)
    assert hand.gametype['category'] == 'a5_3draw'
    assert [(a[0], a[1]) for a in hand.actions['DEAL']] == [('Player4', 'calls'), ('Player5', 'raises'), ('Player2', 'folds'),
                                                           ('Player3', 'folds'), ('Player4', 'folds')]
    assert (hand.totalpot, hand.rake, hand.collectees) == (Decimal('0.35'), Decimal('0'), {'Player5': Decimal('0.35')})
