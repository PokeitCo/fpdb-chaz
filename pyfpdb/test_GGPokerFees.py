#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""On a GG cash-out hand the rake is read from the summary line: every fee counts.

Run with:  python -m pytest test_GGPokerFees.py
"""

from __future__ import unicode_literals

import codecs
import re
from decimal import Decimal

import pytest

import Configuration
import GGPokerToFpdb

HAND = 'regression-test-files/cash/GGPoker/Flop/PLO5-6max-USD-2-5-202205.cashout.win.txt'


@pytest.mark.parametrize('fees, rake', [
    ('Rake $5 | Jackpot $2', '7'),
    ('Rake $5 | Jackpot $2 | Bingo $1', '8'),
    ('Rake $1,005 | Jackpot $2 | Bingo $1 | Fortune $0.5 | Tax $0.25', '1008.75'),
])
def test_cash_out_rake(fees, rake):
    with codecs.open(HAND, 'r', 'utf-8-sig') as f:
        text = f.read().replace('\r\n', '\n').strip()
    text, n = re.subn(r'(Total pot \S+) \| .*', r'\1 | ' + fees, text)
    assert n == 1
    config = Configuration.Config(file='HUD_config.test.xml')
    config.get_site_id = lambda name: 0
    hand = GGPokerToFpdb.GGPoker(config, in_path=HAND, autostart=False).processHand(text)
    assert hand.cashedOut
    assert hand.rake == Decimal(rake)
