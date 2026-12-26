#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""Cake hands with a space in amounts of a thousand or more, and a comma before the cents."""

import codecs
from decimal import Decimal

import CakeToFpdb
import Configuration

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0
TEXT = codecs.open("regression-test-files/cash/Cake/Flop/NLHE-6max-USD-5.00-10.00-202209.space.in.thousands.txt", 'r', 'utf-8').read()


def read(text):
    hhc = CakeToFpdb.Cake(config, in_path='x.txt', autostart=False, sitename='Cake')
    hhc.setFileType('', 'utf8')
    return hhc.processHand(text)


def test_stacks():
    assert [(p[1], Decimal(p[2])) for p in read(TEXT).players] == [
        ('Player2', Decimal('883.30')), ('Player3', Decimal('1768.91')), ('Player 8', Decimal('1038.67')), ('Player10', Decimal('990'))]


def test_bets_and_wins():
    hand = read(TEXT)
    assert (hand.totalpot, hand.rake, hand.collectees) == (Decimal('95'), Decimal('2'), {'Player 8': Decimal('93')})

    # the turn bet and the rest of the hand, 1,000 higher
    text = TEXT.replace('bets $20', 'bets $1 020').replace('raises to $77,50', 'raises to $1 077,50').replace('wins $93', 'wins $2 093')
    hand = read(text)
    assert (hand.totalpot, hand.rake, hand.collectees) == (Decimal('2095'), Decimal('2'), {'Player 8': Decimal('2093')})


def test_a_fee_with_one_decimal():
    text = codecs.open("regression-test-files/tour/Cake/Flop/NLHE-USD-2-STT-201205.thousand.delimiter.txt", 'r', 'utf-8').read()
    hand = read(text.replace('\r\n', '\n').replace(u'\xa0', u' ').lstrip(u'\ufeff').split('\n\n')[0])
    assert (hand.buyin, hand.fee, hand.totalpot) == (200, 20, Decimal('1836'))
