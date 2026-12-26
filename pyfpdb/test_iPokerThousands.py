#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""iPoker hands whose amounts over 1,000 have a piece of HTML for the space: 1<span>&nbsp;</span>756,52."""

import codecs
from decimal import Decimal

import Configuration
import iPokerToFpdb

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0
HANDS = "regression-test-files/cash/iPoker/Flop/PLO-EUR-5.00-10.00-202211.thousands.with.span.xml"
SPAN = '&lt;span>&amp;nbsp;&lt;/span>'


def read(which):
    text = codecs.open(HANDS, 'r', 'utf-8').read()
    hhc = iPokerToFpdb.iPoker(config, in_path='x.xml', autostart=False, sitename='iPoker')
    hhc.setFileType('', 'utf8')
    hhc.whole_file = text
    return hhc.processHand(text.split('</game>')[which])


def test_the_players_with_more_than_1000_are_there():
    hand = read(0)
    assert sorted((p[1], p[2]) for p in hand.players) == [('Player1', '554.07'), ('Player2', '1756.52'), ('Player3', '1000')]
    assert (hand.totalpot, hand.rake, hand.collectees) == (630, Decimal('2.50'), {'Player3': Decimal('627.50')})


def test_a_hand_without_the_header():
    hand = read(1)
    assert (hand.totalpot, hand.rake, hand.collectees) == (180, Decimal('3.50'), {'Player4': Decimal('176.50')})
    assert (hand.gametype['sb'], hand.gametype['bb'], hand.gametype['currency'], hand.hero) == ('5', '10', 'EUR', 'Hero')


def test_blinds_over_1000():
    hhc = iPokerToFpdb.iPoker(config, in_path='x.xml', autostart=False, sitename='iPoker')
    gametype = hhc.parseHeader('', codecs.open(HANDS, 'r', 'utf-8').read().replace(u'5€/10€', u'1%s000€/2%s000€' % (SPAN, SPAN)))
    assert (gametype['sb'], gametype['bb']) == ('1000', '2000')
