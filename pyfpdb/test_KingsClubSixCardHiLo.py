#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""KingsClub's pot limit Omaha Hi-Lo with six cards ("Omaha Hi-Lo 6 Card" in the header)."""

from decimal import Decimal

import Configuration
import KingsClubToFpdb

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0

HAND = u"""#90000001: Pot Limit Omaha Hi-Lo 6 Card - 5/10
2026-01-02 12:00:00
Table 'Sample Big O' Seat 2 is the button
Seat 1: PlayerA (900.50)
Seat 2: Player_B (3,000.25)
Seat 3: Player C (1,500.40)
Seat 4: Hero (400)
Seat 6: PlayerE (1,200)
PlayerA: posts ante 3
Player_B: posts ante 3
Player C: posts ante 3
Hero: posts ante 3
PlayerE: posts ante 3
Player C: posts the small blind 5
Hero: posts the big blind 10
Dealt to PlayerA: [X X X X X X]
Dealt to Player_B: [X X X X X X]
Dealt to Player C: [X X X X X X]
Dealt to Hero: [4h Ks Ts 6c 8h Tc]
Dealt to PlayerE: [X X X X X X]
PlayerE raises to 50
PlayerA folds
Player_B folds
Player C calls 50
Hero folds
*** FLOP *** [7c 9s 4s]
Player C checks
PlayerE checks
*** TURN *** [7c 9s 4s] [3h]
Player C bets 100
PlayerE raises to 200
Player C calls 200
*** RIVER *** [7c 9s 4s 3h] [3c]
Player C checks
PlayerE checks
Player C shows [2h Ac 2d 7d 6s Td]
PlayerE shows [Qh Kh Qs Kc 6d 5d]
*** SUMMARY * **
Seat 1: PlayerA (897.50) -3
Seat 2: Player_B (2,997.25) -3
Seat 3: Player C (1,505.90) +5.50
Seat 4: Hero (387) -13
Seat 6: PlayerE (1,205.50) +5.50
Rake 7.50
Player C wins (258.75) from pot
PlayerE wins (258.75) from pot"""


def read(text):
    hhc = KingsClubToFpdb.KingsClub(config, in_path='sample.txt', autostart=False, sitename='KingsClub')
    hhc.setFileType('', 'utf8')
    return hhc.processHand(text)


def test_six_card_hi_lo():
    hand = read(HAND)
    game = hand.gametype
    assert (game['type'], game['base'], game['category'], game['limitType']) == ('ring', 'hold', '6_omaha8', 'pl')
    assert (game['sb'], game['bb']) == ('5', '10')
    assert hand.totalpot == Decimal('525')
    assert hand.rake == Decimal('7.50')
    assert hand.collectees == {u'Player C': Decimal('258.75'), u'PlayerE': Decimal('258.75')}
    assert hand.join_holecards(u'Hero', asList=True)[:6] == [u'4h', u'Ks', u'Ts', u'6c', u'8h', u'Tc']
    assert hand.join_holecards(u'PlayerE', asList=True)[:6] == [u'Qh', u'Kh', u'Qs', u'Kc', u'6d', u'5d']
    assert hand.board['FLOP'] == [u'7c', u'9s', u'4s']


def test_the_other_omaha_games_stay():
    for name, category in ((u'Omaha Hi-Lo', 'omahahilo'), (u'Omaha 6 Card', '6_omahahi'),
                           (u'Omaha', 'omahahi'), (u'Big O', '5_omaha8')):
        hhc = KingsClubToFpdb.KingsClub(config, in_path='sample.txt', autostart=False, sitename='KingsClub')
        assert hhc.determineGameType(HAND.replace(u'Omaha Hi-Lo 6 Card', name))['category'] == category
