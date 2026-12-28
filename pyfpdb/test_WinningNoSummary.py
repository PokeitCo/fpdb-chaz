#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""WinningPoker hands that were copied without their summary."""

import Configuration
from Exceptions import FpdbHandPartial
from WinningToFpdb import Winning

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0

TOURNEY = u"""Game Hand #1000000005 - Tournament #20000005 - Holdem (No Limit) - Level 25 (4000.00/8000.00) - 2026/12/01 12:00:00 UTC
Table '17' 8-max Seat #4 is the button
Seat 1: Player1 (50000.00) is sitting out
Seat 2: Hero (80000.00)
Seat 3: Player3 (180000.00)
Seat 4: Player4 (100000.00)
Player1 posts ante 1000.00
Hero posts ante 1000.00
Player3 posts ante 1000.00
Player4 posts ante 1000.00
Player1 posts the small blind 4000.00
Hero posts the big blind 8000.00
*** HOLE CARDS ***
Main pot 4000.00
Dealt to Hero [Ac 8c]
Player3 folds
Player4 calls 8000.00
Player1 folds
Hero checks
*** FLOP *** [6c Kd 4c]
Main pot 24000.00
Hero checks
Player4 bets 91000.00 and is all-in
Hero calls 71000.00 and is all-in
Uncalled bet (20000.00) returned to Player4
*** TURN *** [6c Kd 4c] [7d]
Main pot 166000.00
*** RIVER *** [6c Kd 4c 7d] [7c]
Main pot 166000.00
*** SHOW DOWN ***
Main pot 166000.00
Hero shows [Ac 8c] (a flush, Ace high [Ac 8c 7c 6c 4c])
Player4 shows [Qc Jc] (a flush, Queen high [Qc Jc 7c 6c 4c])
Hero collected 166000.00 from main pot
"""
TOURNEY_SUMMARY = u"""*** SUMMARY ***
Total pot 166000.00
Board [6c Kd 4c 7d 7c]
Seat 1: Player1 (small blind) folded on the Pre-Flop
Seat 2: Hero (big blind) showed [Ac 8c] and won 166000.00 with a flush, Ace high [Ac 8c 7c 6c 4c]
Seat 3: Player3 folded on the Pre-Flop and did not bet
Seat 4: Player4 (button) showed [Qc Jc] and lost with a flush, Queen high [Qc Jc 7c 6c 4c]
"""

CASH = u"""Hand #100000006 - Holdem(No Limit) - $0.50/$1.00 - 2026/12/01 12:00:00 UTC
Sample 6-max Seat #1 is the button
Seat 1: Player1 ($100.00)
Seat 2: Hero ($100.00)
Seat 3: Player3 ($100.00)
Hero posts the small blind $0.50
Player3 posts the big blind $1.00
*** HOLE CARDS ***
Dealt to Hero [Ac 8c]
Player1 folds
Hero raises $9.50 to $10.00
Player3 calls $9.00
*** FLOP *** [6c Kd 4c]
Main pot $19.00 | Rake $1.00
Hero checks
Player3 checks
*** TURN *** [6c Kd 4c] [7d]
Main pot $19.00 | Rake $1.00
Hero checks
Player3 checks
*** RIVER *** [6c Kd 4c 7d] [7c]
Main pot $19.00 | Rake $1.00
Hero checks
Player3 checks
*** SHOW DOWN ***
Main pot $19.00 | Rake $1.00
Hero shows [Ac 8c] (a flush, Ace high [Ac 8c 7c 6c 4c])
Player3 mucks hand
Hero collected $19.00 from main pot
"""


def told(text):
    hhc = Winning(config, in_path='HH20261201 X.txt', autostart=False, sitename='WinningPoker')
    hhc.setFileType('', 'utf8')
    hand = hhc.processHand(text)
    return ([p[:3] for p in hand.players], hand.actions, hand.collectees, hand.totalpot, hand.rake,
            hand.board, hand.holecards, hand.shown, hand.showdownStrings)


def refused(text):
    try:
        told(text)
    except FpdbHandPartial:
        return True
    return False


def test_tourney_reads_as_with_the_summary():
    hand = told(TOURNEY)
    assert hand == told(TOURNEY + TOURNEY_SUMMARY)
    assert str(hand[3]) == '166000.00' and hand[4] == 0
    assert hand[6]['PREFLOP']['Player4'] == [[], ['Qc', 'Jc']]


def test_cash_has_the_rake_beside_the_pot():
    hand = told(CASH)
    assert str(hand[3]) == '20.00' and str(hand[4]) == '1.00'


def test_refused_when_it_does_not_add_up():
    assert refused(TOURNEY.replace('collected 166000', 'collected 156000'))
    assert refused(CASH.replace('$19.00 | Rake $1.00\nHero shows', '$19.00\nHero shows'))


def test_refused_when_more_is_cut_off():
    lines = TOURNEY.split('\n')
    assert not [n for n in range(16, len(lines) - 2) if not refused('\n'.join(lines[:n]))]
