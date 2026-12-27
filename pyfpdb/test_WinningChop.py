#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""WinningPoker before 2014 tells in the list of seats who has "chop" switched on."""

import Configuration
from WinningToFpdb import Winning

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0

HAND = u"""Game started at: 2013/7/1 12:00:00
Game ID: 100000001 0.01/0.02 Sample - 2 (Hold'em)
Seat 1 is the button
Seat 1: Player1 (2.10)%s.
Seat 2: Player2 (3.18)%s.
Seat 3: Hero (3.01).
Player Player2 has small blind (0.01)
Player Hero has big blind (0.02)
Player Player2 received a card.
Player Player2 received a card.
Player Hero received card: [8s]
Player Hero received card: [6s]
Player Player1 received a card.
Player Player1 received a card.
Player Player1 raises (0.06)
Player Player2 folds
Player Hero calls (0.04)
*** FLOP ***: [8c Qh 2s]
Player Hero checks
Player Player1 bets (0.07)
Player Hero folds
Uncalled bet (0.07) returned to Player1
Player Player1 mucks cards
------ Summary ------
Pot: 0.13. Rake 0
Board: [8c Qh 2s]
*Player Player1 mucks (does not show cards). Bets: 0.06. Collects: 0.13. Wins: 0.07.
Player Player2 does not show cards.Bets: 0.01. Collects: 0. Loses: 0.01.
Player Hero does not show cards.Bets: 0.06. Collects: 0. Loses: 0.06.
Game ended at: 2013/7/1 12:01:00"""


def told(text):
    hhc = Winning(config, in_path='HH20130701 G1000001.txt', autostart=False, sitename='WinningPoker')
    hhc.setFileType('', 'utf8')
    hand = hhc.processHand(text)
    return ([p[:3] for p in hand.players], hand.actions, hand.collectees, hand.totalpot, hand.rake)


def test_chop_is_on():
    plain = told(HAND % ('', ''))
    assert [p[1] for p in plain[0]] == ['Player1', 'Player2', 'Hero'] and str(plain[3]) == '0.13'
    assert told(HAND % (' (chop is on)', '')) == plain
    assert told(HAND % (' (chop is on)', ' (chop is on)')) == plain
