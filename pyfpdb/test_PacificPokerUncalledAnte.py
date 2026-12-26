#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""888 tournaments where everybody is all in with the ante, one of them for more than the others."""

from decimal import Decimal

import Configuration
import PacificPokerToFpdb
from Exceptions import FpdbParseError

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0

HAND = u"""***** 888poker Hand History for Game 577700001 *****
$1,000,000/$2,000,000 Blinds No Limit Holdem - *** 30 08 2015 16:08:28
Tournament #71800001 Free - Table #575 2 Max (Real Money)
Seat 9 is the button
Total number of players : 2
Seat 4: Hero ( $12,800 )
Seat 9: Player9 ( $2,900 )
Player9 posts ante [$2,900]
Hero posts ante [$12,800]
Player9 posts small blind [$0]
Hero posts big blind [$0]
** Dealing down cards **
Dealt to Hero [ Qd, 8c ]
** Dealing flop ** [ As, 3c, Qs ]
** Dealing turn ** [ 6d ]
** Dealing river ** [ 4c ]
** Summary **
Hero shows [ Qd, 8c ]
Player9 shows [ 9c, Ac ]
Player9 collected [ $5,800 ]
Hero collected [ $9,900 ]"""


def read(text):
    hhc = PacificPokerToFpdb.PacificPoker(config, in_path='x.txt', autostart=False, sitename='PacificPoker')
    hhc.setFileType('', 'utf8')
    hhc.whole_file = text
    return hhc.processHand(text)


def refused(text):
    try:
        read(text)
    except FpdbParseError:
        return True
    return False


def test_the_uncalled_part_is_not_a_win():
    hand = read(HAND)
    assert (hand.totalpot, hand.rake) == (Decimal('5800'), Decimal('0'))
    assert dict(hand.collectees) == {'Player9': Decimal('5800')}
    assert hand.pot.common == {'Hero': Decimal('2900'), 'Player9': Decimal('2900')}


def test_the_player_with_more_chips_wins():
    hand = read(HAND.replace('Player9 collected [ $5,800 ]', 'Hero collected [ $5,800 ]'))
    assert (hand.totalpot, hand.rake) == (Decimal('5800'), Decimal('0'))
    assert dict(hand.collectees) == {'Hero': Decimal('5800')}


def test_equal_antes():
    hand = read(HAND.replace('12,800', '2,900').replace('\nHero collected [ $9,900 ]', ''))
    assert (hand.totalpot, hand.rake) == (Decimal('5800'), Decimal('0'))


def test_the_uncalled_part_is_not_listed():
    hand = read(HAND.replace('\nHero collected [ $9,900 ]', ''))
    assert dict(hand.collectees) == {'Player9': Decimal('5800')}


def test_amounts_that_do_not_fit_are_refused():
    assert refused(HAND.replace('[ $9,900 ]', '[ $9,000 ]'))
    assert refused(HAND.replace('Player9 collected [ $5,800 ]', 'Player9 collected [ $6,800 ]'))
