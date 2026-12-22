#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Hands written for a forum: each layout that is read, and what is refused.

All hands here are made up. Run with:  python -m pytest test_ForumText.py
"""

from __future__ import unicode_literals

import Configuration
import ForumText
import GeneratedIds
from PokerStarsToFpdb import PokerStars
from UnibetToFpdb import Unibet

DRIVEHUD = """Hand History driven straight to this forum with DriveHUD 2 Poker HUD and Database Software
NL Holdem $10+$1 (200.00BB)
CO ($5000) [VPIP: 20% | PFR: 15% | AGG: 30% | Hands: 100]
HERO ($4000) [VPIP: 25% | PFR: 20% | AGG: 28% | Hands: 900]
SB ($3000) [VPIP: 31% | PFR: 12% | AGG: 22% | Hands: 40]
BB ($6000) [VPIP: 28% | PFR: 10% | AGG: 25% | Hands: 55]

Dealt to Hero: A♠ K♦

CO Folds, HERO Raises To $425, SB Folds, BB Calls $200

Hero SPR on Flop: [3.89 effective]
Flop ($1000): 7♥ K♣ 2♠
BB Checks, HERO Bets $500 (Rem. Stack: $3075), BB Calls $500 (Rem. Stack: $5075)

Turn ($2000): 7♥ K♣ 2♠ 9♦
BB Checks, HERO Checks

River ($2000): 7♥ K♣ 2♠ 9♦ 3♣
BB Checks, HERO Bets $1000 (Rem. Stack: $2075), BB Folds

HERO wins: $2000
"""

BIG_BLINDS = """PL Omaha 1.00(BB)
BTN (100BBs) [VPIP: 20%]
HERO (50BBs)
BB (80BBs) [VPIP: 30%]
Dealt to Hero: Ah Kh Qd Js
BTN Raises To 3BBs, HERO Calls 2.5BBs, BB Folds
Flop (7BBs): 2h 7h 9c
HERO Bets 7BBs (Rem. Stack: 40BBs), BTN Raises To 28BBs (Rem. Stack: 69BBs), HERO Raises To 47BBs (allin), BTN Calls 19BBs (Rem. Stack: 50BBs)
Turn (101BBs): 2h 7h 9c 3s
River (101BBs): 2h 7h 9c 3s 4h
Players agreed to run it 2 times.
River #2(101BBs): 2h 7h 9c 3s 4d
BTN shows: 9d 9s 5c 6c
HERO wins: 50.5BBs
BTN wins: 50.5BBs
"""

NAMES = """GGPoker, [color=#1515FC][i]Hold'em No Limit[/i][/color] - $0.50/$1 - 5 players
[url=https://www.example.com/x]Replay this hand on CardsChat[/url]

Ann B (UTG): $100.00  (100 bb)
[b][color=#C4302B]Bob (CO): $50.00  (50 bb)[/color][/b]
Cat (BU): $120.00  (120 bb)
Dan (SB): $80.00  (80 bb)
[b][color=#C4302B]Eve (BB): $60.00  (60 bb)[/color][/b]

[b]Pre-Flop:[/b] ($1.50) Hero (Bob) is CO with 10:heart: J:heart:
[color=grey]1 fold[/color], Bob (CO) raises to $3, [color=grey]2 players fold[/color], Eve (BB) 3-bets to $9, Bob (CO) calls $6

[b]Flop:[/b] ($18.50) A:heart: 2:heart: 3:club: [color=grey](2 players)[/color]
Eve (BB) bets $51 [color=red](all-in)[/color], Bob (CO) calls $41 [color=red](all-in)[/color]

[b]Turn:[/b] ($100.50) 4:heart: [color=grey](2 players, 2 all-in)[/color]
[b]River:[/b] ($100.50) 5:spade: [color=grey](2 players, 2 all-in)[/color]

[b]Total pot:[/b] $100.50 (Rake: $3)
Showdown:
Eve (BB) shows A:spade: K:spade: (a pair of Aces)
[i](Equity - Pre-Flop: 60%, Flop: 50%, Turn: 0%, River: 0%)[/i]
Bob (CO) shows 10:heart: J:heart: (a flush, Ace high)
Bob (CO) wins $97.50
"""

POSITIONS = """No Limit Hold'em €0.25/€0.50
Hand converted by Live Squeezer
CO: €50 (100 bb)
BU (hero): €49.50 (99 bb)
SB: €55 (110 bb)
BB: €20 (40 bb)
Pre-Flop: (€0.75) Hero is BTN with Qs Qd
1 fold, Hero raises to €1.25, 1 fold, BB calls €0.75
Flop: (€2.75) 4c 5c 9d (2 players)
BB checks, Hero checks
Turn: (€2.75) 9s (2 players)
BB bets €2, Hero folds
"""

COPILOT = """No Limit Hold'em Tournament T100/T200
Buy-in: $2.00+$0.20
PokerStars
Stacks:
CO - CO (T5.371)
BTN - Hero (T4.000)
SB - Player9 (T1.500)
BB - BB (T9.000)
Preflop: (T300, 4 players) Hero is BTN with 8s 8c
1 fold, Hero raises to T400, Player9 raises to T1.500 (all-in), 1 fold, Hero calls T1.100
Flop: 2c 3c 4d (T3.200, 2 players, 1 all-in)
Turn: Jh (T3.200, 2 players, 1 all-in)
River: 8d (T3.200, 2 players, 1 all-in)
Total Pot: T3.200
Player9 shows Ad As (a pair of Aces)
Hero shows 8s 8c (three of a kind, Eights)
"""


def one(text):
    hands = ForumText.split(text)
    assert len(hands) == 1
    return ForumText.read(hands[0], '2026/12/22 1:00:00 UTC', GeneratedIds.number)


def refused(text):
    try:
        one(text)
    except ForumText.NotRead:
        return True
    return False


def has(text, *lines):
    for line in lines:
        assert line in text.split('\n'), '%s not in\n%s' % (line, text)


def test_drivehud_ante_and_seats():
    # The raise and the pot include an ante of 25 that the text never mentions
    hand = one(DRIVEHUD)
    assert "$10.00+$1.00 USD Hold'em No Limit - Level I (100/200)" in hand
    has(hand, 'Seat 4: Hero (4000 in chips)', 'CO: posts the ante 25', 'Hero: raises 200 to 400', 'BB: calls 200',
        '*** TURN *** [7h Kc 2s] [9d]', 'Uncalled bet (1000) returned to Hero', 'Hero collected 2000 from pot')
    assert '#4 is the button' in hand


def test_big_blinds_and_run_twice():
    hand = one(BIG_BLINDS)
    assert 'Omaha Pot Limit (50/100)' in hand
    has(hand, 'Seat 1: Hero (5000 in chips)', '*** FIRST RIVER *** [2h 7h 9c 3s] [4h]', '*** SECOND RIVER *** [2h 7h 9c 3s] [4d]',
        'Hero: raises 1900 to 4700 and is all-in', 'Hero collected 5050 from pot', 'BTN collected 5050 from pot')


def test_names_bbcode_and_site():
    hand = one(NAMES)
    assert hand.startswith('Pokeit/GGPoker Hand #8')
    has(hand, 'Seat 3: Ann B ($100.00 in chips)', 'Dealt to Bob [Th Jh]', 'Ann B: folds', 'Eve: raises $6.00 to $9.00',
        'Bob: calls $41.00 and is all-in', 'Uncalled bet ($10.00) returned to Eve', 'Bob collected $97.50 from pot',
        'Total pot $100.50 | Rake $3.00')


def test_winner_without_a_showdown():
    hand = one(POSITIONS)
    has(hand, 'Dealt to Hero [Qs Qd]', 'Uncalled bet (\u20ac2.00) returned to BB', 'BB collected \u20ac2.75 from pot')


def test_winner_from_the_cards():
    hand = one(COPILOT)
    assert hand.startswith('Pokeit/PokerStars Hand #8')
    has(hand, 'Seat 1: Player9 (1500 in chips)', 'Hero collected 3200 from pot')


def test_best_hand():
    board = ['2c', '3c', '4c', '5d', '9h']
    order = [['Kd', 'Qs'], ['9c', 'Kh'], ['9d', '9s'], ['Ah', 'Kc'], ['6s', 'Td'], ['7c', '8c'], ['Ac', '5c']]
    values = [ForumText.best(hole, board) for hole in order]
    assert values == sorted(values) and len(set(str(v) for v in values)) == len(values)
    # Omaha uses exactly two cards of the hand: no flush here, and no straight with the ace alone
    assert ForumText.best(['Ac', 'Kd', 'Qd', 'Js'], ['2c', '3c', '4c', '5c', '9h'])[0] == 0


def test_refused_when_it_does_not_add_up():
    assert refused(NAMES.replace('($18.50)', '($28.50)'))                    # a pot that is wrong
    assert refused(NAMES.replace('calls $6', 'calls $5'))                    # a call that is wrong
    assert refused(NAMES.replace('wins $97.50', 'wins $197.50'))             # more than there is to win
    assert refused(NAMES.replace('2 players fold', '1 fold'))                # someone did not act
    assert refused(NAMES.replace('A:heart: 2:heart: 3:club:', 'A 2 3'))      # cards without suits
    assert refused(NAMES.replace('5:spade:', 'K:spade:'))                    # the same card twice
    assert refused(COPILOT.replace('Player9 shows Ad As (a pair of Aces)', ''))     # no way to tell who won
    assert refused(NAMES.replace("Hold'em No Limit", "Hold'em Fixed Limit"))


def test_number():
    # The same hand gives the same number, whatever the markup and the time; another hand another one
    number = lambda text: one(text).split('#')[1].split(':')[0]
    assert number(NAMES) == number(NAMES.replace('[b]', '').replace('[/b]', '').replace(':heart:', '\u2665'))
    assert number(NAMES) != number(NAMES.replace('5:spade:', '6:spade:'))
    assert len(number(NAMES)) == 16 and int(number(NAMES)) < 2 ** 53


def test_several_hands():
    text = ForumText.toStars(GeneratedIds.FORUM + '\n' + NAMES + '\n\n:diamond: :club: :heart: :spade:\n\n\n' + POSITIONS + '\n\n' + COPILOT)
    assert text.count('*** SUMMARY ***') == 3


def converter(cls, text):
    config = Configuration.Config(file='HUD_config.test.xml')
    config.set_site_ids([(name, siteId) for (name, siteId) in ForumText.BY_NAME.values()] + [('Unibet', 30)])
    hhc = cls(config, in_path='convert.txt', autostart=False)
    hhc.setFileType('', 'utf-8')
    hhc.setObs(text)
    hhc.start()
    return hhc


def test_only_with_the_converters_line():
    assert not PokerStars.re_Identify.search(NAMES)
    assert PokerStars.re_Identify.search(GeneratedIds.FORUM + '\n' + NAMES)
    assert len(converter(PokerStars, NAMES).processedHands) == 0
    hands = converter(PokerStars, GeneratedIds.FORUM + '\n' + NAMES).processedHands
    assert [(h.sitename, h.siteId, h.tablename, h.hero) for h in hands] == [('GGPoker', 27, 'GGPoker', 'Bob')]


def test_unibet_tournament_without_a_number():
    text = open('regression-test-files/cash/Unibet/Flop/NLHE-EUR-0.05-0.10-202411.new.player.side.pots.txt').read().decode('utf8')
    text = text.lstrip('\ufeff').replace('\u20ac', '')
    assert len(converter(Unibet, text).processedHands) == 0
    hands = converter(Unibet, GeneratedIds.TOURNAMENT + '\n' + text).processedHands
    assert [h.gametype['type'] for h in hands] == ['tour']
    assert hands[0].tourNo.startswith('8') and len(hands[0].tourNo) == 16
