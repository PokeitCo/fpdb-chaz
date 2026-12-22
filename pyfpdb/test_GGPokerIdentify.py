#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""GGPoker must claim its own hands and leave CoinPoker hands alone.

CoinPoker writes headers like 'CoinPoker Hand #123: ...'. GGPoker's
re_Identify used to match the 'Poker Hand #123:' part of that, so CoinPoker
hands were handed to the GGPoker parser and failed in determineGameType.

Run with:  python -m pytest test_GGPokerIdentify.py
"""

import GGPokerToFpdb

re_Identify = GGPokerToFpdb.GGPoker.re_Identify


def test_identifies_gg_cash_hands():
    for header in (
        u"Poker Hand #RC58843003: Omaha Pot Limit ($0.01/$0.02) - 2021/04/12 07:43:21",
        u"Poker Hand #OM102163: PLO-5 ($2/$5) - 2021/04/03 00:00:47",
        u"Poker Hand #1171217378123557259: ShortDeck No Limit ($100) - 2021/04/01 11:44:46",
        u"Poker Hand #ring_920724575: NLH No Limit ($1/$2) - 2025/06/06 19:31:18",
        u"Poker Hand #tour_321942168: Tournament #2270713, NLH No Limit - Level36(25,000/50,000) - 2025/08/25 03:53:21",
    ):
        assert re_Identify.search(header), header


def test_identifies_gg_hand_after_other_text():
    # A GG hand that is not the first thing in a file is still found.
    text = u"\r\n\r\nPoker Hand #HD1234567: Hold'em No Limit ($0.02/$0.05) - 2024/01/01 00:00:00"
    assert re_Identify.search(text)


def test_does_not_identify_coinpoker_hands():
    for header in (
        u"CoinPoker Hand #1234567890123456789: 5 Card Omaha Pot Limit (100/200) - 2026/11/01 12:00:00",
        u"CoinPoker Hand #123456789012: NLH (100/200,200/400) 2026/11/01 12:00:00",
    ):
        assert not re_Identify.search(header), header
