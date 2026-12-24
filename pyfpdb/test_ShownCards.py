#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Cards in the summary's "Seat 5: name mucked [..]" lines (PokerStarsToFpdb.re_ShownCards).

FPDB ends that line with a space when it writes a hand out (Hand.py, writeHand).

Run with:  python -m pytest test_ShownCards.py
"""

import Configuration
import PokerStarsToFpdb

config = Configuration.Config(file="HUD_config.test.xml")

LINES = (
    ("Seat 5: MidMax mucked [Tc Qh Ad Ac]", "Tc Qh Ad Ac", None),
    ("Seat 5: MidMax (button) showed [Ah Ad] and won ($5) with a pair of Aces", "Ah Ad", "a pair of Aces"),
    ("Seat 5: MidMax showed [Kh Kd] and lost with a pair of Kings", "Kh Kd", "a pair of Kings"),
)


class FakeHand(object):
    players = [[5, 'MidMax', '9.00']]


def shown(line, siteId):
    hhc = PokerStarsToFpdb.PokerStars(config, autostart=False)
    hhc.siteId = siteId
    hhc.compilePlayerRegexs(FakeHand())
    m = hhc.re_ShownCards.search(line + "\nSeat 6: CutCat folded")
    return m and (m.group('CARDS'), m.group('STRING'))


def test_a_space_at_the_end_changes_nothing():
    for siteId in (2, 26):
        for (line, cards, string) in LINES:
            if siteId == 26:   # Run It Once: no brackets around amounts, and a bare 'and lost'
                line = line.replace('($5)', '$5')
                if ' lost ' in line: (line, string) = (line.split(' with ')[0], None)
            for end in ('', ' ', ' \t'):
                assert shown(line + end, siteId) == (cards, string), (siteId, line + end)
