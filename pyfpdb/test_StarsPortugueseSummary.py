#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""Tournament summaries of PokerStars' Portuguese client."""

import codecs
import re

import pytest

import Configuration
import IdentifySite
import PokerStarsSummary
from Exceptions import FpdbParseError

config = Configuration.Config(file="HUD_config.test.xml")
FILE = "regression-test-files/summaries/Stars/Razz-MTT-USD-4.90-0.60-202607.portuguese.txt"
TEXT = codecs.open(FILE, 'r', 'utf-8').read()


class NoDatabase:
    def resetCache(self):
        pass


def read(text=TEXT):
    PokerStarsSummary.PokerStarsSummary.hhtype = 'summary'
    return PokerStarsSummary.PokerStarsSummary(db=NoDatabase(), config=config, siteName='PokerStars', summaryText=text, in_path=FILE)


def test_it_is_known_and_split():
    ids = IdentifySite.IdentifySite(config)
    ids.processFile(FILE)
    assert (ids.get_fobj(FILE).site.filter_name, ids.get_fobj(FILE).ftype) == ('PokerStars', 'summary')
    cls = PokerStarsSummary.PokerStarsSummary
    parts = cls.getSplitRe(cls, TEXT[:1000]).split(TEXT + '\n' + TEXT.replace('#4000000001', '#4000000002'))
    assert [read(part).tourNo for part in parts if part.strip()] == ['4000000001', '4000000002']


def test_a_finished_tournament():
    s = read()
    assert (s.buyin, s.fee, s.buyinCurrency, int(s.entries), s.prizepool) == (490, 60, 'USD', 6, 2940)
    assert (s.gametype['category'], s.gametype['limitType'], s.isSatellite) == ('razz', 'fl', False)
    assert str(s.startTime)[:19] == '2026-07-01 17:43:00'
    assert s.winnings == {'Player1': [1838], 'Hero': [1102, 0], 'Player3': [0], 'Player5': [0], 'Player6': [0]}
    assert s.ranks == {'Player1': [1], 'Hero': [2, 4], 'Player3': [3], 'Player5': [5], 'Player6': [6]}


def test_somebody_still_playing():
    s = read(TEXT.replace(u'(Canadá), $18,38 (62,5%)', u'(Canadá), ainda em jogo'))
    assert (s.ranks['Player1'], s.winnings['Player1']) == ([None], [None])


def test_a_prize_of_more_than_a_thousand():
    assert read(TEXT.replace('$18,38', '$1.018,38')).winnings['Player1'] == [101838]


def test_a_satellite():
    s = read(TEXT.replace('Limit Razz\n', u'Limit Razz\nSuper Satélite\n').replace(u'Torneio começou', u'Torneio Alvo #4000000009 Buy-In: $55.00 USD\nTorneio começou'))
    assert s.isSatellite and (s.buyin, s.prizepool) == (490, 2940)


def test_tickets_of_which_some_are_not_won_yet():
    text = TEXT.replace('Total: $29.40 USD', 'Total: $29.40 Power Path Step 2 Ticket').replace('$18,38 (62,5%)', '$14.70 Power Path Step 2 Ticket')
    playing = text.replace('$11,02 (37,5%)', 'ainda em jogo')
    assert read(playing).winnings['Player1'] == [1470]
    with pytest.raises(FpdbParseError):
        read(playing.replace('ainda em jogo', ''))


def test_the_ends_of_all_entries_on_one_line():
    (rank, end) = (u'Terminou em 2º lugar (eliminado na mão #250000000001).', u'Você terminou o torneio.')
    text = re.sub(u'(?m)^(Terminou em|Você terminou).*$', u'', TEXT) + u'\n' + rank + end * 3 + u'\n'
    assert u'You finished in 2th place.\n' in read(text).summaryText
    assert read(text).ranks == read().ranks
    with pytest.raises(FpdbParseError):
        read(text.replace(end * 3, end + u'Você ganhou um carro.'))


def test_a_line_that_is_not_known_is_not_guessed():
    for (old, new) in ((u'Você fez 1 re-entradas', u'Você coletou 1 recompensas'), ('$18,38 (62,5%)', '$18,3 (62,5%)'), ('$18,38 (62,5%)', u'um carro')):
        assert old in TEXT
        with pytest.raises(FpdbParseError):
            read(TEXT.replace(old, new))
