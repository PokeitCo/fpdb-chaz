#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""Converted PokerStars hands whose summary has two spaces between a name and '(big blind)'."""

import codecs
from decimal import Decimal

import Configuration
import PokerStarsToFpdb

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0
TEXT = codecs.open("regression-test-files/cash/Stars/Flop/PLO-6max-USD-2.00-5.00-202007.space.after.name.txt", 'r', 'utf-8').read()


def read(text):
    hhc = PokerStarsToFpdb.PokerStars(config, in_path='x.txt', autostart=False, sitename='PokerStars')
    hhc.setFileType('', 'utf8')
    return hhc.processHand(text)


def test_the_winner_is_the_player_at_the_table():
    hand = read(TEXT)
    assert hand.collectees == {'Player5': Decimal('82.27')}
    assert (hand.totalpot, hand.rake) == (Decimal('87.10'), Decimal('4.83'))
    assert hand.join_holecards('Player5', asList=True) == ['5c', '7d', '4c', '2s']


def test_a_name_that_really_ends_with_a_space_keeps_it():
    text = TEXT.replace('Player5  (big blind)', 'Player5 (big blind)').replace('Player5', 'Player5 ')
    assert read(text).collectees == {'Player5 ': Decimal('82.27')}
