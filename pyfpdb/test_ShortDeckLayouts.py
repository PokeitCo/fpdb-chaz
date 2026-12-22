#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Short deck (6+) hands in layouts that used to be rejected: the players and
hand numbers are made up, the money and the lines are as the sites write them.

Run with:  python -m pytest test_ShortDeckLayouts.py
"""

from __future__ import unicode_literals

from decimal import Decimal

import pytest

import Configuration
import PartyPokerToFpdb
import PokerStarsToFpdb
import WinningToFpdb

# The button wins his own ante back when everybody folds
PARTY_FOLD = """***** Hand History For Game 1600000000001a00aaaaaaa *****
0.02/0.04 ShortDeck Texas Holdem Game Table (NL) - Mon Jul 12 12:11:12 EDT 2021
Table Short Deck [$2-$4 Buy-in] 4 (Real Money) -- Seat 5 is the button
Total number of players : 2/6
Seat 5: Hero ($2)
Seat 6: Player2 ($4)
Hero posts ante (0.02)
Hero posts button ante (0.02)
Player2 posts ante (0.02)
** Dealing down cards **
Dealt to Hero [ 8d, Kc ]
Player2 folds 
** Summary **
Main Pot: $0.04 Rake: $0.0
Hero balance $2.02, bet $0.04, collected $0.06, net +$0.02
Player2 balance $3.98, lost $0.02 (folded)
"""

PARTY_ALLIN = """***** Hand History For Game 1600000000002a00aaaaaaa *****
0.05/0.10 ShortDeck Texas Holdem Game Table (NL) - Wed Mar 04 11:48:38 EST 2020
Table Short Deck [$5-$10 Buy-in] 14 (Real Money) -- Seat 5 is the button
Total number of players : 6/6
Seat 1: Player1 ($6.17)
Seat 2: Player2 ($13.34)
Seat 3: Player3 ($11.59)
Seat 4: Hero ($9.82)
Seat 5: Player5 ($11.37)
Seat 6: Player6 ($10.65)
Player1 posts ante (0.05)
Player2 posts ante (0.05)
Player3 posts ante (0.05)
Hero posts ante (0.05)
Player5 posts ante (0.05)
Player5 posts button ante (0.05)
Player6 posts ante (0.05)
** Dealing down cards **
Dealt to Hero [ 7c, Ac ]
Player6 calls (0.05)
Player1 folds
Player2 calls (0.05)
Player3 folds
Hero calls (0.05)
Player5 checks
** Dealing Flop ** : [ 9c, 6s, As ]
Player6 bets (0.39)
Player2 folds
Hero calls (0.39)
Player5 calls (0.39)
** Dealing Turn ** : [ Kc ]
Player6 bets (1.31)
Hero calls (1.31)
Player5 calls (1.31)
** Dealing River ** : [ Kh ]
Player6 checks
Hero checks
Player5 bets (9.57)
Player5 is all-In.
Player6 folds
Hero calls (8.02)
Hero is all-In.
Creating Main Pot with $ 20.92 with Hero
** Summary **
Main Pot: $20.92 Rake: $0.72
Board: [ 9c, 6s, As, Kc, Kh ]
Player1 balance $6.12, lost $0.05 (folded)
Player2 balance $13.24, lost $0.10 (folded)
Player3 balance $11.54, lost $0.05 (folded)
Hero balance $20.92, bet $9.82, collected $20.92, net +$11.10[ 7c, Ac ] [ two pairs, aces and kings -- Ac,As,Kc,Kh,9c ]
Player5 balance $1.55, bet $11.37, collected $1.55, lost $9.82[ Ts, 7s ] [ a pair of kings -- As,Kc,Kh,Ts,9c ]
Player6 balance $8.85, lost $1.80 (folded)
"""

# Mac client: the header has the ante, and there are spaces inside the brackets
PARTY_MAC = """***** Hand History for Game 18500000073 *****
$0.25 USD Short Deck NL - Thursday,May 2, 14:37:33 BST 2019
Table Short Deck NLH 25 10 ( Real Money )
Seat 4 is the button
Total number of players : 2/6
seat 4: Player4 ( $45.92 USD )
seat 6: Hero ( $25.25 USD )
Player4 posts ante [$0.25 USD]
Hero posts ante [$0.25 USD]
Player4 Posts button blind [ $0.25 USD ]
** Dealing down cards **
Dealt to Hero [ Ks, 9s ]
Hero raises [ $0.50 USD ]
Player4 is all-In  [ $45.42 USD ]
Hero is all-In  [ $24.50 USD ]
** Dealing Flop ** [ Qh, 8c, As ]
** Dealing Turn ** [ Th ]
** Dealing River ** [ Jd ]
Hero shows [ Ks, 9s ]a straight, Ten to Ace.
Player4 shows [ Tc, Td ]three of a kind, Tens.
Player4 wins $20.67 USD from the side pot 1 with three of a kind, Tens.
Hero wins $49 USD from the main pot with a straight, Ten to Ace.
"""

# A button blind without "USD" used to be missed
PARTY_NO_USD = """***** Hand History for Game 18500000074 *****
$0.02/$0.04 USD NL Short Deck - Monday, April 15, 00:13:19 MSK 2019
Table Short Deck NLH 2 3 (Real Money)
Seat 1 is the button
Total number of players : 2/6 
Seat 3: Hero ( $2.40 USD )
Seat 1: Player1 ( $3.46 USD )
Player1 posts ante [$0.02 USD]
Hero posts ante [$0.02 USD]
Player1 posts button blind [$0.02] 
** Dealing down cards **
Dealt to Hero [ Ah 9c ]
Hero folds
Player1 does not show cards.
Player1 wins $0.06 USD
"""

WINNING = """Game started at: 2018/9/8 16:47:24
Game ID: 1200000001 0.05/0.10 6+ (PRR) - 2 (Short Deck Hold'em)
Seat 4 is the button
Seat 1: Player1 (10).
Seat 3: Hero (10.98).
Seat 4: Player4 (9.48).
Player Player1 has small blind (0.05)
Player Hero has big blind (0.10)
Player Player1 received a card.
Player Player1 received a card.
Player Hero received card: [Ac]
Player Hero received card: [Ks]
Player Player4 received a card.
Player Player4 received a card.
Player Player4 folds
Player Player1 raises (0.25)
Player Hero raises (0.80)
Player Player1 calls (0.60)
*** FLOP ***: [10s Jh Qs]
Player Player1 checks
Player Hero checks
*** TURN ***: [10s Jh Qs] [Qd]
Player Player1 bets (1.20)
Player Hero calls (1.20)
*** RIVER ***: [10s Jh Qs Qd] [Kh]
Player Player1 checks
Player Hero bets (1.99)
Player Player1 calls (1.99)
------ Summary ------
Pot: 7.78. Rake 0.32. JP fee 0.08
Board: [10s Jh Qs Qd Kh]
*Player Player1 shows: Three Of Kind of Qs [Qh As]. Bets: 4.09. Collects: 7.78. Wins: 3.69.
Player Hero shows: Straight to A [Ac Ks]. Bets: 4.09. Collects: 0. Loses: 4.09.
Player Player4 does not show cards.Bets: 0. Collects: 0. Wins: 0.
Game ended at: 2018/9/8 16:48:6
"""

GERMAN = """PokerStars Hand Nr. 200000030001: 6+ Hold'em No Limit (Button Blind $0.50 - Ante $0.50 USD) - 17.12.2022 0:47:10 MEZ [16.12.2022 18:47:10 ET]
Tisch 'Savo' 6-max Platz #2 ist der Dealer
Platz 1: Player1 ($235.68 Chips )
Platz 2: Player2 ($9.83 Chips )
Platz 3: Hero ($46.86 Chips )
Platz 5: Player5 ($23.23 Chips )
Platz 6: Player6 ($98.58 Chips )
Player2: setzt Button-Blind $0.50
Player1: setzt Ante: $0.50
Player2: setzt Ante: $0.50
Hero: setzt Ante: $0.50
Player5: setzt Ante: $0.50
Player6: setzt Ante: $0.50
*** HOLE CARDS ***
Hero bekommt: [As Qd]
Hero: erhöht $3.50 auf $4
Player5: passt
Player6: passt
Player1: passt
Player2: geht mit $3.50
*** FLOP *** [Qc Th Js]
Hero: setzt $9.98
Player2: geht mit $5.33 und ist All-in
Der nicht gecallte Einsatz ($4.65) ging zurück an Hero
*** TURN *** [Qc Th Js] [7d]
*** RIVER *** [Qc Th Js 7d] [Td]
*** SHOWDOWN ***
Hero: zeigt [As Qd] (Zwei Paare, Damen und Zehnen)
Player2: zeigt [Ad Jd] (Zwei Paare, Buben und Zehnen)
Hero gewinnt $20.10 aus dem Pot
*** ZUSAMMENFASSUNG ***
Pot gesamt: $21.16 | Rake: $1.06
Board: [Qc Th Js 7d Td]
Platz 1: Player1 passt vor dem Flop (hat nicht gesetzt)
Platz 2: Player2 (Button-Blind) zeigt [Ad Jd] und verliert mit Zwei Paare, Buben und Zehnen
Platz 3: Hero zeigt [As Qd] und gewinnt ($20.10) mit Zwei Paare, Damen und Zehnen
Platz 5: Player5 passt vor dem Flop (hat nicht gesetzt)
Platz 6: Player6 passt vor dem Flop (hat nicht gesetzt)
"""

HOME_GAME = """PokerStars Home Game Hand #200000030003: {Club #1000001} Tournament #2000000001, 1000+0 6+ Hold'em No Limit - Level III (Button Blind 20 - Ante 20 ) - 2020/11/28 20:52:10 CET [2020/11/28 14:52:10 ET]
Table '2000000001 1' 6-max Seat #1 is the button
Seat 1: Player1 (1500 in chips) 
Seat 2: Hero (1500 in chips) 
Player1: posts button blind 20
Player1: posts the ante 20
Hero: posts the ante 20
*** HOLE CARDS ***
Dealt to Hero [9s Jh]
Hero: calls 20
Player1: checks 
*** FLOP *** [Td 7d Ts]
Hero: bets 40
Player1: folds 
Uncalled bet (40) returned to Hero
Hero collected 80 from pot
Hero: doesn't show hand 
*** SUMMARY ***
Total pot 80 | Rake 0 
Board [Td 7d Ts]
Seat 1: Player1 (button blind) folded on the Flop
Seat 2: Hero collected (80)
"""

ENGLISH = """PokerStars Hand #200000030002: 6+ Hold'em No Limit (Button Blind%s$0.25 - Ante%s$0.25 USD) - 2022/01/31 21:13:40 CET [2022/01/31 15:13:40 ET]
Table 'Illyria III' 6-max Seat #5 is the button
Seat 1: Player1 ($24.38 in chips) 
Seat 5: Hero ($182.25 in chips) 
Hero: posts button blind $0.25
Player1: posts the ante $0.25
Hero: posts the ante $0.25
*** HOLE CARDS ***
Dealt to Hero [9s Jh]
Player1: calls $0.25
Hero: checks 
*** FLOP *** [Td 7d Ts]
Player1: bets $1.43
Hero: folds 
Uncalled bet ($1.43) returned to Player1
Player1 collected $0.95 from pot
Player1: doesn't show hand 
*** SUMMARY ***
Total pot $1 | Rake $0.05 
Board [Td 7d Ts]
Seat 1: Player1 collected ($0.95)
Seat 5: Hero (button blind) folded on the Flop
"""

# converter, hand, pot, rake, who collects what, cards shown, short deck blind
HANDS = [
    (PartyPokerToFpdb.PartyPoker, PARTY_FOLD,  '0.04',  '0',    {'Hero': '0.04'},    {'Hero': '8d Kc'}, '0.02'),
    (PartyPokerToFpdb.PartyPoker, PARTY_ALLIN, '21.64', '0.72', {'Hero': '20.92'},   {'Hero': '7c Ac', 'Player5': 'Ts 7s'}, '0.05'),
    (PartyPokerToFpdb.PartyPoker, PARTY_MAC,   '50.50', '1.50', {'Hero': '49'},      {'Hero': 'Ks 9s', 'Player4': 'Tc Td'}, '0.25'),
    (PartyPokerToFpdb.PartyPoker, PARTY_NO_USD, '0.04', '0',    {'Player1': '0.04'}, {'Hero': 'Ah 9c'}, '0.02'),
    # the jackpot fee counts as rake
    (WinningToFpdb.Winning,       WINNING,     '8.18',  '0.40', {'Player1': '7.78'}, {'Hero': 'Ac Ks', 'Player1': 'Qh As'}, '0.10'),
    (PokerStarsToFpdb.PokerStars, GERMAN,      '21.16', '1.06', {'Hero': '20.10'},   {'Hero': 'As Qd', 'Player2': 'Ad Jd'}, '0.50'),
    (PokerStarsToFpdb.PokerStars, HOME_GAME,   '80',    '0',    {'Hero': '80'},      {'Hero': '9s Jh'}, '20'),
    (PokerStarsToFpdb.PokerStars, ENGLISH % (' ', ' '),           '1', '0.05', {'Player1': '0.95'}, {'Hero': '9s Jh'}, '0.25'),
    # a no-break space read in the wrong encoding, or replaced
    (PokerStarsToFpdb.PokerStars, ENGLISH % ('\xc2 ', '\xc2 '),   '1', '0.05', {'Player1': '0.95'}, {'Hero': '9s Jh'}, '0.25'),
    (PokerStarsToFpdb.PokerStars, ENGLISH % ('\ufffd', '\ufffd'), '1', '0.05', {'Player1': '0.95'}, {'Hero': '9s Jh'}, '0.25'),
]


@pytest.mark.parametrize('converter, text, pot, rake, collected, cards, blind', HANDS)
def test_layout(converter, text, pot, rake, collected, cards, blind):
    config = Configuration.Config(file='HUD_config.test.xml')
    config.get_site_id = lambda name: 0
    hhc = converter(config, in_path='HH20180908 G1.txt', autostart=False)
    assert hhc.re_Identify.search(text)
    hand = hhc.processHand(text)
    assert hand.gametype['category'] == '6_holdem'
    assert Decimal(hand.gametype['bb']) == Decimal(blind)
    assert (hand.totalpot, hand.rake) == (Decimal(pot), Decimal(rake))
    assert hand.collectees == dict((name, Decimal(amount)) for (name, amount) in collected.items())
    blinds = [action[1] for action in hand.actions['BLINDSANTES'] if action[1] != 'ante']
    assert blinds == (['small blind', 'big blind'] if converter is WinningToFpdb.Winning else ['button blind'])
    shown = dict((p[1], hand.join_holecards(p[1])) for p in hand.players)
    assert dict((name, c) for (name, c) in shown.items() if '0x' not in c) == cards
