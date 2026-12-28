#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""PokerStars and GGPoker tournament hands that were copied without their summary."""

import Configuration
from Exceptions import FpdbHandPartial
from GGPokerToFpdb import GGPoker
from PokerStarsToFpdb import PokerStars

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0

STARS_START = u"PokerStars Hand #250000000001: Tournament #3500000001, $10+$1 USD Hold'em No Limit - Level V (100/200) - 2026/12/01 12:00:00 ET\n"
STARS_BOUNTY = u"PokerStars Hand #250000000001: Tournament #3500000001, $5+$5+$1 USD Hold'em No Limit - Level V (100/200) - 2026/12/01 12:00:00 ET\n"
GG_START = u"Poker Hand #TM1000000001: Tournament #35000001, Sample $11 Hold'em No Limit - Level5(100/200) - 2026/12/01 12:00:00\n"

PLAY = u"""Table '3500000001 7' 9-max Seat #1 is the button
Seat 1: Player1 (5000 in chips)
Seat 2: Hero (3000 in chips)
Seat 3: Player3 (2000 in chips)
Hero: posts small blind 100
Player3: posts big blind 200
*** HOLE CARDS ***
Dealt to Hero [Ac Ad]
Player1: folds
Hero: raises 2800 to 3000 and is all-in
Player3: calls 1800 and is all-in
Uncalled bet (1000) returned to Hero
*** FLOP *** [6c Kd 4c]
*** TURN *** [6c Kd 4c] [7d]
*** RIVER *** [6c Kd 4c 7d] [7c]
*** SHOW DOWN ***
Hero: shows [Ac Ad] (two pair, Aces and Sevens)
Player3: shows [Ks Qs] (two pair, Kings and Sevens)
Hero collected 4000 from pot
"""
SUMMARY = u"""*** SUMMARY ***
Total pot 4000 | Rake 0
Board [6c Kd 4c 7d 7c]
Seat 1: Player1 (button) folded before Flop (didn't bet)
Seat 2: Hero (small blind) showed [Ac Ad] and won (4000) with two pair, Aces and Sevens
Seat 3: Player3 (big blind) showed [Ks Qs] and lost with two pair, Kings and Sevens
"""
FOLDED = PLAY[:PLAY.index('Player3: calls')] + u"Player3: folds\nUncalled bet (2800) returned to Hero\nHero collected 400 from pot\n"
CASH = (u"PokerStars Hand #250000000002:  Hold'em No Limit ($1/$2 USD) - 2026/12/01 12:00:00 ET\n"
        + PLAY.replace('3500000001 7', 'Sample'))

SITES = ((PokerStars, 'PokerStars', STARS_START), (GGPoker, 'GGPoker', GG_START))


def told(site, text):
    hhc = site[0](config, in_path='x.txt', autostart=False, sitename=site[1])
    hhc.setFileType('', 'utf8')
    hand = hhc.processHand(text)
    return ([p[:3] for p in hand.players], hand.actions, hand.collectees, hand.totalpot, hand.rake,
            hand.board, hand.holecards, hand.shown, hand.showdownStrings)


def refused(site, text):
    try:
        told(site, text)
    except FpdbHandPartial:
        return True
    return False


def test_reads_as_with_the_summary():
    for site in SITES:
        hand = told(site, site[2] + PLAY)
        assert hand == told(site, site[2] + PLAY + SUMMARY)
        assert hand[3] == 4000 and hand[4] == 0 and hand[8]['Player3'] == 'two pair, Kings and Sevens'


def test_everybody_folded():
    for site in SITES:
        hand = told(site, site[2] + FOLDED)
        assert hand[3] == 400 and hand[2].keys() == ['Hero']


def test_refused_when_it_does_not_add_up():
    for site in SITES:
        assert refused(site, site[2] + PLAY.replace('collected 4000', 'collected 3000'))


def test_refused_when_more_is_cut_off():
    lines = PLAY.split('\n')
    for site in SITES:
        assert not [n for n in range(6, len(lines) - 1) if not refused(site, site[2] + '\n'.join(lines[:n]))]


def test_hand_strength_only_after_the_last_card():
    # All in: the cards can be shown before the flop, with what they were worth then
    early = PLAY.replace("*** FLOP ***", "Player3: shows [Ks Qs] (high card King)\n*** FLOP ***", 1)
    early = early.replace("Player3: shows [Ks Qs] (two pair, Kings and Sevens)\n", "")
    for site in SITES:
        hand = told(site, site[2] + early)
        assert 'Player3' not in hand[8] and hand[6]['PREFLOP']['Player3'] == [[], ['Ks', 'Qs']]


def test_bounty_has_to_be_there():
    assert refused(SITES[0], STARS_BOUNTY + PLAY)
    told(SITES[0], STARS_BOUNTY + PLAY + "Hero wins the $5 bounty for eliminating Player3\n")


def test_cash_needs_the_rake_from_the_summary():
    assert refused(SITES[0], CASH)
