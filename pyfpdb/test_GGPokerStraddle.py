#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""GG writes a straddle as the total, blind included: 'posts button blind $0.02'
and 'straddle $0.04' by the same player is $0.04. Names and numbers are made up.

Run with:  python -m pytest test_GGPokerStraddle.py
"""

from __future__ import unicode_literals

from decimal import Decimal

import pytest

import Configuration
import GGPokerToFpdb

FOLDS_FLOP = """Poker Hand #SD10000001: ShortDeck No Limit  ($0.02) - 2022/07/03 21:37:51
Table 'SDWhite43' 5-max Seat #3 is the button
Seat 3: Hero ($12.27 in chips)
Seat 5: 5a5a5a5a ($2 in chips)
Hero: posts the ante $0.02
5a5a5a5a: posts the ante $0.02
Hero: posts button blind $0.02
Hero: straddle $0.04
*** HOLE CARDS ***
Dealt to Hero [9c Kc]
Dealt to 5a5a5a5a
5a5a5a5a: calls $0.04
Hero: checks
*** FLOP *** [Qh Qd Jc]
5a5a5a5a: bets $0.06
Hero: folds
Uncalled bet ($0.06) returned to 5a5a5a5a
*** SHOWDOWN ***
5a5a5a5a collected $0.12 from pot
*** SUMMARY ***
Total pot $0.12 | Rake $0 | Jackpot $0 | Bingo $0
Board [Qh Qd Jc]
Seat 3: Hero (button) folded on the Flop
Seat 5: 5a5a5a5a won ($0.12)
"""

FOLDS_PREFLOP = """Poker Hand #SD10000002: ShortDeck No Limit  ($0.02) - 2022/07/04 06:08:53
Table 'SDWhite44' 5-max Seat #5 is the button
Seat 1: 1a1a1a1a ($2 in chips)
Seat 2: 2a2a2a2a ($1.96 in chips)
Seat 4: 4a4a4a4a ($3.1 in chips)
Seat 5: Hero ($8.09 in chips)
2a2a2a2a: posts the ante $0.02
Hero: posts the ante $0.02
1a1a1a1a: posts the ante $0.02
4a4a4a4a: posts the ante $0.02
Hero: posts button blind $0.02
Hero: straddle $0.04
*** HOLE CARDS ***
Dealt to 1a1a1a1a
Dealt to 2a2a2a2a
Dealt to 4a4a4a4a
Dealt to Hero [9s Qc]
1a1a1a1a: calls $0.04
2a2a2a2a: raises $0.2 to $0.24
4a4a4a4a: folds
Hero: folds
1a1a1a1a: calls $0.2
*** FLOP *** [Td Ts Kh]
1a1a1a1a: checks
2a2a2a2a: checks
*** TURN *** [Td Ts Kh] [Ad]
1a1a1a1a: checks
2a2a2a2a: bets $0.42
1a1a1a1a: folds
Uncalled bet ($0.42) returned to 2a2a2a2a
*** SHOWDOWN ***
2a2a2a2a collected $0.57 from pot
*** SUMMARY ***
Total pot $0.6 | Rake $0.03 | Jackpot $0 | Bingo $0
Board [Td Ts Kh Ad]
Seat 1: 1a1a1a1a folded on the Turn
Seat 2: 2a2a2a2a won ($0.57)
Seat 4: 4a4a4a4a folded before Flop
Seat 5: Hero (button) folded before Flop
"""

# the straddler goes all-in with a second straddle
ALL_IN = """Poker Hand #SD10000003: ShortDeck No Limit ($0.1) - 2020/06/08 20:06:34
Table 'SDRed3' 5-max Seat #2 is the button
Seat 1: 1a1a1a1a ($10 in chips)
Seat 2: Hero ($0.71 in chips)
Seat 3: 3a3a3a3a ($15.04 in chips)
Seat 5: 5a5a5a5a ($10 in chips)
Hero: posts the ante $0.1
3a3a3a3a: posts the ante $0.1
5a5a5a5a: posts the ante $0.1
1a1a1a1a: posts the ante $0.1
Hero: posts button blind $0.1
Hero: straddle $0.2
Hero: straddle $0.61 and is all-in
*** HOLE CARDS ***
Dealt to 1a1a1a1a
Dealt to Hero [6d 6c]
Dealt to 3a3a3a3a
Dealt to 5a5a5a5a
3a3a3a3a: calls $0.61
5a5a5a5a: folds
1a1a1a1a: calls $0.61
*** FLOP *** [7s Jc Td]
3a3a3a3a: checks
1a1a1a1a: bets $1.47
3a3a3a3a: folds
Uncalled bet ($1.47) returned to 1a1a1a1a
1a1a1a1a: shows [8h 9d] (Jacks-High Straight)
Hero: shows [6c 6d] (Pair of Sixes)
*** TURN *** [7s Jc Td] [Ad]
*** RIVER *** [7s Jc Td Ad] [Ks]
*** SHOWDOWN ***
1a1a1a1a collected $2.23 from pot
*** SUMMARY ***
Total pot $2.23
Board [7s Jc Td Ad Ks]
Seat 1: 1a1a1a1a won ($2.23) with Jacks-High Straight
Seat 2: Hero (button) showed [6d 6c] and lost with Pair of Sixes
Seat 3: 3a3a3a3a folded on the Flop
Seat 5: 5a5a5a5a folded before Flop
"""


@pytest.mark.parametrize('text, pot, rake, hero_left', [
    (FOLDS_FLOP, '0.12', '0', '12.21'),
    (FOLDS_PREFLOP, '0.60', '0.03', '8.03'),
    (ALL_IN, '2.23', '0', '0'),
    # the same with a small blind
    (FOLDS_FLOP.replace('button blind', 'small blind'), '0.12', '0', '12.21'),
])
def test_straddle_includes_the_blind(text, pot, rake, hero_left):
    config = Configuration.Config(file='HUD_config.test.xml')
    config.get_site_id = lambda name: 0
    hand = GGPokerToFpdb.GGPoker(config, in_path='gg.txt', autostart=False).processHand(text)
    assert (hand.totalpot, hand.rake) == (Decimal(pot), Decimal(rake))
    assert hand.stacks['Hero'] == Decimal(hero_left)
