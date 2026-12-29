#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""Bodog's hands from around 2010, with the players' names: 'Bodog History for Hand #N'."""

import codecs
from decimal import Decimal

import pytest

import Configuration
import IdentifySite
import PokerStarsToFpdb
from Exceptions import FpdbParseError

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0
FILE = "regression-test-files/cash/Bovada/Flop/NLHE-2max-USD-2.00-4.00-201005.Bodog.history.txt"
HANDS = codecs.open(FILE, 'r', 'utf-8').read().strip().split('\n\n')


def converter():
    return PokerStarsToFpdb.PokerStars(config, in_path=FILE, autostart=False, sitename='PokerStars')


def read(text):
    hhc = converter()
    hhc.setFileType('', 'utf8')
    return hhc.processHand(text)


def result(hand):
    return hand.totalpot, hand.rake, dict(hand.collectees)


def test_the_file_is_known_and_split():
    ids = IdentifySite.IdentifySite(config)
    ids.processFile(FILE)
    assert ids.get_fobj(FILE).site.filter_name == 'PokerStars'
    assert [read(text).handid for text in converter().allHandsAsList()] == ['1900000001', '1900000002', '1900000003', '1900000004']


def test_a_fold_to_the_big_blind():
    hand = read(HANDS[0])
    assert (hand.gametype['category'], hand.gametype['limitType'], hand.gametype['currency']) == ('holdem', 'nl', 'USD')
    assert (hand.gametype['sb'], hand.gametype['bb'], hand.tablename, hand.maxseats, int(hand.buttonpos)) == ('2.00', '4.00', 'TableName', 2, 1)
    assert str(hand.startTime)[:19] == '2010-05-01 22:12:38'                         # 18:12:38 ET
    assert hand.hero == 'Hero' and hand.holecards['PREFLOP']['Hero'][1] == ['7c', '4d']
    assert result(hand) == (Decimal('4'), Decimal('0'), {'Hero': Decimal('4')})


def test_raises_and_an_all_in_nobody_called():
    hand = read(HANDS[1])
    assert [(a[0], a[1]) for a in hand.actions['PREFLOP']] == [('Player1', 'raises'), ('Hero', 'raises'), ('Player1', 'calls')]
    assert hand.board['FLOP'] + hand.board['TURN'] + hand.board['RIVER'] == ['8s', '8d', '9s', '7h', '6h']
    assert result(hand) == (Decimal('534'), Decimal('1'), {'Player1': Decimal('533')})


def test_it_is_stored_under_bovada():
    hhc = converter()
    hhc.setFileType('', 'utf8')
    hhc.processHand(HANDS[0])
    assert (hhc.sitename, hhc.siteId) == ('Bovada', 21)


def test_a_missing_button():
    hand = read(HANDS[2])
    assert int(hand.buttonpos) == 2                                                  # who posted the small blind
    assert result(hand) == (Decimal('12'), Decimal('0.60'), {'Player1': Decimal('11.40')})


def test_an_all_in_that_is_called():
    hand = read(HANDS[3])
    assert [(a[0], a[1], a[2]) for a in hand.actions['RIVER'] if a[1] != 'checks'] == [('Hero', 'bets', Decimal('158')), ('Player1', 'calls', Decimal('158'))]
    assert hand.shown == set(['Hero', 'Player1'])
    assert result(hand) == (Decimal('800'), Decimal('1'), {'Hero': Decimal('799')})


NOT_UNDERSTOOD = [
    ('Player1: calls $32.00', 'Player1: calls $31.00'),
    ('Player1: calls $32.00', 'Player1: posts dead $32.00'),       # not a line we know
    ('uncalled return $127.00', 'uncalled return $27.00'),
    ('goes all in $127.00', 'goes all in $126.00'),
    ("Hold'em No Limit", 'Badugi Limit'),
    ('Player1: wins main pot($533.00)', 'Player1: wins main pot($433.00)'),          # somebody else won the rest
    ('Player1: wins main pot($533.00)', ''),
]


def test_what_is_not_understood_is_not_read():
    for (old, new) in NOT_UNDERSTOOD:
        assert old in HANDS[1]
        with pytest.raises(FpdbParseError):
            read(HANDS[1].replace(old, new))


LIMIT = u"""------------------------------
Bodog History for Hand #1900000005
Hold'em Limit ($20.00/$40.00) - 2010-01-18 12:00:00
Table 'TableName (max 6)' 6-max Seat #1 is the button
Seat 1: Player1 ($800.00)
Seat 4: Hero ($800.00)
------------------------------
NEW HAND
Player1: posts the small blind $10.00
Hero: posts the big blind $20.00
--- DEALING POCKETS
Hero is dealt [4d,Js]
Player1: raises $20.00 to $40.00
Hero: calls $20.00
--- DEALING FLOP [Ks,8d,9s]
Hero: checks
Player1: bets $20.00
Hero: folds
Player1: uncalled return $20.00
Player1: mucks
Hand 1900000005:
Player1: wins main pot($78.00)
------------------------------"""

DEAD = u"""------------------------------
Bodog History for Hand #1900000006
Omaha Pot Limit ($1.00/$2.00) - 2011-05-12 12:00:00
Table 'TableName (max 6)' 6-max Seat #1 is the button
Seat 1: Hero ($294.85)
Seat 2: Player2 ($298.80)
Seat 3: Player3 ($210.75)
Seat 4: Player4 ($162.69)
Seat 6: Player6 ($100.00)
------------------------------
NEW HAND
Player2: posts the small blind $1.00
Player3: posts the big blind $2.00
Player6: posts the big blind $3.00 + dead small blind $1.00
--- DEALING POCKETS
Hero is dealt [Th,Ah,Qc,4h]
Player4: folds
Player4: has left the table
Player5: has left the table
Player6: raises $5.00 to $7.00
Hero: calls $7.00
Player2: folds
Player3: folds
--- DEALING FLOP [Ts,Qs,4s]
Player6: checks
Hero: bets $10.00
Player6: folds
Hero: uncalled return $10.00
Hero: mucks
Hand 1900000006:
Hero: wins main pot($17.10)
------------------------------"""


def test_fixed_limit():
    hand = read(LIMIT)
    assert (hand.gametype['category'], hand.gametype['limitType'], hand.gametype['sb'], hand.gametype['bb']) == ('holdem', 'fl', '10.00', '20.00')
    assert result(hand) == (Decimal('80'), Decimal('2'), {'Player1': Decimal('78')})


def test_a_dead_small_blind_and_a_player_who_leaves():
    hand = read(DEAD)
    # blinds of 1 and 2, 1 dead and 7 from the player who posted, and Hero's 7
    assert result(hand) == (Decimal('18'), Decimal('0.90'), {'Hero': Decimal('17.10')})
    with pytest.raises(FpdbParseError):
        read(DEAD.replace('$3.00 + dead small blind $1.00', '$2.00 + dead small blind $1.00'))
