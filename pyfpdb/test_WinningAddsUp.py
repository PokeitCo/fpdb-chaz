#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""WinningPoker hands whose text counts money in an odd place: side pots, bomb pots and dead blinds."""

import codecs
from decimal import Decimal

import pytest

import Configuration
import WinningToFpdb
from Exceptions import FpdbParseError

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0
SIDE_POT = "tour/Winning/NLHE-8max-USD-202512.side.pot.in.uncalled.bet.txt"
BOMB_POT = "cash/Winning/Flop/PLO8-6max-USD-10.00-20.00-202208.bomb.pot.min.bet.txt"
DEAD_BLIND = "cash/Winning/Flop/PLO-9max-USD-50.00-100.00-201908.dead.blind.is.live.txt"


def text(name):
    return codecs.open("regression-test-files/" + name, 'r', 'utf-8').read()


def read(text):
    hhc = WinningToFpdb.Winning(config, in_path='x.txt', autostart=False, sitename='WinningPoker')
    hhc.setFileType('', 'utf8')
    return hhc.processHand(text)


def test_a_side_pot_in_the_uncalled_bet_is_won():
    hand = read(text(SIDE_POT))
    assert (hand.totalpot, hand.rake, hand.collectees) == (10789, 0, {'Player7': Decimal('10789')})


def test_the_main_pot_can_go_to_somebody_else():
    hand = read(text(SIDE_POT).replace('Player7 collected', 'Player6 collected').replace('showed [4c Qd] and lost with', 'showed [4c Qd] and won 8078.00 with')
                              .replace('showed [8c Ac] and won 8078.00 with', 'showed [8c Ac] and lost with'))
    assert (hand.totalpot, hand.rake, hand.collectees) == (10789, 0, {'Player6': Decimal('4156'), 'Player7': Decimal('6633')})


def test_one_chip_off_is_not_made_to_fit():
    with pytest.raises(FpdbParseError):
        read(text(SIDE_POT).replace('Uncalled bet (9633.00)', 'Uncalled bet (9634.00)'))


def test_a_bomb_pot_won_with_a_bet_of_one_big_blind():
    hand = read(text(BOMB_POT))
    assert (hand.totalpot, hand.rake, hand.collectees) == (200, Decimal('1.25'), {'Player1': Decimal('198.75')})


def test_all_of_a_dead_blind_counts_when_the_call_says_so():
    hand = read(text(DEAD_BLIND))
    assert (hand.totalpot, hand.rake, hand.collectees) == (2450, 3, {'Player4': Decimal('2447')})
    assert ('Player4', 'both', Decimal('150')) in [a[:3] for a in hand.actions['BLINDSANTES']]


def test_a_dead_small_blind_stays_dead():
    # the same hand at a table where the call is $500, because only $100 of the $150 counts
    hand = read(text(DEAD_BLIND).replace('Player4 calls $450.00', 'Player4 calls $500.00').replace('Player4 calls $550.00', 'Player4 calls $500.00')
                                .replace('($197.00) returned', '($247.00) returned').replace('collected $2447.00', 'collected $2397.00')
                                .replace('won $2447.00', 'won $2397.00'))
    assert (hand.totalpot, hand.rake, hand.collectees) == (2400, 3, {'Player4': Decimal('2397')})


def test_a_short_call_says_nothing_about_the_dead_blind():
    # $850 on top of $150 is $1000, the raise, but it is also all the caller had
    hand = read(text(DEAD_BLIND).split('Player4 calls $450.00')[0].replace('Player2 ($1347.00)', 'Player2 ($1000.00)')
                .replace('Player4 ($1150.00)', 'Player4 ($1000.00)').replace('raises $600.00 to $600.00', 'raises $1000.00 to $1000.00 and is all-in')
                + """Player4 calls $850.00 and is all-in
Player5 folds
Player6 folds
Player7 folds
Uncalled bet ($50.00) returned to Player2
*** FLOP *** [Ah Qh 9c]
*** TURN *** [Ah Qh 9c] [Ks]
*** RIVER *** [Ah Qh 9c Ks] [5d]
*** SHOW DOWN ***
Player4 collected $2097.00 from main pot
*** SUMMARY ***
Total pot $2097.00 | Rake $3.00
Board [Ah Qh 9c Ks 5d]
Seat 4: Player4 showed [2c 4s Qd Kh] and won $2097.00 with two pair, Kings and Queens [Ks Kh Qh Qd Ah]
""")
    assert (hand.totalpot, hand.rake, hand.collectees) == (2100, 3, {'Player4': Decimal('2097')})
