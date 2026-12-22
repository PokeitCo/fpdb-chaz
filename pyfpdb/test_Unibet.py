#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Unibet hands: which text is recognised, French and Swedish lines, and what is refused.

The full hands are in regression-test-files/{cash,tour}/Unibet/Flop.

Run with:  python -m pytest test_Unibet.py
"""

from __future__ import unicode_literals

from UnibetToFpdb import Unibet
from UnibetTranslate import UnknownPhrase, translate
from WinningToFpdb import Winning

HEADERS = (
    "Game #1463192545: Table €1 NL - 0.05/0.10 - No Limit Hold'Em Banzai - 13:22:50 2021/04/04",
    "Unibet Hand #1481402913, Tournament #79788853, €225.00 + €25.00 - 25.00/50.00 - No Limit Hold'Em - UTC 18:30:00 2026/04/09",
    "Unibet Hand #1657014640 - 2.50/5.00 - Pot Limit Omaha - UTC 08:47:10 2026/08/20",
    "Partie 1261943914 : Table €100 PL - 0.50/1.00 - Limite du pot Omaha - 23:55:47 2025/05/22",
    "Spel #2028032092: Bord €100 PL - 0.50/1.00 - Pot Limit Omaha - 19:48:01 2024/01/23",
)

FRENCH = "Partie 1 : Table €100 PL - 0.50/1.00 - Limite du pot Omaha - 23:55:47 2025/05/22\n%s"

LINES = (
    ("Siège 1: Ana B (99606)- Butin €105", "Seat 1: Ana B (99606) - €105 bounty"),
    ("Ana B relance de €3 à €3.50, et fait tapis", "Ana B raises €3 to €3.50, and is all-in"),
    ("Distribué à Ana B [RCo 10Pi 1Ca DTr]", "Dealt to Ana B [Kh Ts Ad Qc]"),
    ("*** River *** [2Pi 2Co 4Co] [9Pi] [VTr]", "*** River *** [2s 2h 4h] [9s] [Jc]"),
)


def raises(text):
    try:
        translate(text)
    except UnknownPhrase:
        return True
    return False


def test_headers():
    for header in HEADERS:
        assert Unibet.re_Identify.search(header), header
        assert not Winning.re_Identify.search(header), header
        assert Unibet.re_GameInfo.search(translate(header)), header


def test_winning_is_still_recognised():
    assert Winning.re_Identify.search("Hand #2715860854 - Holdem (No Limit) - $0.10/$0.25 - 2026/04/15 02:36:13 UTC")


def test_tournament_number():
    groups = Unibet.re_GameInfo.search(HEADERS[1]).groupdict()
    assert (groups['TOURNO'], groups['BUYIN']) == ('79788853', '€225.00 + €25.00')


def test_english_is_left_alone():
    assert translate(HEADERS[0]) is HEADERS[0]


def test_french_lines():
    for line, english in LINES:
        assert translate(FRENCH % line).split('\n')[1] == english, line


def test_unknown_lines_are_errors():
    for line in ("Ana B fait autre chose 20", "*** Autre ***", "Distribué à Ana B [XX YY]"):
        assert raises(FRENCH % line), line
    assert not raises(FRENCH % "Ana B est reconnecté")
