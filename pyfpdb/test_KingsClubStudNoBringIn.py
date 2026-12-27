#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""KingsClub stud: the low card completes at once, so nobody brings in. The street markers are still one behind."""

from decimal import Decimal

import Configuration
import KingsClubToFpdb

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0

HEAD = u"""#90000101: Limit Seven Card Stud Hi-Lo - 22/44
2026-01-02 12:00:00
Table 'Sample Mix'
Seat 1: PlayerA (500)
Seat 2: Hero (600)
Seat 3: PlayerB (700)
PlayerA: posts ante 10
Hero: posts ante 10
PlayerB: posts ante 10
Dealt to PlayerA: [X X 3c]
Dealt to Hero: [6c Ad Qs]
Dealt to PlayerB: [X X Kd]
PlayerA bets 22
Hero folds
"""

ALL_FOLD = HEAD + u"""PlayerB folds
*** SUMMARY ***
Seat 1: PlayerA (520) +20
Seat 2: Hero (590) -10
Seat 3: PlayerB (690) -10
PlayerA wins pot (30)"""

LATER_STREETS = HEAD + u"""PlayerB calls 22
*** 3RD STREET ***
Dealt to PlayerA: [6d]
Dealt to PlayerB: [Ts]
PlayerB bets 22
PlayerA calls 22
*** 4TH STREET ***
Dealt to PlayerA: [6h]
Dealt to PlayerB: [9d]
PlayerB bets 44
PlayerA folds
*** SUMMARY ***
Seat 1: PlayerA (446) -54
Seat 2: Hero (590) -10
Seat 3: PlayerB (762) +62
Rake 2
PlayerB wins pot (116)"""


def read(text):
    return KingsClubToFpdb.KingsClub(config, autostart=False, sitename="KingsClub").processHand(text)


def test_everyone_folds_on_third_street():
    hand = read(ALL_FOLD)
    assert hand.hero == 'Hero'
    assert hand.holecards['THIRD']['Hero'] == [[u'Qs'], [u'6c', u'Ad']]
    assert hand.holecards['THIRD']['PlayerB'][0] == [u'Kd']
    assert [a[:2] for a in hand.actions['THIRD']] == [('PlayerA', 'raises'), ('Hero', 'folds'), ('PlayerB', 'folds')]
    assert hand.collectees == {'PlayerA': Decimal('30')} and hand.totalpot == 30


def test_later_streets():
    hand = read(LATER_STREETS)
    assert hand.holecards['FOURTH']['PlayerB'][0] == [u'Ts'] and hand.holecards['FIFTH']['PlayerB'][0] == [u'9d']
    assert [a[:2] for a in hand.actions['FOURTH']] == [('PlayerB', 'bets'), ('PlayerA', 'calls')]
    assert [a[:2] for a in hand.actions['FIFTH']] == [('PlayerB', 'bets'), ('PlayerA', 'folds')]
    assert hand.collectees == {'PlayerB': Decimal('116')} and hand.totalpot == 118 and hand.rake == 2
