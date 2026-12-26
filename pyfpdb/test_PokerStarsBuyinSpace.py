#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""PokerStars buy-ins with a space inside or around an amount, or without a fee."""

import Configuration
import PokerStarsToFpdb

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0

HAND = u"""PokerStars Hand #226230000001: Tournament #2820000001, $13.70+$13.60+$2 .70 USD 5 Card Draw Pot Limit - Level XII (200/400) - 2021/05/03 22:39:47 ET
Table '2820000001 1' 6-max Seat #4 is the button
Seat 1: Hero (2125 in chips, $13.60 bounty)
Seat 4: Player4 (17624 in chips, $47.60 bounty)
Seat 6: Player6 (2263 in chips, $13.60 bounty)
Player6: posts small blind 200
Hero: posts big blind 400
*** DEALING HANDS ***
Dealt to Hero [Js Th Jd 8s 9h]
Player4: folds
Player6: folds
Uncalled bet (200) returned to Hero
Hero collected 400 from pot
Hero: doesn't show hand
*** SUMMARY ***
Total pot 400 | Rake 0
Seat 1: Hero (big blind) collected (400)
Seat 4: Player4 (button) folded before the Draw (didn't bet)
Seat 6: Player6 (small blind) folded before the Draw
"""


def buyin(text):
    hhc = PokerStarsToFpdb.PokerStars(config, in_path='x.txt', autostart=False, sitename='PokerStars')
    hhc.setFileType('', 'utf8')
    hand = hhc.processHand(text)
    return (hand.buyin, hand.fee, hand.koBounty, hand.isKO, hand.buyinCurrency)


def test_a_space_inside_the_fee():
    assert buyin(HAND) == (2730, 270, 1360, True, 'USD')
    assert buyin(HAND.replace('$2 .70', '$2.70')) == (2730, 270, 1360, True, 'USD')


def test_a_space_in_a_tournament_without_a_bounty():
    text = HAND.replace(', $13.60 bounty', '').replace(', $47.60 bounty', '')
    assert buyin(text.replace('$13.70+$13.60+$2 .70', '$27.30+$2 .70')) == (2730, 270, 0, False, 'USD')
    assert buyin(text.replace('$13.70+$13.60+$2 .70', '$27 .30+$2.70')) == (2730, 270, 0, False, 'USD')


def test_spaces_around_the_plus():
    text = HAND.replace(', $13.60 bounty', '').replace(', $47.60 bounty', '')
    assert buyin(text.replace('$13.70+$13.60+$2 .70 USD', '$15 + $1.50 -').replace(' - Level XII (', ' (')) == (1500, 150, 0, False, 'USD')


def test_a_buyin_without_a_fee():
    text = HAND.replace(', $13.60 bounty', '').replace(', $47.60 bounty', '')
    assert buyin(text.replace('$13.70+$13.60+$2 .70', '$150')) == (15000, 0, 0, False, 'USD')
    assert buyin(text.replace('$13.70+$13.60+$2 .70', '$0')) == (0, 0, 0, False, 'FREE')
