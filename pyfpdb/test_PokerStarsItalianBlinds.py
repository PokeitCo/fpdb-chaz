#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""Older Italian PokerStars hands: "mette lo small blind", "mette il big blind"."""

from decimal import Decimal

import Configuration
import PokerStarsToFpdb

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0

HAND = u"""Mano PokerStars n° 165431000001:   Hold'em No Limit (250/500) - 30/01/2017 18:50:13 ET
Tavolo 'Algedi IV' 6-max (soldi finti) Il bottone è al posto 1
Posto 1: Player1 (42761 chips) 
Posto 2: Player2 (62947 chips) 
Posto 3: Hero (52820 chips) 
Player2: mette lo small blind 250
Hero: mette il big blind 500
*** CARTE COPERTE ***
Distribuite a Hero [Kh Qc]
Player1: rilancia 500 fino a 1000
Player2: folda 
Hero: chiama 500
*** FLOP *** [4s 6d 7c]
Hero: fa check 
Player1: fa check 
*** TURN *** [4s 6d 7c] [6h]
Hero: fa check 
Player1: fa check 
*** RIVER *** [4s 6d 7c 6h] [9h]
Hero: fa check 
Player1: fa check 
*** SHOW DOWN ***
Hero: mostra [Kh Qc] (una coppia di Sei)
Player1: mostra [As Js] (una coppia di Sei)
Player1 ha raccolto 2150 dal piatto
*** RIASSUNTO ***
Piatto totale 2250 | Rake 100 
Board [4s 6d 7c 6h 9h]
"""


def test_blinds():
    hhc = PokerStarsToFpdb.PokerStars(config, in_path='x.txt', autostart=False, sitename='PokerStars')
    hhc.setFileType('', 'utf8')
    hand = hhc.processHand(HAND)
    posted = [(a[0], a[1], a[2]) for a in hand.actions['BLINDSANTES']]
    assert posted == [('Player2', 'small blind', Decimal('250')), ('Hero', 'big blind', Decimal('500'))]
    assert (hand.totalpot, hand.rake) == (Decimal('2250'), Decimal('100'))
