#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""KingsClub's Archie: five cards, three draws. The draws have no markers in the text."""

from decimal import Decimal

import Configuration
import KingsClubToFpdb

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0

HEAD = u"""#90000002: Limit Archie - 4/8
2026-01-02 12:00:00
Table 'Sample Mix' Seat 1 is the button
Seat 1: PlayerA (400)
Seat 2: Hero (100)
Seat 6: PlayerB (%s)
Hero: posts the small blind 2
PlayerB: posts the big blind 4
Dealt to PlayerA: [X X X X X]
Dealt to Hero: [9c Qd 9s 8c Qh]
Dealt to PlayerB: [X X X X X]
PlayerA folds
"""

THREE_DRAWS = HEAD % '100' + u"""Hero calls 4
PlayerB checks
Hero discards [8c] draws [6c]
PlayerB stands pat
Hero checks
PlayerB bets 4
Hero calls 4
Hero discards [6c] draws [7s]
PlayerB stands pat
Hero checks
PlayerB checks
Hero discards [7s] draws [4s]
PlayerB stands pat
Hero checks
PlayerB checks
Hero shows [9c Qd 9s 4s Qh]
PlayerB shows [5h 7c 4c 8s 2s]
*** SUMMARY * **
Seat 1: PlayerA (400)
Seat 2: Hero (99.75) -0.25
Seat 6: PlayerB (99.75) -0.25
Rake 0.50
Hero wins (7.75) from pot
PlayerB wins (7.75) from pot"""

ALL_IN = HEAD % '4' + u"""Hero calls 4
Hero discards [8c] draws [6c]
PlayerB stands pat
Hero discards [6c] draws [7s]
PlayerB stands pat
Hero stands pat
PlayerB stands pat
Hero shows [9c Qd 9s 7s Qh]
PlayerB shows [5h 7c 4c 8s 2s]
*** SUMMARY * **
Seat 1: PlayerA (400)
Seat 2: Hero (100)
Seat 6: PlayerB (4)
Hero wins (4) from pot
PlayerB wins (4) from pot"""

FOLDED = HEAD % '100' + u"""Hero folds
*** SUMMARY * **
Seat 1: PlayerA (400)
Seat 2: Hero (98) -2
Seat 6: PlayerB (102) +2
PlayerB wins pot (4)"""


def read(text):
    hhc = KingsClubToFpdb.KingsClub(config, in_path='sample.txt', autostart=False, sitename='KingsClub')
    hhc.setFileType('', 'utf8')
    return hhc.processHand(text)


def test_three_draws():
    hand = read(THREE_DRAWS)
    game = hand.gametype
    assert (game['type'], game['base'], game['category'], game['limitType']) == ('ring', 'draw', 'archie', 'fl')
    assert (game['sb'], game['bb']) == ('2.00', '4.00')
    assert hand.totalpot == Decimal('16')
    assert hand.rake == Decimal('0.50')
    assert hand.collectees == {u'Hero': Decimal('7.75'), u'PlayerB': Decimal('7.75')}
    assert [len(hand.actions[s]) for s in ('DEAL', 'DRAWONE', 'DRAWTWO', 'DRAWTHREE')] == [3, 5, 4, 4]
    assert hand.join_holecards(u'Hero', asList=True)[:5] == [u'9c', u'Qd', u'9s', u'8c', u'Qh']
    assert hand.join_holecards(u'Hero', asList=True)[15:] == [u'9c', u'Qd', u'9s', u'4s', u'Qh']
    assert hand.join_holecards(u'PlayerB', asList=True)[15:] == [u'5h', u'7c', u'4c', u'8s', u'2s']


def test_draws_with_no_betting_in_between_stay_apart():
    hand = read(ALL_IN)
    assert hand.totalpot == Decimal('8')
    assert [[a[1] for a in hand.actions[s]] for s in ('DRAWONE', 'DRAWTWO', 'DRAWTHREE')] == [
        ['discards', 'stands pat'], ['discards', 'stands pat'], ['stands pat', 'stands pat']]


def test_folded_before_the_first_draw():
    hand = read(FOLDED)
    assert hand.totalpot == Decimal('4')
    assert hand.collectees == {u'PlayerB': Decimal('4')}


def test_cards_after_standing_pat():
    text = THREE_DRAWS.replace(u"Hero discards [8c] draws [6c]", u"Hero stands pat").replace(u"Hero discards [6c] draws [7s]", u"Hero discards [8c] draws [7s]")
    text = text.replace(u"Hero shows [9c Qd 9s 4s Qh]\n", u"")
    cards = read(text).join_holecards(u'Hero', asList=True)
    assert sorted(cards[10:15]) == sorted([u'9c', u'Qd', u'9s', u'7s', u'Qh'])
    assert sorted(cards[15:]) == sorted([u'9c', u'Qd', u'9s', u'4s', u'Qh'])
    text = THREE_DRAWS.replace(u"Hero discards [6c] draws [7s]", u"Hero stands pat").replace(u"Hero discards [7s] draws [4s]", u"Hero discards [6c] draws [4s]")
    text = text.replace(u"Hero shows [9c Qd 9s 4s Qh]\n", u"")
    assert sorted(read(text).join_holecards(u'Hero', asList=True)[15:]) == sorted([u'9c', u'Qd', u'9s', u'4s', u'Qh'])
