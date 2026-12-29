#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""Cake: the first hand of a tournament can have -1 for its blinds. Made-up hands."""

import Configuration
from decimal import Decimal
from Exceptions import FpdbParseError
from CakeToFpdb import Cake

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0

HAND = u"""\ufeffHand#1000F1D42A000002 - $200 GTD Freezeout T10000001 -- TICKETCASH -- $3 + $0.3 -- 9 Max -- Table 2 -- -1/-1/0 NL Hold'em -- 2014/05/01 - 16:00:04
Dealer: Seat 1
Seat 1: Player1 (2,000 in chips) 
Seat 2: Player2 (2,000 in chips) 
Seat 3: Hero (2,000 in chips) 
Player2: posts small blind -1
Hero: posts big blind 20
Dealt to Hero [5d,Js]
Player1: raises to 40
Player2: folds
Hero: calls 20
*** FLOP *** [4c,Jh,7d]
Hero: checks
Player1: bets 40
Hero: folds
Player1: returns uncalled bet 40
***SHOW DOWN***
Player1: mucks
Player1 wins 90 
"""


def read(text):
    hhc = Cake(config, in_path='x.txt', autostart=False, sitename='Cake')
    hhc.setFileType('', 'utf8')
    return hhc.processHand(text)


def refused(text):
    try:
        read(text)
    except FpdbParseError:
        return True


def test_first_hand():
    hand = read(HAND)
    assert (hand.gametype['type'], hand.gametype['sb'], hand.gametype['bb'], hand.tourNo) == ('tour', '10', '20', '10000001')
    assert [(a[0], a[1], a[2]) for a in hand.actions['BLINDSANTES']] == [('Player2', 'small blind', Decimal('10')), ('Hero', 'big blind', Decimal('20'))]
    assert (hand.totalpot, hand.rake, dict(hand.collectees)) == (Decimal('90'), Decimal('0'), {'Player1': Decimal('90')})


def test_only_the_header_has_no_blinds():
    hand = read(HAND.replace('small blind -1', 'small blind 10'))
    assert (hand.gametype['sb'], hand.gametype['bb'], hand.totalpot) == ('10', '20', Decimal('90'))
    assert refused(HAND.replace('small blind -1', 'small blind 15').replace('wins 90', 'wins 95'))


def test_the_pot_has_to_prove_it():
    assert refused(HAND.replace('wins 90', 'wins 85'))
    assert refused(HAND.replace('wins 90', 'wins 95'))


def test_the_small_blind_calls_or_raises():
    called = HAND.replace('Player2: folds', 'Player2: calls 30').replace('checks\nPlayer1: bets', 'checks\nPlayer2: folds\nPlayer1: bets').replace('wins 90', 'wins 120')
    assert read(called).totalpot == Decimal('120')
    assert refused(called.replace('calls 30', 'calls 35'))
    # what they raise to says nothing about the blind
    assert refused(HAND.replace('Player2: folds', 'Player2: raises to 80').replace('calls 20', 'folds'))


def test_what_is_not_told_is_not_guessed():
    assert refused(HAND.replace('Hero: posts big blind 20\n', ''))
    assert refused(HAND.replace('big blind 20', 'big blind -1'))
    assert refused(HAND.replace(' NL Hold', ' FL Hold'))


def test_other_hands_as_before():
    hand = read(HAND.replace('-1/-1/0', '0/15/30').replace('small blind -1', 'small blind 15').replace('big blind 20', 'big blind 30')
                .replace('wins 90', 'wins 95').replace('calls 20', 'calls 10'))
    assert (hand.gametype['sb'], hand.gametype['bb'], hand.totalpot) == ('15', '30', Decimal('95'))
