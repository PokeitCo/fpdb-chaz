#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Hands that were stored with a wrong game, player or rake, and gave no error.

Found by comparing with fpdb-3, https://github.com/jejellyroll-fr/fpdb-3 (AGPL-3.0-or-later),
where all the hands but the six card one come from.

Run with:  python -m pytest test_SilentMistakes.py
"""

from decimal import Decimal

import Configuration
import CoinPokerToFpdb
import PacificPokerToFpdb
import PartyPokerToFpdb

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0


def read(cls, sitename, name):
    hhc = cls(config, in_path="regression-test-files/cash/%s/Flop/%s" % (sitename, name), autostart=False, sitename=sitename)
    hhc.setFileType('text', 'utf8')
    return [hhc.processHand(text) for text in hhc.allHandsAsList()]


def cards(hand, street):
    return ' '.join(hand.board[street])


def test_partypoker_cash_out():
    # it made a player of 'Player2 Cashed out'
    hand, = read(PartyPokerToFpdb.PartyPoker, 'PartyPoker', "PLO-6max-USD-0.10-0.25-202602.cash.out.txt")
    assert sorted((p[1], p[2]) for p in hand.players) == [('Hero', '25.86'), ('Player1', '19.93'),
                                                          ('Player2', '20.20'), ('Player4', '56.64')]
    assert (hand.totalpot, hand.rake, hand.cashedOut) == (Decimal('40.50'), 2, True)
    assert hand.collectees == {'Hero': Decimal('38.50'), 'Player2': Decimal('23.01')}


def test_888_omaha_with_more_cards():
    five, = read(PacificPokerToFpdb.PacificPoker, 'PacificPoker', "PLO5-6max-USD-0.50-1-202611.five.hole.cards.txt")
    assert five.gametype['category'] == '5_omahahi'
    six, = read(PacificPokerToFpdb.PacificPoker, 'PacificPoker', "PLO6-5max-USD-1.00-2.00-202612.called.Omaha.txt")
    assert six.gametype['category'] == '6_omahahi'


def test_coinpoker_raise_after_an_auto_big_blind():
    # 'raises 0.03 to 0.05' by a player who came in with 0.02: the others call 0.07
    hands = read(CoinPokerToFpdb.CoinPoker, 'CoinPoker', "PLO-6max-USD-0.01-0.02-202607.autobb.straddle.txt")
    assert [(str(hand.totalpot), str(hand.rake)) for hand in hands] == [
        ('0.21', '0.01'), ('0.17', '0.01'), ('1.53', '0.08'), ('0.27', '0.01'), ('0.63', '0.03')]


def test_coinpoker_bomb_pots():
    hands = read(CoinPokerToFpdb.CoinPoker, 'CoinPoker', "PLO-6max-USD-0.01-0.02-202607.bomb.pot.double.board.txt")
    assert [(hand.gametype['category'], str(hand.totalpot), str(hand.rake)) for hand in hands] == [
        ('omahahi', '1.80', '0.09'), ('omahahi', '1.44', '0.07'), ('6_omahahi', '0.18', '0.01')]
    first, second, third = hands
    assert (cards(first, 'FLOP1'), cards(first, 'FLOP2')) == ('7s 2c 7c', '5h Qs 4s')
    assert (cards(first, 'RIVER1'), cards(first, 'RIVER2')) == ('Qh', '6c')
    # ends on the turn
    assert (cards(second, 'TURN1'), cards(second, 'FLOP2'), cards(second, 'TURN2')) == ('6d', '8c Ts Qs', '3c')


if __name__ == '__main__':
    import pytest
    pytest.main([__file__])
