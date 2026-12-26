#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""PokerStars summaries whose prize is a ticket with its value: 'Total Prize Pool: $11 WCOOP Ticket'."""

import codecs

import pytest

import Configuration
import PokerStarsSummary
from Exceptions import FpdbParseError

config = Configuration.Config(file="HUD_config.test.xml")


class NoDatabase:
    def resetCache(self):
        pass


def read(pool='$11 WCOOP Ticket', prize='$11 WCOOP Ticket'):
    path = "regression-test-files/summaries/Stars/NLHE-3max-STT-USD-3.68-0.32-202209.ticket.prize.txt"
    text = codecs.open(path, 'r', 'utf-8').read()
    text = text.replace('Pool: $11 WCOOP Ticket', 'Pool: ' + pool).replace('(Belgium), $11 WCOOP Ticket', '(Belgium), ' + prize)
    PokerStarsSummary.PokerStarsSummary.hhtype = 'summary'
    return PokerStarsSummary.PokerStarsSummary(db=NoDatabase(), config=config, siteName='PokerStars', summaryText=text, in_path=path)


def test_the_ticket_counts_for_its_value():
    s = read()
    assert (s.buyin, s.fee, int(s.entries), s.prizepool) == (368, 32, 3, 1100)
    assert s.winnings == {'Player1': [1100], 'Player2': [0], 'Player3': [0]}
    assert s.ranks == {'Player1': [1], 'Player2': [2], 'Player3': [3]}


GUESSES = [
    ('$100 + $11 WCOOP Ticket', '$100 + $11 WCOOP Ticket'),
    ('$100 and 1 WCOOP Ticket', '$100 and 1 WCOOP Ticket'),
    ('$100 and WCOOP Ticket', '$100 and WCOOP Ticket'),
    ('$11 x 2 WCOOP Ticket', '$11 x 2 WCOOP Ticket'),
    ('1 WCOOP Ticket', '1 WCOOP Ticket'),
    ('3 x WCOOP Ticket', '3 x WCOOP Ticket'),
    ('$111 WCOOP Ticket', '$100 + $11 WCOOP Ticket'),
    ('$22 WCOOP Ticket', '2 x $11 WCOOP Ticket'),
    ('$11 WCOOP Ticket', 'WCOOP Ticket'),
    ('$11 WCOOP Ticket', '$22 WCOOP Ticket'),
    ('$11 WCOOP Ticket', ''),
    ('$22 WCOOP Ticket', '$11 WCOOP Ticket'),
    ('$100 cash and WCOOP Ticket', '$100 cash and WCOOP Ticket'),
    ('$11 WCOOP Ticket and SCOOP Ticket', '$11 WCOOP Ticket and SCOOP Ticket'),
]


def test_no_amount_is_guessed_or_dropped():
    for pool, prize in GUESSES:
        with pytest.raises(FpdbParseError):
            read(pool, prize)
