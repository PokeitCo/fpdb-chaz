#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""Betfair is on PokerStars' platform now, and so are its tournament summaries. Made up."""

import Configuration
from PokerStarsSummary import PokerStarsSummary

config = Configuration.Config(file="HUD_config.test.xml")

TEXT = u"""Betfair Tournament #4000000001, No Limit Hold'em
Buy-In: $20.00/$2.00 USD
4 players
Total Prize Pool: $80.00 USD 
Tournament started 2026/10/19 17:02:00 WET [2026/10/19 12:02:00 ET]

  1: Player1 (Brazil), still playing
  2: Player2 (Estonia), still playing
  3: Hero [2] (Germany), 
  4: Hero (Germany), 
You finished the tournament (eliminated at hand #260000000001).

"""


class DB:
    def resetBulkCache(self, *args):
        pass


def read(text):
    parts = [part for part in PokerStarsSummary.getSplitRe(PokerStarsSummary, text[:1000]).split(text) if part]
    return [PokerStarsSummary(db=DB(), config=config, siteName='PokerStars', summaryText=part, in_path='x.txt') for part in parts if len(part) > 100]


def test_betfair():
    (s,) = read(TEXT)
    assert (s.siteName, s.siteId, s.tourNo) == ('Betfair', 7, '4000000001')
    assert (s.gametype['category'], s.gametype['limitType'], s.buyin, s.fee, s.buyinCurrency) == ('holdem', 'nl', 2000, 200, 'USD')
    assert (s.entries, s.prizepool, str(s.startTime)[:19]) == (4, 8000, '2026-10-19 16:02:00')
    assert s.ranks == {'Player1': [None], 'Player2': [None], 'Hero': [3, 4]}


def test_two_in_a_file():
    assert [(s.siteId, s.tourNo) for s in read(TEXT + TEXT.replace('#4000000001', '#4000000002'))] == [(7, '4000000001'), (7, '4000000002')]
    assert [(s.siteId, s.tourNo) for s in read(u'\ufeff' + TEXT)] == [(7, '4000000001')]


def test_pokerstars_as_before():
    (s,) = read(TEXT.replace('Betfair', 'PokerStars'))
    assert (s.siteName, s.siteId) == ('PokerStars', 2)
    (s,) = read(TEXT.replace('Betfair', 'PokerStars').replace('Player1', 'Betfair Tournament #1,'))
    assert s.siteId == 2


def test_the_file_is_known():
    assert PokerStarsSummary.re_Identify.search(TEXT)
