#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""WinningPoker's Survivor Flip: three cards, one thrown away, no chips and no betting. The worst hand is out."""

import codecs

import pytest

import Configuration
import WinningToFpdb
from Exceptions import FpdbHandPartial

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0
FILE = "regression-test-files/tour/Winning/Survivor-9max-202612.SITGOID-TN-Survivor Flip $100 Ticket - Step 1 GAMETYPE.txt"
HAND = codecs.open(FILE, 'r', 'utf-8').read()


def read(text):
    hhc = WinningToFpdb.Winning(config, in_path=FILE, autostart=False, sitename='WinningPoker')
    hhc.setFileType('', 'utf8')
    return hhc.processHand(text)


def test_game():
    hand = read(HAND)
    assert (hand.gametype['type'], hand.gametype['category'], hand.gametype['currency']) == ('tour', 'survivor', 'T$')
    assert (hand.handid, hand.tourNo, hand.tourneyName) == ('1000000001', '20000001', 'Survivor Flip $100 Ticket - Step 1')
    assert (hand.totalpot, hand.totalcollected, hand.rake) == (0, 0, 0)
    assert len(hand.players) == 7


def test_the_two_cards_kept_come_first():
    hand = read(HAND)
    assert hand.hero == u'Rosa T'
    assert hand.join_holecards(u'Rosa T', asList=True) == ['Kc', 'Ks', '8s']
    assert hand.join_holecards(u'discard duck', asList=True) == ['Kd', '9s', '3h']
    assert hand.showdownStrings[u'B Quill'] == u'a straight, Queen high'
    assert hand.board['FLOP'] + hand.board['TURN'] + hand.board['RIVER'] == ['6h', '8d', 'Td', 'As', 'Qs']


def test_discards_are_the_only_actions():
    hand = read(HAND)
    assert sorted((a[0], a[1], a[3]) for a in hand.actions['PREFLOP'])[0] == (u'B Quill', 'discards', '8c')
    assert [len(hand.actions[s]) for s in hand.actionStreets] == [0, 7, 0, 0, 0]


def test_everybody_but_the_worst_hand_won():
    assert set(p[1] for p in read(HAND).players) - set(read(HAND).collectees) == set([u'Otter'])


def test_a_missing_line_is_refused():
    for line in (u'Otter discard 5h\n', u'Seat 7: Otter showed [3c Jc] and lost with a high card, Ace high [As Qs Jc Td 8d]\n'):
        assert line in HAND
        with pytest.raises(FpdbHandPartial):
            read(HAND.replace(line, u''))
