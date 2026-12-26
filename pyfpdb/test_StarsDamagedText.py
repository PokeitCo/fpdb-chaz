#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""PokerStars hands in files that another program saved wrongly, and Italian ones without an AAMS number."""

from decimal import Decimal

import Configuration
import PokerStarsToFpdb

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0

HAND = u"""PokerStars Hand #115490000001:  Hold'em No Limit (€0.25/€0.50 EUR) - 2014/04/29 17:11:39 ET
Table 'TableName' 9-max Seat #9 is the button
Seat 4: Renée (€58.03 in chips) 
Seat 5: ÁÍ (€55.25 in chips) 
Seat 9: Player9 (€50 in chips) 
Renée: posts small blind €0.25
ÁÍ: posts big blind €0.50
*** HOLE CARDS ***
Player9: folds 
Renée: folds 
Uncalled bet (€0.25) returned to ÁÍ
ÁÍ collected €0.50 from pot
*** SUMMARY ***
Total pot €0.50 | Rake €0 
Seat 4: Renée (small blind) folded before Flop
Seat 5: ÁÍ (big blind) collected (€0.50)
Seat 9: Player9 (button) folded before Flop (didn't bet)
"""


def damaged(text):
    return ''.join([unichr(ord(b)) if b in '\x81\x8d\x8f\x90\x9d' else b.decode('cp1252') for b in text.encode('utf8')])


def read(text):
    hhc = PokerStarsToFpdb.PokerStars(config, in_path='x.txt', autostart=False, sitename='PokerStars')
    hhc.setFileType('', 'utf8')
    return hhc.processHand(text)


def result(hand):
    return hand.gametype['currency'], [p[1] for p in hand.players], hand.totalpot, hand.rake, dict(hand.collectees)


def test_a_damaged_euro_sign():
    assert damaged(HAND) != HAND
    assert result(read(damaged(HAND))) == result(read(HAND))
    assert result(read(HAND))[:2] == ('EUR', [u'Renée', u'ÁÍ', u'Player9'])


def test_with_the_mark_at_the_start_of_the_file_damaged_too():
    assert result(read(damaged(u'\ufeff' + HAND))) == result(read(HAND))


def test_only_part_of_it_is_damaged():
    text = damaged(HAND.replace(u'Renée', u'Player4').replace(u'ÁÍ', u'Player5')).replace('Player4', u'Žлод')
    assert result(read(text)) == ('EUR', [u'Žлод', u'Player5', u'Player9'], Decimal('0.50'), Decimal('0'), {u'Player5': Decimal('0.50')})


def test_other_text_stays_as_it_is():
    hhc = PokerStarsToFpdb.PokerStars(config, in_path='x.txt', autostart=False, sitename='PokerStars')
    named = HAND.replace(u'Renée', damaged(u'€5'))
    assert hhc.undamaged(HAND) == HAND and hhc.undamaged(named) == named


def test_an_unknown_aams_number():
    header, rest = HAND.split('\n', 1)
    header = (u"PokerStars Hand #115490000001: Tournament #1498000001, €4.40+€0.60 EUR Hold'em No Limit - Level I (10/20) "
              u"[AAMS ID: unknown] - 2016/04/04 20:00:37 CET [2016/04/04 14:00:37 ET]")
    text = header + '\n' + rest.replace(u'€0.25', '10').replace(u'€0.50', '20').replace(u'€', '')
    hand = read(text)
    assert (hand.tourNo, hand.buyin, hand.fee, hand.totalpot, hand.rake) == ('1498000001', 440, 60, Decimal('20'), Decimal('0'))
