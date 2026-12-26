#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""PartyPoker and 888 hands whose antes or blinds were counted wrong, so that the pot didn't add up."""

import codecs
from decimal import Decimal

import pytest

import Configuration
import PacificPokerToFpdb
import PartyPokerToFpdb
from Exceptions import FpdbParseError

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0
WALK = "tour/PacificPoker/Flop/NLHE-USD-MTT-20-2-202209.walk.without.uncalled.txt"
TWO_ANTES = "tour/PartyPoker/Flop/NLHE-USD-MTT-20-2-202112.two.antes.from.one.player.txt"
BUYIN_10000 = "cash/PartyPoker/Flop/PLO-6max-USD-50-100-201901.buyin.10000.not.deep.txt"


def text(name):
    return codecs.open("regression-test-files/" + name, 'r', 'utf-8').read()


def read(text, parser=PartyPokerToFpdb.PartyPoker, site='PartyPoker'):
    hhc = parser(config, in_path='x.txt', autostart=False, sitename=site)
    hhc.setFileType('', 'utf8')
    hhc.whole_file = text
    return hhc.processHand(text)


def read888(text):
    return read(text, PacificPokerToFpdb.PacificPoker, 'PacificPoker')


def test_888_walk_that_leaves_out_the_uncalled_blind():
    # eight antes of 12, and 50 from both blinds
    hand = read888(text(WALK))
    assert (hand.totalpot, hand.rake, hand.collectees) == (196, 0, {'Player2': Decimal('196')})


def test_888_walk_that_counts_the_uncalled_blind_as_before():
    hand = read888(text(WALK).replace('collected [ 196 ]', 'collected [ 246 ]'))
    assert (hand.totalpot, hand.rake, hand.collectees) == (196, 0, {'Player2': Decimal('196')})


def test_888_walk_with_any_other_amount_fails():
    with pytest.raises(FpdbParseError):
        read888(text(WALK).replace('collected [ 196 ]', 'collected [ 190 ]'))


def test_party_player_with_two_antes_loses_both():
    # eight antes of 250 (two from Player6), 1000, 2000 and the 2000 of the raise that was called
    hand = read(text(TWO_ANTES))
    assert (hand.totalpot, hand.rake, hand.collectees) == (7000, 0, {'Player3': Decimal('7000')})
    assert hand.stacks['Player6'] == 42002 - 500


def test_party_buyin_of_10000_at_50_100():
    hand = read(text(BUYIN_10000))
    assert (hand.gametype['sb'], hand.gametype['bb'], hand.gametype['buyinType']) == ('50.00', '100.00', 'regular')
    assert (hand.totalpot, hand.rake) == (Decimal('3935.40'), 5)
    assert hand.collectees == {'Player5': Decimal('3930.40')}


def test_party_buyin_of_10000_without_a_small_blind():
    hhc = PartyPokerToFpdb.PartyPoker(config, in_path='x.txt', autostart=False, sitename='PartyPoker')
    gametype = hhc.determineGameType(text(BUYIN_10000).replace('Player5 posts small blind [$50 USD].\n', ''))
    assert (gametype['sb'], gametype['bb']) == ('50.00', '100.00')


def test_party_deep_table_stays_25_50():
    hand = read(text("cash/PartyPoker/Flop/PLO-2max-USD-25-50-201710.deep.txt"))
    assert (hand.gametype['sb'], hand.gametype['bb'], hand.gametype['buyinType']) == ('25.00', '50.00', 'deep')
