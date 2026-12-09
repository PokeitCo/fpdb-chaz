#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Stars-format hand histories written by other sites.

Sisal, Chico, Betfair, RedDragon, IgnitionCasino, SwCPoker and PokerBROS write hand
histories in PokerStars format with their own name in place of 'PokerStars'.
PokerStarsToFpdb must recognise them, read the game type, and file them under
the right site. The headers below are the first lines of the anonymised
regression files added with this change.

Run with:  python -m pytest test_PokerStarsSkins.py
"""

import Configuration
import PokerStarsToFpdb

config = Configuration.Config(file="HUD_config.test.xml")

# (header, expected game info, expected sitename, expected siteId)
# siteId 2 is PokerStars: sites with no Sites row import as PokerStars, as MPLPoker does.
# Chico is BetOnline's network, so it files under BetOnline (19) like 'BetOnline Hand #'.
CASES = (
    (u"Sisal Hand #100000000002: Hold'em No Limit (€0.25/€0.50 EUR) [ADM ID: M0000000000000PS] - 2026/10/02 15:50:42 CET [2026/10/02 9:50:42 ET]\n"
     u"Table 'Testa I' 6-max Seat #3 is the button",
     {'type': 'ring', 'base': 'hold', 'category': 'holdem', 'limitType': 'nl', 'sb': '0.25', 'bb': '0.50', 'currency': 'EUR'},
     'PokerStars', 2),
    (u"RedDragon Hand #100000003: Hold'em No Limit ($1/$2 USD) - 2025/07/02 02:42:12 UTC\n"
     u"Table 'MasaCash1000004' 9-max Seat #2 is the button",
     {'type': 'ring', 'base': 'hold', 'category': 'holdem', 'limitType': 'nl', 'sb': '1', 'bb': '2', 'currency': 'USD'},
     'PokerStars', 2),
    (u"PokerStars Hand #100000000001: Hold'em No Limit (\xa50.10/\xa50.20 RMB) - 2022/07/02 17:54:36 UTC\n"
     u"Table 'SPMA_10000_1000001' 6-max Seat #4 is the button",
     {'type': 'ring', 'base': 'hold', 'category': 'holdem', 'limitType': 'nl', 'sb': '0.10', 'bb': '0.20', 'currency': 'CNY'},
     'PokerStars', 2),
    (u"Chico Hand #1000000008: Tournament #200000009, $50+$5 USD Hold'em No Limit - Level (600000/1200000 - Ante 150000) - 2026/11/02 3:18:48 UTC\n"
     u"Table 'CHC_200000009 3' 8-max Seat #7 is the button",
     {'type': 'tour', 'base': 'hold', 'category': 'holdem', 'limitType': 'nl', 'sb': '600000', 'bb': '1200000', 'currency': 'T$'},
     'BetOnline', 19),
    (u"Betfair Hand #100000000010: Tournament #2000000011, $0.98+$0.12 USD Hold'em No Limit - Level XXVI (1800/3600) - 2026/10/02 4:55:50 WET [2026/10/01 23:55:50 ET]\n"
     u"Table '2000000011 4' 9-max Seat #6 is the button",
     {'type': 'tour', 'base': 'hold', 'category': 'holdem', 'limitType': 'nl', 'sb': '1800', 'bb': '3600', 'currency': 'T$'},
     'Betfair', 7),
    (u"IgnitionCasino Hand #1000000012: Tournament #20000000013, $27+$3 USD Hold'em No Limit Anonymous - Level (75/150) - 2025/06/02 19:46:07 UTC\n"
     u"Table 'IGN_20000000013 1' 9-max Seat #7 is the button",
     {'type': 'tour', 'base': 'hold', 'category': 'holdem', 'limitType': 'nl', 'sb': '75', 'bb': '150', 'currency': 'T$'},
     'Bovada', 21),
    (u"SwCPoker Hand #100000005: Tournament (12-Game Freeroll [10 Chips])#200000006, 0+0 Hold'em No Limit - Level VII (25/50) - 2025/07/02 16:25:44 UTC\n"
     u"Table '200000006 4'(300000007) 6-max Seat #2 is the button",
     {'type': 'tour', 'base': 'hold', 'category': 'holdem', 'limitType': 'nl', 'sb': '25', 'bb': '50', 'currency': 'T$'},
     'SealsWithClubs', 23),
)


def _check(header, expected, sitename, siteId):
    assert PokerStarsToFpdb.PokerStars.re_Identify.search(header), header
    hhc = PokerStarsToFpdb.PokerStars(config, autostart=False)
    info = hhc.determineGameType(header)
    got = dict((k, info.get(k)) for k in expected)
    assert got == expected, (header, got)
    assert (hhc.sitename, hhc.siteId) == (sitename, siteId), (header, hhc.sitename, hhc.siteId)


def test_sisal():
    _check(*CASES[0])


def test_reddragon():
    _check(*CASES[1])


def test_rmb_iso_code():
    _check(*CASES[2])


def test_chico_level_with_ante():
    _check(*CASES[3])


def test_betfair():
    _check(*CASES[4])


def test_ignition_anonymous_table():
    _check(*CASES[5])


def test_swcpoker_named_tournament():
    _check(*CASES[6])


def test_pokerbros_uppercase():
    # Newer PokerBros clients write 'PokerBROS Hand #'; same site as 'PokerBros Hand #'.
    _check(u"PokerBROS Hand #1000000000014: 5 Card Omaha Pot Limit (\xa55/\xa510 CNY) - 2023/12/02 23:14:23 UTC\n"
           u"Table 'ClubId:88888,Table:PBRS_88888_10000014' 6-max Seat #3 is the button",
           {'type': 'ring', 'base': 'hold', 'category': '5_omahahi', 'limitType': 'pl', 'sb': '5', 'bb': '10', 'currency': 'CNY'},
           'PokerBros', 29)


def test_betonline_still_betonline():
    _check(u"BetOnline Hand #1000000020: Tournament #200000021, $50+$5 USD Hold'em No Limit - Level (100/200) - 2026/11/02 3:18:48 UTC\n"
           u"Table 'BOL_200000021 3' 8-max Seat #7 is the button",
           {'type': 'tour', 'limitType': 'nl', 'sb': '100', 'bb': '200'},
           'BetOnline', 19)


def test_site_does_not_stick_to_next_hand():
    # One converter reads every hand of a file: a Betfair hand must not make the
    # PokerStars hand after it import as Betfair.
    hhc = PokerStarsToFpdb.PokerStars(config, autostart=False)
    hhc.determineGameType(CASES[4][0])
    assert (hhc.sitename, hhc.siteId) == ('Betfair', 7)
    hhc.determineGameType(u"PokerStars Hand #100000000030: Hold'em No Limit ($0.05/$0.10 USD) - 2024/01/01 12:00:00 ET\n"
                          u"Table 'Test' 6-max Seat #1 is the button")
    assert (hhc.sitename, hhc.siteId) == ('PokerStars', 2)


def test_plain_pokerstars_still_pokerstars():
    _check(u"PokerStars Hand #100000000031: Hold'em No Limit ($0.05/$0.10 USD) - 2024/01/01 12:00:00 ET\n"
           u"Table 'Test' 6-max Seat #1 is the button",
           {'type': 'ring', 'limitType': 'nl', 'sb': '0.05', 'bb': '0.10', 'currency': 'USD'},
           'PokerStars', 2)
