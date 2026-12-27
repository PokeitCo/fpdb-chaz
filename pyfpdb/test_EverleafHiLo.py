# -*- coding: utf-8 -*-
"""Everleaf Hi/Lo hands say "wins high" and "wins low"."""
import Configuration
from EverleafToFpdb import Everleaf

HAND = u"""- - Grand Poker - Game #10000001
***** Hand history for game #10000001 *****
Blinds $2/$4 PL Omaha Hi/Lo - 9 Max - 2020/01/02 - 12:00:00
Table Sample
Seat 8 is the button
Total number of players: 2
Seat 7: Player1 ( $ 160 USD )
Seat 8: Hero ( $ 160 USD )
Hero: posts small blind [$ 2 USD]
Player1: posts big blind [$ 4 USD]
** Dealing down cards **
Dealt to Hero [ 4c, 2d, 5c, 7c ]
Hero raises [$ 10 USD]
Player1 calls [$ 8 USD]
** Dealing Flop ** [ 2s, Js, 6d ]
Player1 checks
Hero checks
** Dealing Turn ** [ 6c ]
Player1 checks
Hero checks
** Dealing River ** [ Ah ]
Player1: bets [$ 24 USD]
Hero calls [$ 24 USD]
Player1 shows [ Tc, 4s, Ks, 5s ] a pair of sixes
Hero shows [ 4c, 2d, 5c, 7c ] two pairs, sixes and twos
Hero wins high $ 35.75 USD from main pot with two pairs, sixes and twos [ 7c, 6d, 6c, 2d, 2s ]
Hero wins low $ 17.87 USD from main pot with 6, 5, 4, 2, A [ Ah, 6d, 5c, 4c, 2s ]
Player1 wins low $ 17.88 USD from main pot with 6, 5, 4, 2, A [ Ah, 6d, 5s, 4s, 2s ]
"""


def read(text):
    config = Configuration.Config(file="HUD_config.test.xml")
    config.get_site_id = lambda name: 0
    return Everleaf(config, autostart=False, sitename="Everleaf").processHand(text)


def told(hand):
    return dict((name, str(won)) for name, won in hand.collectees.items()), str(hand.totalpot), str(hand.rake)


def test_high_and_low_are_both_collected():
    assert told(read(HAND)) == ({'Hero': '53.62', 'Player1': '17.88'}, '72', '0.50')


def test_more_spaces_around_high_and_low():
    assert told(read(HAND.replace(' high ', '  high  ').replace(' low ', '  low  '))) == told(read(HAND))
