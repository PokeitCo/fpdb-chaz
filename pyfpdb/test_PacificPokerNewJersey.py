#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""888's client for New Jersey calls itself '888Poker NJ', with a capital P."""

from decimal import Decimal

import Configuration
import PacificPokerToFpdb
from Exceptions import FpdbHandPartial

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0

CASH = u"""#Game No : 577700011
***** 888Poker NJ Hand History for Game 577700011 *****
$0.01/$0.02 Blinds No Limit Holdem - *** 14 02 2015 10:20:30
Table Indian Grove Brook 9 Max (Real Money)
Seat 2 is the button
Total number of players : 3
Seat 1: Hero ( $1.70 )
Seat 2: Player2 ( $2.32 )
Seat 3: Player3 ( $0.41 )
Player3 posts small blind [$0.01]
Hero posts big blind [$0.02]
** Dealing down cards **
Dealt to Hero [ 8s, Qs ]
Player2 raises [$0.10]
Player3 folds
Hero calls [$0.08]
** Dealing flop ** [ 8h, 4d, Jh ]
Hero checks
Player2 bets [$0.16]
Hero folds
** Summary **
Player2 collected [ $0.20 ]"""

TOURNEY = CASH.replace(u'$0.01/$0.02', u'$10/$20') \
              .replace(u'Table Indian Grove Brook 9 Max', u'Tournament #352001 $0.91 + $0.09 - Table #1')


def read(text):
    hhc = PacificPokerToFpdb.PacificPoker(config, in_path='x.txt', autostart=False, sitename='PacificPoker')
    hhc.setFileType('', 'utf8')
    hhc.whole_file = text
    return hhc.processHand(text)


def test_a_cash_hand():
    assert PacificPokerToFpdb.PacificPoker.re_Identify.search(CASH)
    hand = read(CASH)
    assert (hand.handid, hand.tablename, hand.maxseats) == ('577700011', 'Indian Grove Brook', 9)
    assert (hand.gametype['type'], hand.gametype['currency'], hand.gametype['bb']) == ('ring', 'USD', '0.02')
    assert (hand.totalpot, hand.rake) == (Decimal('0.21'), Decimal('0.01'))
    assert dict(hand.collectees) == {'Player2': Decimal('0.20')}
    assert (hand.startTime.year, hand.startTime.month, hand.startTime.day) == (2015, 2, 14)


def test_a_tournament_hand():
    hand = read(TOURNEY)
    assert (hand.gametype['type'], hand.tourNo) == ('tour', '352001')
    assert (hand.buyin, hand.fee, hand.buyinCurrency) == (91, 9, 'USD')


def test_other_names_are_still_unknown():
    text = CASH.replace(u'888Poker NJ', u'888Poker XX')
    assert not PacificPokerToFpdb.PacificPoker.re_Identify.search(text)
    try:
        read(text)
    except FpdbHandPartial:
        return
    assert False, 'read as a hand of 888'
