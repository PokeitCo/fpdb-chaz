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
