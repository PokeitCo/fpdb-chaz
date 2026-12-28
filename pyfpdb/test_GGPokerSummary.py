#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""GGPoker's tournament summaries. The tournaments here are made up.

Run with:  python -m pytest test_GGPokerSummary.py
"""

import Configuration
import GGPokerSummary
import IdentifySite
from Exceptions import FpdbParseError

config = Configuration.Config(file="HUD_config.test.xml")
NAME = 'GG20260901 - Tournament #100000001 - Test Bounty 22.txt'
TEXT = u"""Tournament #100000001, Test Bounty $22 [Turbo], Hold'em No Limit
Buy-in: $10+$2+$10
1000 Players
Total Prize Pool: $20,000
Tournament started 2026/09/01 04:00:00 
22th : Hero, $1,234.5
You finished the tournament in 22th place.
You received a total of $1,234.5.


"""


def read(text=TEXT):
    return GGPokerSummary.GGPokerSummary(db=object(), config=config, siteName='GGPoker', summaryText=text, in_path=NAME)


def refused(text):
    try:
        read(text)
    except FpdbParseError:
        return True


def test_it_is_known():
    found = IdentifySite.IdentifySite(config).idSite(NAME, TEXT, 'utf8')
    assert (found.site.name, found.ftype, found.site.summary) == ('GGPoker', 'summary', 'GGPokerSummary')
    windows = IdentifySite.IdentifySite(config).idSite(NAME, u'\ufeff' + TEXT.replace(u'\n', u'\r\n'), 'utf8')
    assert windows.ftype == 'summary'


def test_a_config_file_from_before():
    class Node:
        def getAttribute(self, name):
            return {'site': 'GGPoker', 'converter': 'GGPokerToFpdb'}.get(name, '')
    assert Configuration.HHC(Node()).summaryImporter == 'GGPokerSummary'


def test_a_bounty_tournament():
    for text in (TEXT, u'\ufeff' + TEXT.replace(u'\n', u'\r\n')):
        s = read(text)
        assert (s.siteId, s.tourNo, s.tourneyName) == (27, '100000001', 'Test Bounty $22 [Turbo]')
        assert (s.gametype['category'], s.gametype['limitType']) == ('holdem', 'nl')
        assert (s.buyin, s.fee, s.koBounty, s.isKO, s.buyinCurrency) == (2000, 200, 1000, True, 'USD')
        assert (s.entries, s.prizepool) == (1000, 2000000)
        assert (s.ranks, s.winnings, s.winningsCurrency) == ({'Hero': [22]}, {'Hero': [123450]}, {'Hero': ['USD']})


def test_other_buy_ins():
    s = read(TEXT.replace(u'$10+$2+$10', u'\xa513.8+\xa51.2').replace(u'$', u'\xa5'))
    assert (s.buyin, s.fee, s.isKO, s.buyinCurrency, s.winningsCurrency) == (1380, 120, False, 'CNY', {'Hero': ['CNY']})
    s = read(TEXT.replace(u'$10+$2+$10', u'$0'))
    assert (s.buyin, s.fee, s.buyinCurrency, s.currency) == (0, 0, 'FREE', 'USD')


def test_two_in_one_file():
    text = TEXT + TEXT.replace(u'#100000001', u'#100000002')
    for text in (text, u'\n\n' + text.replace(u'\n', u'\r\n')):
        parts = [part for part in GGPokerSummary.GGPokerSummary.getSplitRe(None, text).split(text) if part]
        assert [read(part).tourNo for part in parts] == ['100000001', '100000002']


def test_what_has_not_been_seen_is_an_error():
    assert refused(TEXT.replace(u'You received a total of $1,234.5.', u'You received 2 tickets.'))
    assert refused(TEXT.replace(u'$1,234.5', u'5,000 chips'))
    assert refused(TEXT.replace(u"Hold'em No Limit", u'Another Game'))
    assert not refused(TEXT.replace(u'$1,234.5', u'0 chips'))


def test_somebody_who_came_in_again():
    text = TEXT.replace(u'You received', u'You made 2 re-entries and received')
    s = read(text)
    assert (s.isReEntry, s.isRebuy, s.rebuyCost, s.rebuyCounts) == (True, True, 2200, {'Hero': [2]})
    assert (s.ranks, s.winnings) == ({'Hero': [22]}, {'Hero': [123450]})
    s = read(TEXT)
    assert (s.isReEntry, s.isRebuy, s.rebuyCost, s.rebuyCounts) == (False, False, 0, {'Hero': [None]})
