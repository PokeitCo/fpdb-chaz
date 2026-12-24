#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Hands from club apps (PokerMaster, PokerBros, SupremaPoker, MPLPoker, ClubGG) that
used to be refused. The names, ids and amounts are made up.

Run with:  python -m pytest test_ClubAppHands.py
"""

from __future__ import unicode_literals

import pytest

import Configuration
import DerivedStats
import PokerStarsToFpdb
from decimal_wrapper import Decimal

# Bet and dealt twice from the flop. Antes and blinds come to $80 for everybody
TWICE_BOMB_POT = """PokerMaster Hand #1000000000000001: Omaha Pot Limit ($10/$20 USD) - 2020/04/01 12:00:00 UTC
Table 'made up one two' 6-max Seat #2 is the button
Seat 1: Ann ($2100 in chips)
Seat 2: Bob ($1600 in chips)
Seat 3: Cid ($2300 in chips)
Seat 4: Dee ($2400 in chips)
Seat 5: Eve ($2500 in chips)
Cid: posts the ante $70
Dee: posts the ante $60
Eve: posts the ante $80
Ann: posts the ante $80
Bob: posts the ante $80
Cid: posts small blind $10
Dee: posts big blind $20
*** HOLE CARDS ***
Dealt to Cid [2c 3c 4d 5d]
*** FIRST FLOP *** [Ah Kh 7c]
Cid: checks
Dee: checks
Eve: checks
Ann: checks
Bob: bets $400
Cid: folds
Dee: folds
Eve: folds
Ann: calls $400
*** FIRST TURN *** [Ah Kh 7c] [8d]
Ann: bets $1200
Bob: calls $1120 and is all-in
Uncalled bet ($80) returned to Ann
*** FIRST RIVER *** [Ah Kh 7c 8d] [2s]
*** SECOND FLOP *** [Jh Th 6c]
*** SECOND TURN *** [Jh Th 6c] [9d]
*** SECOND RIVER *** [Jh Th 6c 9d] [2h]
*** SHOW DOWN ***
Ann: shows [As Ks 9s 9c] (two pair, Aces and Kings)
Bob: shows [Ad Kd Qs Jc] (two pair, Aces and Jacks)
Ann collected $1700 from pot
Bob collected $1700 from pot
*** SUMMARY ***
Total pot $3440 | Rake $40
Hand was run twice
FIRST Board [Ah Kh 7c 8d 2s]
SECOND Board [Jh Th 6c 9d 2h]
Seat 1: Ann showed [As Ks 9s 9c] and won ($1700)
Seat 2: Bob (button) showed [Ad Kd Qs Jc] and won ($1700)
Seat 3: Cid (small blind) folded on the Flop
Seat 4: Dee (big blind) folded on the Flop
Seat 5: Eve folded on the Flop (didn't bet)
"""

# The same, won without a showdown
TWICE_FOLDED = """PokerMaster Hand #1000000000000002: Omaha Pot Limit ($10/$20 USD) - 2020/04/01 12:01:00 UTC
Table 'made up one two' 6-max Seat #4 is the button
Seat 1: Ann ($2100 in chips)
Seat 2: Bob ($2200 in chips)
Seat 3: Cid ($2300 in chips)
Seat 4: Dee ($2400 in chips)
Seat 5: Eve ($2500 in chips)
Eve: posts the ante $70
Ann: posts the ante $60
Bob: posts the ante $80
Cid: posts the ante $80
Dee: posts the ante $80
Eve: posts small blind $10
Ann: posts big blind $20
*** HOLE CARDS ***
Dealt to Cid [2c 3c 4d 5d]
*** FIRST FLOP *** [Ah Kh 7c]
Eve: bets $100
Ann: calls $100
Bob: folds
Cid: folds
Dee: folds
*** FIRST TURN *** [Ah Kh 7c] [8d]
Eve: checks
Ann: checks
*** FIRST RIVER *** [Ah Kh 7c 8d] [2s]
Eve: checks
Ann: bets $500
Eve: folds
Uncalled bet ($500) returned to Ann
*** SECOND FLOP *** [Jh Th 6c]
*** SECOND TURN *** [Jh Th 6c] [9d]
*** SECOND RIVER *** [Jh Th 6c 9d] [2h]
Ann collected $570 from pot
*** SUMMARY ***
Total pot $600 | Rake $30
Hand was run twice
FIRST Board [Ah Kh 7c 8d 2s]
SECOND Board [Jh Th 6c 9d 2h]
Seat 1: Ann (big blind) collected ($570)
Seat 2: Bob folded on the Flop (didn't bet)
Seat 3: Cid folded on the Flop (didn't bet)
Seat 4: Dee (button) folded on the Flop (didn't bet)
Seat 5: Eve (small blind) folded on the River
"""

# Raised before the flop, then bet and dealt twice from the flop
TWICE_RAISED = """PokerMaster Hand #1000000000000007: Omaha Pot Limit ($10/$20 USD) - 2020/04/01 12:06:00 UTC
Table 'made 10/20 up' 6-max Seat #3 is the button
Seat 1: Ann ($2100 in chips)
Seat 2: Bob ($2200 in chips)
Seat 3: Cid ($2300 in chips)
Seat 4: Dee ($2000 in chips)
Seat 5: Eve ($2500 in chips)
Dee: posts the ante $6
Eve: posts the ante $6
Ann: posts the ante $6
Bob: posts the ante $6
Cid: posts the ante $6
Dee: posts small blind $10
Eve: posts big blind $20
*** HOLE CARDS ***
Dealt to Cid [2c 3c 4d 5d]
Ann: folds
Bob: raises $70 to $90
Cid: folds
Dee: folds
Eve: calls $70
*** FIRST FLOP *** [Ah Kh 7c]
Eve: checks
Bob: checks
*** FIRST TURN *** [Ah Kh 7c] [8d]
Eve: bets $200
Bob: calls $200
*** FIRST RIVER *** [Ah Kh 7c 8d] [2s]
Eve: bets $600
Bob: calls $600
*** SECOND FLOP *** [Jh Th 6c]
*** SECOND TURN *** [Jh Th 6c] [9d]
*** SECOND RIVER *** [Jh Th 6c 9d] [2h]
*** SHOW DOWN ***
Bob: shows [As Ks 9s 9c] (a pair of Aces)
Eve: shows [Ad Kd Qs Jc] (a pair of Aces)
Eve collected $880 from pot
Bob collected $880 from pot
*** SUMMARY ***
Total pot $1820 | Rake $60
Hand was run twice
FIRST Board [Ah Kh 7c 8d 2s]
SECOND Board [Jh Th 6c 9d 2h]
Seat 1: Ann folded before Flop (didn't bet)
Seat 2: Bob showed [As Ks 9s 9c] and won ($880)
Seat 3: Cid (button) folded before Flop (didn't bet)
Seat 4: Dee (small blind) folded before Flop
Seat 5: Eve (big blind) showed [Ad Kd Qs Jc] and won ($880)
"""

# Nobody posts the small blind; the summary names two blinds for one player
NO_SMALL_BLIND = """PokerMaster Hand #1000000000000003: Omaha Pot Limit ($10/$20 USD) - 2020/04/01 12:02:00 UTC
Table 'made_up_10' 6-max Seat #3 is the button
Seat 1: pp1001 ($2100 in chips)
Seat 2: pp1002 ($2200 in chips)
Seat 3: pp1003 ($2300 in chips)
Seat 5: pp1004 ($2400 in chips)
# {"gt":"PLO","tn":"made_up_10","tid":1,"pn":{"0":"Ann","1":"Bob","2":"Cid","4":"Dee"},"pids":{"0":1001,"1":1002,"2":1003,"4":1004}}
pp1004: posts big blind $20
*** HOLE CARDS ***
Dealt to pp1002 [2c 3c 4d 5d]
pp1001: raises $30 to $50
pp1002: folds
pp1003: calls $50
pp1004: calls $30
*** FLOP *** [Ah Kh 7c]
pp1004: checks
pp1001: bets $80
pp1003: calls $80
pp1004: raises $320 to $400
pp1001: folds
pp1003: folds
Uncalled bet ($320) returned to pp1004
pp1004 collected $370.50 from pot
*** SUMMARY ***
Total pot $390 | Rake $19.50
Board [Ah Kh 7c]
Seat 1: pp1001 folded on the Flop
Seat 2: pp1002 folded before Flop (didn't bet)
Seat 3: pp1003 (button) folded on the Flop
Seat 5: pp1004 (big blind) (small blind) collected ($370.50)
"""

# The same, with nothing to win
WALK = """PokerMaster Hand #1000000000000004: Omaha Pot Limit ($3/$6 USD) - 2020/04/01 12:03:00 UTC
Table 'made_up_3' 6-max Seat #2 is the button
Seat 1: pp1001 ($2100 in chips)
Seat 2: pp1002 ($2200 in chips)
Seat 6: pp1003 ($2300 in chips)
pp1003: posts big blind $6
*** HOLE CARDS ***
Dealt to pp1001 [2c 3c 4d 5d]
pp1001: folds
pp1002: folds
Uncalled bet ($6) returned to pp1003
*** SUMMARY ***
Total pot $0 | Rake $0
Seat 1: pp1001 folded before Flop (didn't bet)
Seat 2: pp1002 (button) folded before Flop (didn't bet)
Seat 6: pp1003 (big blind) (small blind) collected ($0)
"""

# 'Bomb Pot' in the header, and the rake so far on every street line
BOMB_POT = """SupremaPoker Hand #1000005:  Bomb Pot 6 Card Omaha Pot Limit (¥2/¥4 CNY) - 2025/04/01 12:04:00 UTC
Table 'AAAA:made,Table:up one' 8-max Seat #3 is the button
Seat 1: 90001 (¥2100 in chips)
Seat 2: Bob (¥2200 in chips)
Seat 3: Cid (¥2300 in chips)
Seat 4: Dee (¥70 in chips)
90001: posts the ante ¥10
Bob: posts the ante ¥10
Cid: posts the ante ¥10
Dee: posts the ante ¥10
*** HOLE CARDS ***
*** FLOP *** [Ah Kh 7c] {Rake: ¥0}
Dee: checks
90001: checks
Bob: checks
Cid: checks
*** TURN *** [Ah Kh 7c] [8d] {Rake: ¥0}
Dee: bets ¥20
90001: folds
Bob: calls ¥20
Cid: folds
*** RIVER *** [Ah Kh 7c 8d] [2s] {Rake: ¥0}
Dee: bets ¥40 and is all-in
Bob: calls ¥40
*** SHOW DOWN ***
Dee: mucks hand
Bob: mucks hand
Dee collected ¥76 from pot
Bob collected ¥76 from pot
*** SUMMARY ***
Total pot ¥160 | Rake ¥8
Board [Ah Kh 7c 8d 2s]
Seat 1: 90001 (big blind) folded on the Turn
Seat 2: Bob showed [As Ks 9s 9c 3h 4h]
Seat 3: Cid (button) folded on the Turn
Seat 4: Dee (small blind) showed [Ad Kd Qs Jc 5h 6h]
"""

# The summary leaves out one of the two winners, who mucked
MUCKED_WINNER = """SupremaPoker Hand #1000006:  5 Card Omaha Pot Limit (¥2/¥4 CNY) - 2025/04/01 12:05:00 UTC
Table 'AAAA:12345,Table:up one' 8-max Seat #5 is the button
Seat 3: Cid (¥2100 in chips)
Seat 4: Dee (¥2200 in chips)
Seat 5: Eve (¥2300 in chips)
Seat 6: Fay (¥2400 in chips)
Seat 7: Gus (¥2500 in chips)
Fay: posts small blind ¥2
Gus: posts big blind ¥4
*** HOLE CARDS ***
Dealt to Cid [As Ks 9s 9c 3h]
Cid: raises ¥8 to ¥12
Dee: folds
Eve: folds
Fay: folds
Gus: calls ¥8
*** FLOP *** [Ah Kh 7c] {Rake: ¥0}
Gus: checks
Cid: checks
*** TURN *** [Ah Kh 7c] [8d] {Rake: ¥0}
Gus: checks
Cid: checks
*** RIVER *** [Ah Kh 7c 8d] [2s] {Rake: ¥0}
Gus: bets ¥16
Cid: calls ¥16
*** SHOW DOWN ***
Gus: mucks hand
Cid: shows [As Ks 9s 9c 3h] (two pair, Aces and Kings)
Gus collected ¥27 from pot
Cid collected ¥27 from pot
*** SUMMARY ***
Total pot ¥58 | Rake ¥4
Board [Ah Kh 7c 8d 2s]
Seat 3: Cid showed [As Ks 9s 9c 3h] and won (¥27) with two pair, Aces and Kings
Seat 4: Dee folded before Flop (didn't bet)
Seat 5: Eve (button) folded before Flop (didn't bet)
Seat 6: Fay (small blind) folded before Flop
Seat 7: Gus (big blind) showed [Ad Kd Qs Jc 5h]
"""

# One player 'collected' nothing
WON_NOTHING = """ClubGG Hand #1000008:  5 Card Omaha Pot Limit (¥2/¥4 CNY) - 2025/04/01 12:05:00 UTC
Table 'AAAA:12345,Table:up one' 8-max Seat #5 is the button
Seat 3: Cid (¥2100 in chips)
Seat 4: Dee (¥2200 in chips)
Seat 5: Eve (¥2300 in chips)
Seat 6: Fay (¥2400 in chips)
Seat 7: Gus (¥2500 in chips)
Fay: posts small blind ¥2
Gus: posts big blind ¥4
*** HOLE CARDS ***
Dealt to Cid [As Ks 9s 9c 3h]
Cid: raises ¥8 to ¥12
Dee: folds
Eve: folds
Fay: folds
Gus: calls ¥8
*** FLOP *** [Ah Kh 7c] {Rake: ¥0}
Gus: checks
Cid: checks
*** TURN *** [Ah Kh 7c] [8d] {Rake: ¥0}
Gus: checks
Cid: checks
*** RIVER *** [Ah Kh 7c 8d] [2s] {Rake: ¥0}
Gus: bets ¥16
Cid: calls ¥16
*** SHOW DOWN ***
Gus: mucks hand
Cid: shows [As Ks 9s 9c 3h] (two pair, Aces and Kings)
Gus collected ¥58 from pot
Cid collected ¥0 from pot
*** SUMMARY ***
Total pot ¥54 | Rake ¥4
Board [Ah Kh 7c 8d 2s]
Seat 3: Cid showed [As Ks 9s 9c 3h] and won (¥27) with two pair, Aces and Kings
Seat 4: Dee folded before Flop (didn't bet)
Seat 5: Eve (button) folded before Flop (didn't bet)
Seat 6: Fay (small blind) folded before Flop
Seat 7: Gus (big blind) showed [Ad Kd Qs Jc 5h]
"""


# The straddler also posts a missed big blind, which is dead: the summary names them (straddle)
STRADDLE_AND_BIG_BLIND = """PokerBros Hand #1000000000000011:  5 Card Omaha Pot Limit (₹10/₹20 - Ante ₹6 INR) - 2025/04/01 12:00:00 UTC
Table 'made:up,Table:one two' 6-max Seat #6 is the button
Seat 1: Ann (₹3000 in chips)
Seat 2: Bob (₹14000 in chips)
Seat 3: Cid (₹8000 in chips)
Seat 4: Dee (₹7000.5 in chips)
Seat 5: Eve (₹4000 in chips)
Seat 6: Fay (₹40000.4 in chips)
Ann: posts small blind ₹10
Bob: posts big blind ₹20
Eve: posts straddle ₹40
Eve: posts big blind ₹20
Ann: posts the ante ₹6
Bob: posts the ante ₹6
Cid: posts the ante ₹6
Dee: posts the ante ₹6
Eve: posts the ante ₹6
Fay: posts the ante ₹6
*** HOLE CARDS ***
Dealt to Cid [2c 3c 4d 5d 9h]
Fay: folds
Ann: calls ₹30
Bob: folds
Cid: folds
Dee: folds
Eve: checks
*** FLOP *** [Ah Kh 7c]
Ann: checks
Eve: bets ₹120
Ann: folds
Uncalled bet (₹120) returned to Eve
Eve collected ₹156 from pot
*** SUMMARY ***
Total pot ₹156 | Rake ₹0
Board [Ah Kh 7c]
Seat 1: Ann (small blind) folded on the Flop
Seat 2: Bob (big blind) folded before Flop
Seat 3: Cid folded before Flop (didn't bet)
Seat 4: Dee folded before Flop (didn't bet)
Seat 5: Eve (straddle) collected (₹156)
Seat 6: Fay (button) folded before Flop (didn't bet)
Hand 1000000000000011 at 2025/04/01 12:00:00
"""

# Everybody folds to the straddle
STRADDLE_WALK = """PokerBros Hand #1000000000000012:  5 Card Omaha Pot Limit (₹10/₹20 - Ante ₹10 INR) - 2025/04/01 12:01:00 UTC
Table 'made:up,Table:one two' 6-max Seat #2 is the button
Seat 1: Ann (₹3000 in chips)
Seat 2: Bob (₹14000 in chips)
Seat 3: Cid (₹8000 in chips)
Seat 4: Dee (₹7000.5 in chips)
Seat 5: Eve (₹4000 in chips)
Cid: posts small blind ₹10
Dee: posts big blind ₹20
Bob: posts straddle ₹40
Ann: posts the ante ₹10
Bob: posts the ante ₹10
Cid: posts the ante ₹10
Dee: posts the ante ₹10
Eve: posts the ante ₹10
*** HOLE CARDS ***
Cid: folds
Dee: folds
Eve: folds
Ann: folds
Uncalled bet (₹20) returned to Bob
Bob collected ₹100 from pot
*** SUMMARY ***
Total pot ₹100 | Rake ₹0
Seat 1: Ann folded before Flop (didn't bet)
Seat 2: Bob (straddle) collected (₹100)
Seat 3: Cid (small blind) folded before Flop
Seat 4: Dee (big blind) folded before Flop
Seat 5: Eve folded before Flop (didn't bet)
Hand 1000000000000012 at 2025/04/01 12:01:00
"""

# The straddler wins at the showdown
STRADDLE_SHOWN = """PokerBros Hand #1000000000000013:  5 Card Omaha No Limit ($1/$2 - Ante $1 USD) - 2025/04/01 12:02:00 UTC
Table 'made:up,Table:one two' 6-max Seat #2 is the button
Seat 1: Ann ($300 in chips)
Seat 2: Bob ($400 in chips)
Seat 3: Cid ($500 in chips)
Seat 4: Dee ($600 in chips)
Seat 5: Eve ($700 in chips)
Cid: posts small blind $1
Dee: posts big blind $2
Eve: posts straddle $4
Ann: posts the ante $1
Bob: posts the ante $1
Cid: posts the ante $1
Dee: posts the ante $1
Eve: posts the ante $1
*** HOLE CARDS ***
Ann: folds
Bob: folds
Cid: folds
Dee: calls $2
Eve: checks
*** FLOP *** [Ah Kh 7c]
Dee: checks
Eve: checks
*** TURN *** [Ah Kh 7c] [2d]
Dee: checks
Eve: checks
*** RIVER *** [Ah Kh 7c 2d] [3s]
Dee: bets $6
Eve: calls $6
*** SHOW DOWN ***
Dee: shows [Qs Qd 9c 8c 4h] (a pair of Queens)
Eve: shows [As Ks 9d 8d 4s] (two pair, Aces and Kings)
Eve collected $26 from pot
*** SUMMARY ***
Total pot $26 | Rake $0
Board [Ah Kh 7c 2d 3s]
Seat 1: Ann folded before Flop (didn't bet)
Seat 2: Bob (button) folded before Flop (didn't bet)
Seat 3: Cid (small blind) folded before Flop
Seat 4: Dee (big blind) showed [Qs Qd 9c 8c 4h] and lost with a pair of Queens
Seat 5: Eve (straddle) showed [As Ks 9d 8d 4s] and won ($26) with two pair, Aces and Kings
Hand 1000000000000013 at 2025/04/01 12:02:00
"""

# All-in before the cards, written as 'small & big blinds'; the big blind straddles too
ALL_IN_BLIND = """PokerMaster Hand #1000000000000022: Omaha Pot Limit ($10/$20 USD) - 2020/04/01 12:03:00 UTC
Table 'made up one two' 6-max Seat #3 is the button
Seat 1: Ann ($5000 in chips)
Seat 2: Bob ($3006 in chips)
Seat 3: Cid ($3606 in chips)
Seat 4: Dee ($1100.2 in chips)
Seat 5: Eve ($1000 in chips)
Dee: posts the ante $6
Eve: posts the ante $6
Ann: posts the ante $6
Bob: posts the ante $6
Cid: posts the ante $6
Dee: posts small blind $10
Eve: posts big blind $20
Eve: posts straddle $20
Bob: posts small & big blinds $3000 and is all-in
*** HOLE CARDS ***
Dealt to Cid [2c 3c 4d 5d]
Cid: raises $610 to $3600 and is all-in
Dee: folds
Eve: folds
Ann: folds
Uncalled bet ($600) returned to Cid
*** FIRST FLOP *** [Ah Kh 7c]
*** FIRST TURN *** [Ah Kh 7c] [8d]
*** FIRST RIVER *** [Ah Kh 7c 8d] [2s]
*** SECOND FLOP *** [Jh Th 6c]
*** SECOND TURN *** [Jh Th 6c] [9d]
*** SECOND RIVER *** [Jh Th 6c 9d] [2h]
*** SHOW DOWN ***
Bob: shows [Qd 6d Qs Jc] (a straight, Eight to Queen)
Cid: shows [2c 3c 4d 5d] (a pair of Deuces)
Cid collected $3010 from pot
Bob collected $3010 from pot
*** SUMMARY ***
Total pot $6080 | Rake $60.00
Hand was run twice
FIRST Board [Ah Kh 7c 8d 2s]
SECOND Board [Jh Th 6c 9d 2h]
Seat 1: Ann folded before Flop (didn't bet)
Seat 2: Bob showed [Qd 6d Qs Jc] and won ($3010)
Seat 3: Cid (button) showed [2c 3c 4d 5d] and won ($3010)
Seat 4: Dee (small blind) folded before Flop
Seat 5: Eve (big blind) folded before Flop
"""

# A bomb pot checked down to the river, then dealt a second time
CHECKED_DOWN = """PokerMaster Hand #1000000000000021: Omaha Pot Limit ($10/$20 USD) - 2020/04/01 12:00:00 UTC
Table 'made up one two' 6-max Seat #1 is the button
Seat 1: Ann ($2000 in chips)
Seat 2: Bob ($1500.4 in chips)
Seat 3: Cid ($2000 in chips)
Seat 4: Dee ($1700 in chips)
Seat 5: Eve ($5000.17 in chips)
Bob: posts the ante $50
Cid: posts the ante $40
Dee: posts the ante $60
Eve: posts the ante $60
Ann: posts the ante $60
Bob: posts small blind $10
Cid: posts big blind $20
*** HOLE CARDS ***
Dealt to Cid [2c 3c 4d 5d]
*** FIRST FLOP *** [Ah Kh 7c]
Bob: checks
Cid: checks
Dee: checks
Eve: checks
Ann: checks
*** FIRST TURN *** [Ah Kh 7c] [8d]
Bob: checks
Cid: checks
Dee: checks
Eve: checks
Ann: checks
*** FIRST RIVER *** [Ah Kh 7c 8d] [2s]
Bob: checks
Cid: checks
Dee: checks
Eve: checks
Ann: checks
*** SECOND FLOP *** [Jh Th 6c]
*** SECOND TURN *** [Jh Th 6c] [9d]
*** SECOND RIVER *** [Jh Th 6c 9d] [2h]
*** SHOW DOWN ***
Ann: shows [4s 6s 9s 9c] (high card Ace)
Bob: shows [Qd 6d Qs Jc] (a pair of Queens)
Cid: shows [2c 3c 4d 5d] (a pair of Deuces)
Dee: shows [Ad Kd 3s 4c] (two pair, Aces and Kings)
Eve: shows [Ac Tc 3h 5s] (two pair, Aces and Tens)
Cid collected $140 from pot
Dee collected $140 from pot
*** SUMMARY ***
Total pot $300 | Rake $20
Hand was run twice
FIRST Board [Ah Kh 7c 8d 2s]
SECOND Board [Jh Th 6c 9d 2h]
Seat 1: Ann (button) showed [4s 6s 9s 9c] and lost
Seat 2: Bob (small blind) showed [Qd 6d Qs Jc] and lost
Seat 3: Cid (big blind) showed [2c 3c 4d 5d] and won ($140)
Seat 4: Dee showed [Ad Kd 3s 4c] and won ($140)
Seat 5: Eve showed [Ac Tc 3h 5s] and lost
"""

# The blinds fold too, to a button who put in only the ante
FOLDED_TO_THE_BUTTON = """PokerMaster Hand #1000000000000023: Omaha Pot Limit ($5/$10 USD) - 2020/04/01 12:04:00 UTC
Table 'made up one' 6-max Seat #1 is the button
Seat 1: Ann ($3000.75 in chips)
Seat 4: Bob ($7000.70 in chips)
Seat 5: Cid ($1300.23 in chips)
# {"a":"b","c":{"0":"d","3":12345}}
Bob: posts the ante $2
Cid: posts the ante $2
Ann: posts the ante $2
Bob: posts big blind $10
*** HOLE CARDS ***
Dealt to Ann [2c 3c 4d 5d]
Cid: folds
Bob: folds
Ann collected $16 from pot
*** SUMMARY ***
Total pot $16 | Rake $0
Seat 1: Ann (button) collected ($16)
Seat 4: Bob (big blind) (small blind) folded before Flop
Seat 5: Cid folded before Flop (didn't bet)
"""


@pytest.fixture(scope='module')
def read():
    config = Configuration.Config(file='HUD_config.test.xml')
    config.get_site_id = lambda name: 0

    def read(text):
        hhc = PokerStarsToFpdb.PokerStars(config, in_path='-', autostart=False, sitename='PokerStars')
        hhc.setFileType('', 'utf8')
        return hhc.processHand(text)
    return read


def won(hand):
    return dict((player, Decimal(amount)) for player, amount in hand.collectees.items())


@pytest.mark.parametrize('text, pot, rake, winners', [
    (TWICE_BOMB_POT, '3440', '40', {'Ann': '1700', 'Bob': '1700'}),
    (TWICE_FOLDED, '600', '30', {'Ann': '570'}),
    (TWICE_RAISED, '1820', '60', {'Bob': '880', 'Eve': '880'}),
    (NO_SMALL_BLIND, '390', '19.50', {'pp1004': '370.50'}),
    (WALK, '0', '0', {'pp1003': '0'}),
    (BOMB_POT, '160', '8', {'Dee': '76', 'Bob': '76'}),
    (MUCKED_WINNER, '58', '4', {'Gus': '27', 'Cid': '27'}),
    (WON_NOTHING, '58', '4', {'Gus': '54', 'Cid': '0'}),
    (STRADDLE_AND_BIG_BLIND, '156', '0', {'Eve': '156'}),
    (STRADDLE_WALK, '100', '0', {'Bob': '100'}),
    (STRADDLE_SHOWN, '26', '0', {'Eve': '26'}),
    (ALL_IN_BLIND, '6080', '60', {'Bob': '3010', 'Cid': '3010'}),
    (CHECKED_DOWN, '300', '20', {'Cid': '140', 'Dee': '140'}),
    (FOLDED_TO_THE_BUTTON, '16', '0', {'Ann': '16'}),
], ids=['twice, bomb pot', 'twice, folded', 'twice, raised', 'no small blind', 'walk', 'bomb pot', 'mucked winner', 'won nothing',
        'straddle and big blind', 'straddle walk', 'straddle shown', 'all-in blind', 'checked down', 'folded to the button'])
def test_pot_rake_and_winners(read, text, pot, rake, winners):
    hand = read(text)
    assert (hand.totalpot, hand.rake) == (Decimal(pot), Decimal(rake))
    assert won(hand) == dict((player, Decimal(amount)) for player, amount in winners.items())


@pytest.mark.parametrize('name', ['RedDragon', 'Pokerrr2', 'ClubGG'])
@pytest.mark.parametrize('text, pot', [(ALL_IN_BLIND, 6080), (CHECKED_DOWN, 300), (FOLDED_TO_THE_BUTTON, 16)])
def test_other_club_apps_and_a_byte_order_mark(read, text, pot, name):
    hand = read('\ufeff' + text.replace('PokerMaster', name))
    assert (hand.sitename, hand.totalpot) == (name, pot)


def test_the_cards_a_straddler_shows_are_kept(read):
    assert read(STRADDLE_SHOWN).join_holecards('Eve').split(' ') == ['As', 'Ks', '9d', '8d', '4s']


@pytest.mark.parametrize('text, winner, net', [
    (STRADDLE_AND_BIG_BLIND, 'Eve', 9000), (STRADDLE_WALK, 'Bob', 7000), (FOLDED_TO_THE_BUTTON, 'Ann', 1400)])
def test_what_the_winner_put_in(read, text, winner, net):
    hand = read(text)
    hand.dbid_pids = dict((player[1], player[0]) for player in hand.players)
    stats = DerivedStats.DerivedStats()
    stats.getStats(hand)
    assert stats.getHandsPlayers()[winner]['totalProfit'] == net


def test_both_boards_and_the_bets_are_kept(read):
    hand = read(TWICE_BOMB_POT)
    assert hand.runItTimes == 2
    assert (hand.board['RIVER1'], hand.board['RIVER2']) == (['2s'], ['2h'])
    assert [len(hand.actions[street]) for street in ('PREFLOP', 'FLOP', 'TURN', 'RIVER')] == [0, 9, 2, 0]


@pytest.mark.parametrize('text, seen', [(TWICE_FOLDED, 5), (TWICE_BOMB_POT, 5), (BOMB_POT, 4), (TWICE_RAISED, 2)])
def test_everybody_who_paid_the_ante_sees_the_flop_of_a_bomb_pot(read, text, seen):
    hand = read(text)
    hand.dbid_pids = dict((player[1], player[0]) for player in hand.players)
    stats = DerivedStats.DerivedStats()
    stats.getStats(hand)
    assert stats.getHands()['playersAtStreet1'] == seen
