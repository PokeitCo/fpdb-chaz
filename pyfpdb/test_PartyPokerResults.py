#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Tournament results that partypoker writes in the hands. The bounty hand is made up.

Run with:  python -m pytest test_PartyPokerResults.py
"""

import codecs
import glob
import os
from decimal import Decimal

import Configuration
import IdentifySite
import PartyPokerToFpdb

FILES = os.path.join('regression-test-files', 'tour', 'PartyPoker', 'Flop')
BOUNTY = u"""#Game No : 24000000001 
***** Hand History for Game 24000000001 *****
NL Texas Hold'em \u20ac50 EUR Buy-in Trny:400000001 Level:22  Blinds-Antes(100/200 -20) - Friday, January 10, 01:18:30 CET 2025
Table KO Test (400000001) Table #10 (Real Money)
Seat 1 is the button
Total number of players : 2/6 
Seat 1: Hero ( 5,000 )
Seat 2: Player2 ( 1,000 )
Trny:400000001 Level:22 
Blinds-Antes(100/200 -20)
Hero posts ante [20]
Player2 posts ante [20]
Hero posts small blind [100].
Player2 posts big blind [200].
** Dealing down cards **
Dealt to Hero [  9c 9s ]
Hero raises [1,900]
Player2 is all-In  [780]
** Dealing Flop ** [ 4d, Jc, 5s ]
** Dealing Turn ** [ 5d ]
** Dealing River ** [ 2c ]
Hero shows [ 9c, 9s ]two pairs, Nines and Fives.
Player2 shows [ 2h, 8d ]two pairs, Fives and Twos.
Hero wins 1,020 chips from the side pot 1 with two pairs, Nines and Fives.
Hero wins 2,000 chips from the main pot with two pairs, Nines and Fives.
"""


def hands(text):
    config = Configuration.Config(file='HUD_config.test.xml')
    config.set_site_ids([(s.name, i) for i, s in IdentifySite.IdentifySite(config).sitelist.items()])
    parser = PartyPokerToFpdb.PartyPoker(config, in_path='-', sitename='PartyPoker', autostart=False)
    parser.setFileType('', 'utf8')
    parser.setObs(text.replace(u'\r\n', u'\n'))
    return [parser.processHand(t) for t in parser.allHandsAsList() if len(t) > 100]


def regression(name):
    with codecs.open(glob.glob(os.path.join(FILES, name))[0], 'r', 'utf8') as f:
        return f.read()


def results(text):
    found = {}
    for hand in hands(text):
        found.update(hand.tourneyResults)
    return found


def test_a_whole_sit_and_go():
    assert results(regression('*second.trny.format.txt')) == {
        'Hero': (1, 300, 'USD'), 'Player1': (2, 0, 'USD'), 'Player0': (3, 0, 'USD'), 'Player2': (4, 0, 'USD')}


def test_a_place_over_a_thousand():
    assert results(regression('LHE-Freeroll-MTT-201207.txt')) == {'Hero': (2138, 0, None)}


def test_an_older_hand_that_says_nothing_about_a_prize():
    assert results(regression('PLO-USD-STT-1.00.201008.Sample.txt')) == {'Hero': (3, None, None)}


def test_a_prize_and_a_bounty():
    hand, = hands(BOUNTY + u'Player Player2 finished in 5 place and received \u20ac1,089.63 EUR \n'
                           u'Hero has knocked out Player2 and won a \u20ac78.75 EUR bounty prize.\n')
    assert hand.tourneyResults == {'Player2': (5, 108963, 'EUR')}
    assert (hand.isKO, hand.koBounty, hand.koCounts) == (True, 2250, {'Hero': Decimal('3.5')})


def test_the_french_room():
    assert results(BOUNTY + u'Player2 finished in 2 place.\nCongratulations, Hero! You won \u20ac1.90 EUR.\n') == {
        'Hero': (1, 190, 'EUR'), 'Player2': (2, None, None)}


def test_a_prize_that_is_not_money_is_unknown():
    assert results(BOUNTY + u'Player Player2 finished in 2 place and received a ticket\n') == {'Player2': (2, None, None)}


def test_a_player_who_is_not_at_the_table():
    assert results(BOUNTY + u'Player Somebody finished in 9.\n') == {}
