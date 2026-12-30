#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""PKR: play money tables write a dot in front of their amounts. Made-up hands."""

import Configuration
from decimal import Decimal
from Exceptions import FpdbParseError
from PkrToFpdb import Pkr

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0

HAND = u"""Table #50000001 - Example
Starting Hand #2000000002
Start time of hand: 01 May 2014 10:00:00
Last Hand #2000000001
Game Type: HOLD'EM
Limit Type: NO LIMIT
Table Type: RING
Money Type: Play money
Blinds are now \u25cf1 / \u25cf2
Button is at seat 4
Seat 1: Player1 - \u25cf3,236
Seat 4: Player4 - \u25cf200
Seat 5: Hero - \u25cf400
Seat 6: Player6 - \u25cf404.50 (away from table)
Shuffling Deck
Moving Button to seat 5
Player6 posts small blind (\u25cf1)
Player1 posts big blind (\u25cf2)
Player4 posts \u25cf2
Player4 posts \u25cf1 dead
Dealing Cards
Dealing [7 c][A h] to Hero
Player4 checks
Hero raises to \u25cf400 (all-in)
Player6 raises to \u25cf404.50 (all-in)
Player1 folds
Player4 calls \u25cf200 (all-in)
Returning \u25cf4.50 to Player6 uncalled
Pot sizes: \u25cf602
Pot sizes: \u25cf400
Player4 shows [K s][9 h]
Hero shows [7 c][A h]
Player6 shows [T c][9 s]
Dealing Flop [6 d][2 s][8 d]
Dealing Turn [2 d]
Dealing River [Q d]
Hero wins \u25cf400 from side pot #1 with: One Pair: 2s
Hero wins \u25cf602 with: One Pair: 2s
Seat 1: Player1 - \u25cf3,234
Seat 4: Player4 - \u25cf0
Seat 5: Hero - \u25cf1,002
Seat 6: Player6 - \u25cf4.50
End of Hand #2000000002"""


def read(text):
    hhc = Pkr(config, in_path='x.txt', autostart=False, sitename='PKR')
    hhc.setFileType('', 'utf8')
    return hhc.processHand(text)


def test_play_money():
    hand = read(HAND.replace(u'Player4 posts \u25cf1 dead\n', ''))
    assert (hand.gametype['type'], hand.gametype['currency'], hand.gametype['sb'], hand.gametype['bb']) == ('ring', 'play', '1', '2')
    assert dict((p[1], Decimal(p[2])) for p in hand.players) == {'Player1': 3236, 'Player4': 200, 'Hero': 400, 'Player6': Decimal('404.50')}
    assert [(a[0], a[1], a[2]) for a in hand.actions['BLINDSANTES']] == [('Player6', 'small blind', 1), ('Player1', 'big blind', 2), ('Player4', 'big blind', 2)]
    assert (hand.totalpot, hand.rake, dict(hand.collectees)) == (1002, 0, {'Hero': 1002})
    assert hand.board['FLOP'] == ['6d', '2s', '8d']


def test_dead_blind():
    text = HAND.replace(u'\nPlayer4 calls \u25cf200 (all-in)', u'\nPlayer4 folds')
    text = text.replace(u'Hero wins \u25cf400 from side pot #1 with: One Pair: 2s\n', '').replace(u'wins \u25cf602', u'wins \u25cf805')
    hand = read(text)
    assert ('Player4', 'both', 3) in [(a[0], a[1], a[2]) for a in hand.actions['BLINDSANTES']]
    assert (hand.totalpot, hand.rake) == (805, 0)


def test_real_money_reads_as_before():
    hand = read(HAND.replace(u'Player4 posts \u25cf1 dead\n', '').replace('Play money', 'Real money').replace(u'\u25cf', '$'))
    assert (hand.gametype['currency'], hand.totalpot) == ('USD', 1002)


def test_dot_with_real_money_is_refused():
    try:
        read(HAND.replace('Play money', 'Real money'))
    except FpdbParseError:
        return
    assert False

