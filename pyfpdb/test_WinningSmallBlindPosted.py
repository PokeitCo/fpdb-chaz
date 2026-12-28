#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""WinningPoker hands where a player who comes back posts only a small blind."""

import Configuration
from WinningToFpdb import Winning

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0

START = u"""Hand #100000007 - Omaha(Pot Limit) - $15.00/$30.00 - 2020/01/01 12:00:00 UTC
Sample 6-max Seat #2 is the button
Seat 1: Player1 ($600.00)
Seat 2: Hero ($2000.00)
Seat 3: Player3 ($4000.00)
Seat 4: Player4 ($1000.00)
Player3 posts the small blind $15.00
Player4 posts the big blind $30.00
"""

LIVE = START + u"""Player1 posts $15.00
*** HOLE CARDS ***
Dealt to Hero [9d Jh 7d 3c]
Player1 calls $15.00
Hero folds
Player3 raises $105.00 to $120.00
Player4 folds
Player1 calls $90.00
*** FLOP *** [5d 8c 6c]
Main pot $267.00 | Rake $3.00
Player3 bets $270.00
Player1 folds
Uncalled bet ($270.00) returned to Player3
Player3 does not show
*** SUMMARY ***
Total pot $267.00 | Rake $3.00
Board [5d 8c 6c]
Seat 1: Player1 folded on the Flop
Seat 2: Hero (button) folded on the Pre-Flop
Seat 3: Player3 (small blind) did not show and won $267.00
Seat 4: Player4 (big blind) folded on the Pre-Flop"""

DEAD = START + u"""Player1 posts%s $15.00
*** HOLE CARDS ***
Dealt to Hero [9d Jh 7d 3c]
Player1 calls $30.00
Hero raises $135.00 to $135.00
Player3 folds
Player4 folds
Player1 folds
Uncalled bet ($105.00) returned to Hero
Hero does not show
*** SUMMARY ***
Total pot $120.00
Seat 1: Player1 folded on the Pre-Flop
Seat 2: Hero (button) did not show and won $120.00
Seat 3: Player3 (small blind) folded on the Pre-Flop
Seat 4: Player4 (big blind) folded on the Pre-Flop"""


def read(text):
    hhc = Winning(config, in_path='HH20180101 G100000.txt', autostart=False, sitename='WinningPoker')
    hhc.setFileType('', 'utf8')
    return hhc.processHand(text)


def test_counts_towards_the_bet():
    hand = read(LIVE)
    assert str(hand.totalpot) == '270.00' and str(hand.rake) == '3.00'
    assert str(hand.pot.committed['Player1']) == '120.00' and hand.pot.common['Player1'] == 0


def test_dead_small_blind():
    for dead in ('', ' dead'):
        hand = read(DEAD % dead)
        assert str(hand.totalpot) == '120.00' and hand.rake == 0
        assert str(hand.pot.committed['Player1']) == '30.00' and str(hand.pot.common['Player1']) == '15.00'


OLD = u"""Game started at: 2018/1/1 12:00:00
Game ID: 100000008 25/50 (PRR) Sample (Omaha)
Seat 1 is the button
Seat 1: Player1 (5000).
Seat 2: Player2 (5000).
Seat 3: Player3 (5000).
Seat 4: Player4 (5000).
Player Player2 has small blind (25)
Player Player3 has big blind (50)
Player Player4 posts (25)
Player Player4 raises (150)
Player Player1 calls (%s)
Player Player2 folds
Player Player3 folds
*** FLOP ***: [3h 6s 5s]
Player Player4 bets (300)
Player Player1 folds
Uncalled bet (300) returned to Player4
Player Player4 mucks cards
------ Summary ------
Pot: %s. Rake 3
Board: [3h 6s 5s]
Player Player1 does not show cards.Bets: %s. Collects: 0. Loses: %s.
Player Player2 does not show cards.Bets: 25. Collects: 0. Loses: 25.
Player Player3 does not show cards.Bets: 50. Collects: 0. Loses: 50.
*Player Player4 mucks (does not show cards). Bets: 175. Collects: %s. Wins: %s.
Game ended at: 2018/1/1 12:01:00"""

ALL_IN = u"""Game started at: 2017/1/1 12:00:00
Game ID: 100000009 0.25/0.50 Sample (Hold'em)
Seat 1 is the button
Seat 1: Player1 (50.85).
Seat 2: Hero (78.14).
Player Player1 has small blind (0.25)
Player Hero has big blind (0.50)
Player Hero received card: [Jc]
Player Hero received card: [2h]
Player Player1 received a card.
Player Player1 received a card.
Player Player1 is disconnected and ALL IN.
Player Player1 allin
Uncalled bet (0.25) returned to Hero
*** FLOP ***: [7h 4h 10c]
*** TURN ***: [7h 4h 10c] [9s]
*** RIVER ***: [7h 4h 10c 9s] [Jd]
------ Summary ------
Pot: 0.48. Rake 0.02
Board: [7h 4h 10c 9s Jd]
Player Player1 shows: One pair of 7s [Ks 7d]. Bets: 0.25. Collects: 0. Loses: 0.25.
*Player Hero shows: One pair of Js [Jc 2h]. Bets: 0.25. Collects: 0.48. Wins: 0.23.
Game ended at: 2017/1/1 12:01:00"""


def test_old_layout_counts_towards_the_bet():
    hand = read(OLD % (175, 422, 175, 175, 422, 247))
    assert hand.totalpot == 425 and hand.rake == 3 and hand.pot.committed['Player4'] == 175


def test_old_layout_dead():
    hand = read(OLD % (150, 397, 150, 150, 397, 222))
    assert hand.totalpot == 400 and hand.rake == 3 and hand.pot.common['Player4'] == 25


def test_disconnected_with_nothing_more_in():
    hand = read(ALL_IN)
    assert str(hand.totalpot) == '0.50' and str(hand.rake) == '0.02' and str(hand.pot.committed['Player1']) == '0.25'


def test_disconnected_all_in_that_came_back():
    text = ALL_IN.replace(u'(0.25) returned to Hero', u'(50.60) returned to Player1').replace(u'Player Player1 allin', u'Player Player1 calls (0.25)\nPlayer Hero checks')
    text = text.replace(u'(0.25) returned', u'').replace(u'Uncalled bet (50.60) returned to Player1\n*** FLOP ***: [7h 4h 10c]\n',
        u'*** FLOP ***: [7h 4h 10c]\nPlayer Player1 allin\nPlayer Hero folds\nUncalled bet (50.35) returned to Player1\n')
    text = text.replace(u'Bets: 0.25', u'Bets: 0.50').replace(u'Pot: 0.48', u'Pot: 0.98').replace(u'Collects: 0.48', u'Collects: 0.98')
    hand = read(text)
    assert [a[1] for a in hand.actions['FLOP']] == ['bets', 'folds'] and str(hand.totalpot) == '1.00'


def test_old_layout_call_after_posting():
    text = (OLD % (150, 447, 150, 150, 447, 297)).replace(u'Player Player4 raises (150)', u'Player Player4 calls (25)').replace(
        u'Player Player1 calls (150)', u'Player Player1 folds').replace(u'Pot: 447', u'Pot: 122').replace(u'Bets: 175', u'Bets: 50').replace(u'Collects: 447', u'Collects: 122').replace(
        u'Player Player1 folds\nUncalled', u'Player Player3 folds\nUncalled').replace(u'Player Player3 folds\n*** FLOP', u'Player Player3 checks\n*** FLOP')
    hand = read(text)
    assert hand.totalpot == 125 and hand.pot.committed['Player4'] == 50 and hand.pot.common['Player4'] == 0


def test_dead_word_but_counts_towards_the_bet():
    hand = read(LIVE.replace(u'Player1 posts $15', u'Player1 posts dead $15'))
    assert str(hand.totalpot) == '270.00' and str(hand.rake) == '3.00' and hand.pot.common['Player1'] == 0


def test_raise_after_posting():
    text = LIVE.replace(u'Player1 calls $15.00\n', u'Player1 raises $105.00 to $120.00\n').replace(u'Player3 raises $105.00 to $120.00', u'Player3 calls $105.00').replace(u'Player1 calls $90.00\n', u'')
    hand = read(text)
    assert str(hand.totalpot) == '270.00' and str(hand.rake) == '3.00' and str(hand.pot.committed['Player1']) == '120.00'


def test_old_layout_two_posters():
    """Which of the two counts isn't clear, so both stay dead as before."""
    text = OLD % (150, 422, 150, 150, 422, 247)
    text = text.replace(u'Seat 4: Player4 (5000).', u'Seat 4: Player4 (5000).\nSeat 5: Player5 (5000).')
    text = text.replace(u'Player Player4 posts (25)', u'Player Player4 posts (25)\nPlayer Player5 posts (25)').replace(u'Player Player4 raises', u'Player Player5 folds\nPlayer Player4 raises')
    hand = read(text)
    assert hand.totalpot == 425 and hand.rake == 3 and hand.pot.common['Player4'] == 25 and hand.pot.common['Player5'] == 25


def test_small_blind_who_posts_another():
    hand = read(START + u"""Player3 posts dead $15.00
*** HOLE CARDS ***
Dealt to Hero [9d Jh 7d 3c]
Player1 folds
Hero folds
Player3 raises $105.00 to $120.00
Player4 calls $90.00
*** FLOP *** [5d 8c 6c]
Player3 bets $100.00
Player4 folds
Uncalled bet ($100.00) returned to Player3
Player3 does not show
*** SUMMARY ***
Total pot $252.00 | Rake $3.00
Board [5d 8c 6c]
Seat 1: Player1 folded on the Pre-Flop
Seat 2: Hero (button) folded on the Pre-Flop
Seat 3: Player3 (small blind) did not show and won $252.00
Seat 4: Player4 (big blind) folded on the Flop""")
    assert str(hand.totalpot) == '255.00' and str(hand.rake) == '3.00' and str(hand.pot.common['Player3']) == '15.00'
