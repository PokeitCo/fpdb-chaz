#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""Winamax: a new player posts a dead small blind and a big blind "out of position"."""

from decimal import Decimal

import Configuration
import WinamaxToFpdb

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0

HAND = u"""Winamax Poker - CashGame - HandId: #22460001-459-1779457291 - Omaha pot limit (0.10€/0.20€) - 2026/05/22 13:41:31 UTC
Table: 'Forlì' 6-max (real money) Seat #5 is the button
Seat 1: Hero (20.16€)
Seat 3: Player3 (22.97€)
Seat 4: Player4 (20.50€)
Seat 5: Player5 (67.75€)
*** ANTE/BLINDS ***
Player4 posts small blind 0.10€
Hero posts big blind 0.20€
Player4 posts big blind 0.20€ out of position
Dealt to Hero [Ac 7c Qh 9h]
*** PRE-FLOP *** 
Player3 calls 0.20€
Player4 checks
Player5 folds
Hero checks
*** FLOP *** [3h 9c 3s]
Hero checks
Player3 checks
Player4 checks
*** TURN *** [3h 9c 3s][7d]
Hero checks
Player3 checks
Player4 checks
*** RIVER *** [3h 9c 3s 7d][3c]
Hero checks
Player3 checks
Player4 checks
*** SHOW DOWN ***
Hero shows [Ac 7c Qh 9h] (Trips of 3)
Player4 shows [Kh Qd 6d 7s] (Trips of 3)
Player3 shows [As Qs 5h 5c] (Full of 3 and 5)
Player3 collected 0.66€ from pot
*** SUMMARY ***
Total pot 0.66€ | Rake 0.04€
Board: [3h 9c 3s 7d 3c]
Seat 1: Hero (big blind) showed [Ac 7c Qh 9h] and lost with Trips of 3
Seat 3: Player3 showed [As Qs 5h 5c] and won 0.66€ with Full of 3 and 5
Seat 4: Player4 (small blind) showed [Kh Qd 6d 7s] and lost with Trips of 3
"""


def read(text):
    hhc = WinamaxToFpdb.Winamax(config, in_path='x.txt', autostart=False, sitename='Winamax')
    hhc.setFileType('', 'utf8')
    return hhc.processHand(text)


def posted(hand):
    return [(a[0], a[1], a[2]) for a in hand.actions['BLINDSANTES']]


def test_a_new_player_posts_both():
    hand = read(HAND)
    assert posted(hand) == [('Hero', 'big blind', Decimal('0.20')), ('Player4', 'both', Decimal('0.30'))]
    assert (hand.totalpot, hand.rake) == (Decimal('0.70'), Decimal('0.04'))


def test_the_new_player_folds_to_a_raise():
    text = HAND[:HAND.index('*** PRE-FLOP')] + u"""*** PRE-FLOP *** 
Player3 raises 0.40€ to 0.60€
Player4 folds
Player5 calls 0.60€
Hero folds
*** FLOP *** [3h 9c 3s]
Player3 checks
Player5 bets 1€
Player3 folds
Player5 collected 2.61€ from pot
*** SUMMARY ***
Total pot 1.61€ | Rake 0.09€
Board: [3h 9c 3s]
Seat 5: Player5 (button) won 2.61€
"""
    hand = read(text)
    assert posted(hand) == [('Hero', 'big blind', Decimal('0.20')), ('Player4', 'both', Decimal('0.30'))]
    assert (hand.totalpot, hand.rake) == (Decimal('1.70'), Decimal('0.09'))


def test_with_a_player_in_the_small_blind():
    text = HAND.replace('Player4 posts small blind 0.10€\n'.decode('utf8'),
                        'Player5 posts small blind 0.10€\nPlayer4 posts small blind 0.10€\n'.decode('utf8'))
    hand = read(text.replace('0.66€'.decode('utf8'), '0.76€'.decode('utf8')))
    assert posted(hand) == [('Player5', 'small blind', Decimal('0.10')), ('Hero', 'big blind', Decimal('0.20')),
                            ('Player4', 'both', Decimal('0.30'))]
    assert (hand.totalpot, hand.rake) == (Decimal('0.80'), Decimal('0.04'))


OUT_OF_POSITION = u"""Winamax Poker - CashGame - HandId: #19330001-199-1706552694 - Omaha pot limit (0.25€/0.50€) - 2024/01/29 18:24:54 UTC
Table: 'TableName' 6-max (real money) Seat #1 is the button
Seat 1: Player1 (66.20€)
Seat 2: Player2 (27.38€)
Seat 3: Hero (60.45€)
Seat 6: Player6 (127.13€)
*** ANTE/BLINDS ***
Player2 posts small blind 0.25€
Hero posts big blind 0.50€
Player6 posts small blind 0.25€ out of position
Player6 posts big blind 0.50€ out of position
Dealt to Hero [Qh Ad 6s 2c]
*** PRE-FLOP *** 
Player6 raises 1.50€ to 2.25€
Player1 folds
Player2 folds
Hero folds
Player6 collected 3€ from pot
*** SUMMARY ***
Total pot 3€ | No rake
Seat 6: Player6 won 3€
"""


def test_both_blinds_out_of_position():
    """The dead small blind is counted once, and isn't part of the bet that 'raises 1.50€ to 2.25€' makes"""
    hand = read(OUT_OF_POSITION)
    assert posted(hand) == [('Player2', 'small blind', Decimal('0.25')), ('Hero', 'big blind', Decimal('0.50')), ('Player6', 'both', Decimal('0.75'))]
    assert [a[1:4] for a in hand.actions['PREFLOP'] if a[0] == 'Player6'] == [('raises', Decimal('1.50'), Decimal('2.00'))]
    assert (hand.totalpot, hand.rake, dict(hand.collectees)) == (Decimal('1.50'), Decimal('0'), {'Player6': Decimal('1.50')})


FREEROLL = u"""Winamax Poker - Tournament "SUNDAY - Week 0 (B)" buyIn: 0€ + 0€ level: 1 - HandId: #3231586840000000001-1-1708457425 - Holdem no limit (25/100/200) - 2024/02/20 19:30:25 UTC
Table: 'SUNDAY - Week 0 (B)(750000001)#0548' 6-max (real money) Seat #3 is the button
Seat 1: Hero (20000)
Seat 2: Player2 (20000)
Seat 3: Player3 (20000)
*** ANTE/BLINDS ***
Hero posts ante 25
Player2 posts ante 25
Player3 posts ante 25
Hero posts small blind 100
Player2 posts big blind 200
Dealt to Hero [Js 2c]
*** PRE-FLOP *** 
Player3 folds
Hero folds
Player2 collected 375 from pot
*** SUMMARY ***
Total pot 375 | No rake
Seat 2: Player2 (big blind) won 375
"""


def test_a_tournament_with_brackets_in_its_name():
    hand = read(FREEROLL)
    assert (hand.tourNo, hand.tablename, hand.buyin, hand.fee, hand.buyinCurrency) == ('750000001', '750000001 0548', 0, 0, 'FREE')
    assert (hand.totalpot, hand.rake) == (Decimal('275'), Decimal('0'))
