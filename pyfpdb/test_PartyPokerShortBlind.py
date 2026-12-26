#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""PartyPoker tournaments don't list the blinds: a short stack posts what is left after the ante."""

from decimal import Decimal

import Configuration
import PartyPokerToFpdb

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0

HEADS_UP = u"""***** Hand History for Game 12920000001 *****
NL Texas Hold'em €1 EUR Buy-in Trny:82000001 Level:1  Blinds-Antes(500/1,000 -400) - Wednesday, May 01, 14:31:41 CEST 2013
Table Anytown 4300001 (Real Money)
Seat 1 is the button
Total number of players : 2/2 
Seat 1: Hero ( 1 )
Seat 2: Player2 ( 1 )
Trny:82000001 Level:1 
Blinds-Antes(500/1,000 -400)
Hero posts ante [1]
Player2 posts ante [1]
** Dealing down cards **
Dealt to Hero [  7h 6c ]
** Dealing Flop ** [ 9s, Ad, 2d ]
** Dealing Turn ** [ Qc ]
** Dealing River ** [ 9h ]
Hero shows [ 7h, 6c ]a pair of Nines.
Player2 shows [ 2h, Tc ]two pairs, Nines and Twos.
Player2 wins 2 chips from the main pot with two pairs, Nines and Twos.
"""

SHORT = u"""***** Hand History for Game 12920000002 *****
NL Texas Hold'em €1 EUR Buy-in Trny:82000001 Level:1  Blinds-Antes(500/1,000 -400) - Wednesday, May 01, 14:31:41 CEST 2013
Table Anytown 4300001 (Real Money)
Seat 1 is the button
Total number of players : 3/6 
Seat 1: Hero ( 9,000 )
Seat 2: Player2 ( 9,000 )
Seat 3: Player3 ( 1,000 )
Trny:82000001 Level:1 
Blinds-Antes(500/1,000 -400)
Hero posts ante [400]
Player2 posts ante [400]
Player3 posts ante [400]
** Dealing down cards **
Dealt to Hero [  7h 6c ]
Hero calls [1,000]
Player2 calls [500]
** Dealing Flop ** [ 9s, Ad, 2d ]
Player2 checks
Hero checks
** Dealing Turn ** [ Qc ]
Player2 checks
Hero checks
** Dealing River ** [ 9h ]
Player2 checks
Hero checks
Hero shows [ 7h, 6c ]a pair of Nines.
Player2 shows [ 2h, Tc ]two pairs, Nines and Twos.
Player3 shows [ 3h, Jc ]a pair of Nines.
Player2 wins 800 chips from the side pot 1 with two pairs, Nines and Twos.
Player2 wins 3,000 chips from the main pot with two pairs, Nines and Twos.
"""


def read(text):
    hhc = PartyPokerToFpdb.PartyPoker(config, in_path='x.txt', autostart=False, sitename='PartyPoker')
    hhc.setFileType('', 'utf8')
    return hhc.processHand(text)


def test_nothing_left_after_the_ante():
    hand = read(HEADS_UP)
    assert (hand.totalpot, hand.rake) == (Decimal('2'), Decimal('0'))
    assert dict(hand.collectees) == {'Player2': Decimal('2')}


def test_part_of_the_big_blind_left():
    hand = read(SHORT)
    blinds = dict((a[0], a[2]) for a in hand.actions['BLINDSANTES'] if a[1] in ('small blind', 'big blind'))
    assert blinds == {'Player2': Decimal('500'), 'Player3': Decimal('600')}
    assert (hand.totalpot, hand.rake) == (Decimal('3800'), Decimal('0'))
