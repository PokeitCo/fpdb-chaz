#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Enet hands: the layout since 2023 ('AAMS - Session ID ...') is recognised and rewritten to the older one.

The full hands are in regression-test-files/{cash,tour}/Enet/Flop.

Run with:  python -m pytest test_Enet.py
"""

from __future__ import unicode_literals

from types import InstanceType

from EnetToFpdb import Enet

CASH = """Game #59970946: Hold'em No Limit (€5/€10) - 2026-01-01T18:13:43
AAMS - Session ID M1 : Table ID: 59482511
Table 'Litio 5max - NLH 2' 5-max Seat #1 is the button
Seat 1: Ana (€1.996,99 in chips)
*** HOLECARDS ***
Dealt to Ana [As, Ks]
Ana: raises €11,33 and is all-in
*** TURN ***
[Qh, 9c, 3s][8c]
Bob: shows [] (High Card, Ace)
*** SUMMARY ***
Seat 1 (Participation ID: N1): Ana (€22,81) (big blind) showed [As, Ks] and won (€22,81) with A Pair, Aces
"""

TOUR = """Game #42765333: Hold'em (250/500) - 2025-10-12T17:48:15
AAMS - Session ID M2N/A
Tournament ID 33880366
Table 'PICO BOLIVAR 1.000€ Grt Rby [N] 5 - No Limit' 9-max Buyin €9+€1 Seat #2 is the button
Ana: punta ante 50
Distribuite a Bob [QsKs]
*** SUMMARY ***
"""


def rewrite(text):
    return InstanceType(Enet).newToOld(text, Enet.re_NewHeader.match(text))


def test_cash():
    assert Enet.re_Identify.search(CASH)
    text = rewrite(CASH)
    assert text.startswith("Game #59970946: Hold'em (€5/€10) - 18:13:43 01.01.2026\n"
                           "Table 'Litio 5max - NLH 2 - No Limit' 5-max Seat #1 is the button\n")
    for line in ("Seat 1: Ana (€1996.99 in chips)", "Dealt to Ana [AsKs]", "Ana: goes all-in €11.33",
                 "*** TURN *** [Qh9c3s8c]", "Seat 1: Ana (big blind) showed [AsKs] and won (€22.81) with A Pair, Aces"):
        assert line in text.split("\n"), line
    assert "Bob" not in text


def test_tournament():
    text = rewrite(TOUR)
    # Italian time to UTC
    assert text.startswith("Game #42765333: Tournament #33880366, €9+€1 Hold'em (250/500) - 15:48:15 12.10.2025\n"
                           "Table 'PICO BOLIVAR 1.000€ Grt Rby [N] 5 - No Limit' 9-max Seat #2 is the button\n"), text
    assert Enet.re_Identify.search(text)
    assert "Ana: posts the ante 50\nDealt to Bob [QsKs]\n" in text
