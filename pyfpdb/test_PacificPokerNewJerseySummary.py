#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""Tournament summaries of 888's client for New Jersey, '888Poker NJ'. The tournaments here are made up."""

import Configuration
import IdentifySite
import PacificPokerSummary

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0
NAME = '888poker NJ20150214 Sit & Go $1 4 Handed Turbo - $1 (500001) No Limit Holdem.txt - Summary.txt'
LOST = u"""***** 888Poker NJ Tournament Summary *****
Tournament ID: 500001
Buy-In: $1
Hero finished 3/4
"""
WON = LOST.replace(u'500001', u'500002').replace(u'$1', u'$0.91 + $0.09').replace(u'3/4', u'1/4 and won $3.64')


def read(text):
    return PacificPokerSummary.PacificPokerSummary(db=object(), config=config, siteName='PacificPoker',
                                                   summaryText=text, in_path=NAME)


def test_it_is_known():
    ids = IdentifySite.IdentifySite(config)
    found = ids.idSite(NAME, LOST, 'utf8')
    assert (found.site.name, found.ftype) == ('PacificPoker', 'summary')
    assert not PacificPokerSummary.PacificPokerSummary.re_Identify.search(LOST.replace(u'Poker NJ', u'Poker XX'))


def test_a_lost_tournament():
    s = read(LOST)
    assert (s.tourNo, s.buyin, s.fee, s.buyinCurrency, int(s.entries)) == ('500001', 100, 0, 'USD', 4)
    assert (s.ranks, s.winnings) == ({'Hero': [3]}, {'Hero': [0]})


def test_a_won_tournament():
    s = read(WON)
    assert (s.tourNo, s.buyin, s.fee, s.ranks, s.winnings) == ('500002', 91, 9, {'Hero': [1]}, {'Hero': [364]})


def test_two_in_one_file():
    split = PacificPokerSummary.PacificPokerSummary.getSplitRe(None, '')
    assert split.sub(u'|', LOST + WON).count(u'|') == 2
