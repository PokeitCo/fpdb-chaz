#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""The XML files the WinningPoker client saved before mid 2019."""

import codecs
import os
import re
import tempfile
from decimal import Decimal

import pytest

import Configuration
import IdentifySite
import WinningToFpdb
from Exceptions import FpdbParseError

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0
FILE = "regression-test-files/cash/Winning/Flop/NLHE-6max-USD-0.25-0.50-201902.xml.txt"
TEXT = codecs.open(FILE, 'r', 'utf-8').read()


def converter(path=FILE, timezone="UTC"):
    hhc = WinningToFpdb.Winning(config, in_path=path, autostart=False, sitename='WinningPoker')
    hhc.import_parameters['timezone'] = timezone
    return hhc


def split(path=FILE):
    return converter(path).allHandsAsList()


def read(text, **kwargs):
    hhc = converter(**kwargs)
    hhc.setFileType('', 'utf8')
    return hhc.processHand(text)


def test_a_file_with_two_hands():
    assert [read(text).handid for text in split()] == ['1370000001', '1370000002']


def test_it_is_known_as_winningpoker_in_utf_16_too():
    path = os.path.join(tempfile.mkdtemp(), '1370000001.xml')
    codecs.open(path, 'w', 'utf-16').write(TEXT)
    ids = IdentifySite.IdentifySite(config)
    ids.processFile(path)
    assert ids.get_fobj(path).site.filter_name == 'Winning'
    assert [read(text).handid for text in split(path)] == ['1370000001', '1370000002']


def test_a_hand_to_the_showdown():
    hand = read(split()[0])
    assert hand.gametype['category'] == 'holdem' and hand.gametype['limitType'] == 'nl' and hand.gametype['currency'] == 'USD'
    assert (hand.gametype['sb'], hand.gametype['bb'], hand.tablename, hand.maxseats, int(hand.buttonpos)) == ('0.25', '0.50', '(PRR) Table A', 6, 1)
    assert [tuple(a[:3]) for a in hand.actions['BLINDSANTES']] == [('Player2', 'small blind', Decimal('0.25')), ('Player3', 'big blind', Decimal('0.50'))]
    assert [a[:2] for a in hand.actions['PREFLOP']] == [('Player4', 'folds'), ('Player5', 'raises'), ('Hero', 'folds'),
                                                       ('Player1', 'folds'), ('Player2', 'folds'), ('Player3', 'calls')]
    assert hand.board['FLOP'] + hand.board['TURN'] + hand.board['RIVER'] == ['8s', '3d', 'Kd', '5h', '7s']
    assert hand.hero == 'Hero' and hand.holecards['PREFLOP']['Hero'][1] == ['9c', 'Kh']
    assert (hand.totalpot, hand.rake, hand.collectees) == (Decimal('6.07'), Decimal('0.30'), {'Player5': Decimal('5.77')})
    assert hand.shown == set(['Player3', 'Player5'])


def test_a_raise_nobody_called():
    hand = read(split()[1])
    assert (hand.totalpot, hand.rake, hand.collectees) == (Decimal('1.25'), Decimal('0'), {'Player1': Decimal('1.25')})


def test_everybody_folds_to_the_big_blind():
    text = split()[1]
    text = text.replace('player="Player1" action="Raise" money="1.25"', 'player="Player1" action="Fold" money="0.00"')
    text = text.replace('<player_action player="Player5" action="Fold" money="0.00"/>', '')
    text = text.replace('<uncalled_bet player="Player1" money="0.75"/>', '<uncalled_bet player="Player5" money="0.25"/>')
    text = text.replace('player="Player1" bet="0.50" collect="1.25"', 'player="Player1" bet="0.00" collect="0.00"')
    text = text.replace('player="Player5" bet="0.50" collect="0.00"', 'player="Player5" bet="0.25" collect="0.50"')
    text = text.replace('<pot_summary money="1.25"', '<pot_summary money="0.50"')
    hand = read(text)
    assert (hand.totalpot, hand.rake, hand.collectees) == (Decimal('0.50'), Decimal('0'), {'Player5': Decimal('0.50')})


def test_the_time_is_the_players_own():
    assert str(read(split()[0]).startTime)[:19] == '2019-02-01 09:47:00'
    assert str(read(split()[0], timezone="US/Eastern").startTime)[:19] == '2019-02-01 14:47:00'


NOT_UNDERSTOOD = [
    ('action="Check"', 'action="Pass"'),                                      # not an action we know
    ('<game_type>Holdem<', '<game_type>Omaha<'),                              # nor a game
    ('(PRR) Table A', 'PM Table A'),                                          # play money
    ('collect="5.77"', 'collect="5.67"'),                                     # doesn't add up
    ('action="Raise" money="1.43"', 'action="Raise" money="0.43"'),           # less than the big blind
    ('player="Player3" bet="2.91"', 'player="Player3" bet="2.90"'),
    ('lobet>0.25', 'lobet>0.50'),                                             # the blinds of another limit
]


def test_what_is_not_understood_is_not_read():
    text = split()[0]
    for (old, new) in NOT_UNDERSTOOD:
        assert old in text
        with pytest.raises(FpdbParseError):
            read(text.replace(old, new))


def test_a_hand_that_is_cut_off():
    with pytest.raises(FpdbParseError):
        read(split()[0].split('<summary>')[0])


def test_a_table_without_a_jackpot():
    text = split()[1]
    assert ' bbj="0.00"' in text
    hand = read(text.replace(' bbj="0.00"', ''))
    assert (hand.totalpot, hand.rake, hand.collectees) == (Decimal('1.25'), Decimal('0'), {'Player1': Decimal('1.25')})
    with pytest.raises(FpdbParseError):          # there was one, so it doesn't add up without it
        read(split()[0].replace(' bbj="0.10"', ''))


def test_what_is_missing_does_not_stop_the_file():
    for old in (' money="0.25"', ' bet="2.91"', '<summary>', '<lobet>0.25</lobet>', ' rake="0.20" bbj'):
        text = split()[0]
        assert old in text
        new = {'<summary>': '<other>', ' rake="0.20" bbj': ' bbj'}.get(old, '')
        with pytest.raises(FpdbParseError):
            read(text.replace(old, new).replace('</summary>', '</other>' if old == '<summary>' else '</summary>'))


def test_all_in():
    text = split()[1]
    stack = re.search('<seat number="." player="Player1" money="[^"]*"', text).group()
    text = text.replace(stack, re.sub('money="[^"]*"', 'money="1.25"', stack))
    text = text.replace('player="Player1" action="Raise" money="1.25"', 'player="Player1" action="AllIn" money="1.25"')
    raises = [a for a in read(text).actions['PREFLOP'] if a[0] == 'Player1'][0]
    assert raises[1] == 'raises' and raises[3] == Decimal('1.25') and raises[-1]
    with pytest.raises(FpdbParseError):          # not all that the player has
        read(text.replace('player="Player1" money="1.25"', 'player="Player1" money="9.25"'))
