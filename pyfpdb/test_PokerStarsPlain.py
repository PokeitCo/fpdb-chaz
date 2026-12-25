#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""Hands in a plain layout under PokerStars' name (PokerStarsPlain.py)."""

import codecs
from decimal_wrapper import Decimal

import pytest

import Configuration
import PokerStarsPlain
import PokerStarsToFpdb
from Exceptions import FpdbParseError

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0
PokerStarsPlain.CURRENCY = 'USD'    # for these tests, whatever it is set to
FILE = "regression-test-files/cash/Stars/Mixed-202612.plain.layout.txt"
HANDS = [h + u'\n' for h in codecs.open(FILE, 'r', 'utf-8').read().strip().split(u'\n\n')]

# category, limit, blinds, rake, what was collected
EXPECTED = (
    ('holdem',    'nl', 1250, 2500, 2,     {u'Rosa T': 12498}),
    ('5_omahahi', 'pl', 1000, 2000, 2,     {u'Rosa T': 27838}),
    ('omahahilo', 'fl', 2500, 5000, 2,     {u'Rosa T': 59998}),
    ('studhilo',  'fl', 250,  500,  '4.5', {u'Rosa T': '3122.75', u'B Quill': '3122.75'}),
    ('razz',      'fl', 2500, 5000, 2,     {u'Rosa T': 12498}),
    ('27_razz',   'fl', 1000, 2000, 2,     {u'Walnut': 4998}),
    ('badugi',    'fl', 2500, 5000, 2,     {u'Rosa T': 19998}),
    ('27_1draw',  'nl', 1250, 2500, 2,     {u'Rosa T': 12498}),
    ('27_3draw',  'fl', 2500, 5000, 0,     {u'Pebble': 5000}),
)


def read(text):
    hhc = PokerStarsToFpdb.PokerStars(config, in_path='-', autostart=False, sitename='PokerStars')
    hhc.setFileType('', 'utf8')
    return hhc.processHand(text)


def test_currency():
    """Real money, in the currency that is set. Without one no hand is read, so none is taken for play money."""
    try:
        for currency in ('EUR', 'GBP'):
            PokerStarsPlain.CURRENCY = currency
            assert set(read(text).gametype['currency'] for text in HANDS) == set([currency])
        PokerStarsPlain.CURRENCY = None
        for text in HANDS:
            refused(text)
    finally:
        PokerStarsPlain.CURRENCY = 'USD'


def test_every_game():
    assert len(HANDS) == len(EXPECTED)
    for text, (category, limit, sb, bb, rake, collected) in zip(HANDS, EXPECTED):
        hand = read(text)
        got = hand.gametype
        assert (got['category'], got['limitType'], got['type'], got['currency']) == (category, limit, 'ring', 'USD')
        assert (Decimal(got['sb']), Decimal(got['bb'])) == (sb, bb), category
        assert hand.rake == Decimal(rake), category
        assert dict((p, Decimal(a)) for p, a in hand.collected) == dict((p, Decimal(a)) for p, a in collected.items())


def test_calls_give_what_is_in_on_the_street():
    hand = read(HANDS[0])
    assert [a[:3] for a in hand.actions['PREFLOP']] == [(u'Rosa T', 'raises', 3750), (u'Pebble', 'calls', 3750)]


def test_bet_over_the_blind_is_a_raise():
    hand = read(HANDS[1])
    assert [a[1] for a in hand.actions['PREFLOP']] == ['calls', 'raises', 'calls']


def test_cards():
    hand = read(HANDS[3])
    assert hand.hero == u'Rosa T'
    assert hand.join_holecards(u'B Quill', asList=True) == ['4c', '7c', '6s', '3d', 'Tc', 'Ac', '9s']
    assert read(HANDS[1]).board['RIVER'] == ['8s']


def refused(text):
    with pytest.raises(PokerStarsPlain.NotUnderstood):
        PokerStarsPlain.toStars(text)
    with pytest.raises(FpdbParseError):
        read(text)


def test_unknown_line_is_refused():
    refused(HANDS[0].replace(u'Pebble checks\n', u'Pebble checks\nPebble does something new\n'))


def test_result_that_does_not_add_up_is_refused():
    refused(HANDS[0].replace(u'+6248', u'+6250'))
    refused(HANDS[0].replace(u'Rake 2\n', u''))


def test_all_in_call_for_less():
    text = (HANDS[0].replace(u'Seat 6: Pebble (250,000 in chips)', u'Seat 6: Pebble (10,000 in chips)')
                    .replace(u'Pebble folds', u'Pebble calls 3750\nRosa T shows [Th Jh]')
                    .replace(u'(256248) +6248', u'(259998) +9998').replace(u'(243750) -6250', u'(0) -10000')
                    .replace(u'wins pot (12498)', u'wins pot (19998)'))
    stars = PokerStarsPlain.toStars(text)
    assert u'Pebble: calls 3750 and is all-in\nUncalled bet (3750) returned to Rosa T\n' in stars
    assert read(text).totalpot == 20000


def test_other_headers_are_left_alone():
    for text in (u"PokerStars Hand #1:  Hold'em No Limit ($1/$2 USD) - 2026/12/01 10:00:00 ET\n",
                 u"PokerStars Hand #1:   Pot Limit ($1/$2 USD) - 2026/12/01 10:00:00 ET\n"):
        assert PokerStarsPlain.toStars(text) is text
