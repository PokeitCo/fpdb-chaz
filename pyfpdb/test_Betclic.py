#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Betclic's own client: the money, the ids and the blinds (see BetclicToFpdb.py).

Run with:  python -m pytest test_Betclic.py
"""

import codecs
import glob
from decimal import Decimal

import Configuration
import BetclicToFpdb
import WinningToFpdb

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0
CASH = "regression-test-files/cash/Betclic/Flop/"
TOUR = "regression-test-files/tour/Betclic/Flop/"


def read(path):
    hhc = BetclicToFpdb.Betclic(config, in_path=path, autostart=False, sitename='Betclic')
    hhc.setFileType('text', 'utf8')
    return [hhc.processHand(text) for text in hhc.allHandsAsList()]


def test_every_hand_has_the_sites_rake():
    paths = glob.glob(CASH + '*.txt') + glob.glob(TOUR + '*.txt')
    hands = sum([read(path) for path in paths], [])
    assert len(hands) == 13
    for hand in hands:
        rake = [line for line in hand.handText.split(u'\n') if line.startswith(u'Rake: ')][0]
        assert hand.rake == Decimal(rake[6:].strip(u'\u20ac')), hand.handText


def test_ids_are_not_winning_poker():
    text = codecs.open(CASH + "NLHE-6max-EUR-1.00-2.00-202512.both.blinds.txt", 'r', 'utf-8').read()
    assert BetclicToFpdb.Betclic.re_Identify.search(text)
    assert not WinningToFpdb.Winning.re_Identify.search(text)


def test_ulids_become_numbers_that_fit():
    number = BetclicToFpdb.Betclic.ulidNo
    first, second = number('01KBZB3GQ6Q4DGZDYG5AQYD9AZ'), number('01KBZB3GQ6Q4DGZDYG5AQYD9B0')
    assert second - first == 1
    # the time in milliseconds comes first: 2025-12-08 16:00:53 UTC
    assert first >> 15 == 1765209653990
    assert number('7' + 'Z' * 25) < 2 ** 63


def test_player_who_posts_both_blinds():
    # raised to 5 with the big blind already in: 5, and a small blind that is dead
    hand = read(CASH + "NLHE-6max-EUR-1.00-2.00-202512.both.blinds.txt")[0]
    assert (hand.totalpot, hand.collectees) == (Decimal('136.36'), {'Player5': Decimal('132.36')})
    assert hand.stacks['Player2'] == Decimal('200') - Decimal('65.68')
    assert ('Player4', 'small blind', Decimal('1.00'), False) in hand.actions['BLINDSANTES']
    assert (hand.hero, hand.buttonpos, hand.maxseats) == ('Player5', 3, 6)


def test_side_pots():
    hand = read(CASH + "PLO-6max-EUR-0.05-0.10-202608.side.pot.txt")[0]
    assert (hand.gametype['category'], hand.gametype['limitType']) == ('omahahi', 'pl')
    assert hand.collectees == {'Player6': Decimal('32.92')}
    assert hand.join_holecards('Player4') == 'Jh Kc 3h 6d'


def test_spin():
    hand = read(TOUR + "NLHE-3max-EUR-SnG-Spin.uncalled.bets.txt")[0]
    assert hand.collectees == {'Player3': 960}
    assert (hand.buyin, hand.fee, hand.buyinCurrency, hand.isSng, hand.maxseats) == (10000, 0, 'EUR', True, 3)


def test_knockout():
    hand = read(TOUR + "NLHE-EUR-MTT-SKO.txt")[0]
    assert (hand.isKO, hand.koBounty, hand.buyin) == (True, 500, 1000)
    assert hand.koCounts == {'Player2': Decimal('1318') / 500}
    assert hand.endBounty == {'Player2': 2779}
    # 'and its own bounty increases', and a starting bounty under half the buy-in
    hand = read(TOUR + "NLHE-EUR-MTT-SKO.txt")[3]
    assert (hand.koBounty, hand.koCounts) == (225, {'Player3': Decimal('113') / 225})


if __name__ == '__main__':
    import pytest
    pytest.main([__file__])
