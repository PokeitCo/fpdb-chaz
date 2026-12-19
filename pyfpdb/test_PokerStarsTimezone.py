#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Start times of Stars-format hands are stored in UTC.

Headers that end in an ET stamp ('... CET [2008/11/12 4:00:48 ET]') are
converted from ET. Headers stamped only in UTC (PokerMaster, PokerBros,
MPLPoker, SupremaPoker and other Stars-format skins) are already UTC and must
not be shifted again.

Run with:  python -m pytest test_PokerStarsTimezone.py
"""
import datetime

import pytz

import Configuration
import IdentifySite
import PokerStarsToFpdb

config = Configuration.Config(file="HUD_config.test.xml")
# Site ids normally come from the database; the parsers' own ids match it.
# PokerStarsToFpdb also files some skins under their own site.
config.set_site_ids([(s.name, sid) for sid, s in IdentifySite.IdentifySite(config).sitelist.items()]
                    + [('PokerMaster', 25), ('Run It Once Poker', 26), ('BetOnline', 19), ('PokerBros', 29)])
STARS = "regression-test-files/cash/Stars/Flop/"


def start_time(path):
    hhc = PokerStarsToFpdb.PokerStars(config, in_path=path, autostart=True)
    hands = hhc.getProcessedHands()
    assert hands, path
    return hands[0].startTime


def utc(*args):
    return pytz.utc.localize(datetime.datetime(*args))


def test_utc_only_header_is_not_shifted():
    # header: MPLPoker Hand #...: ... - 2023/10/17 10:36:50 UTC
    assert start_time(STARS + "NLHE-6max-INR-50-100-202310.MPLPoker.txt") == utc(2023, 10, 17, 10, 36, 50)


def test_pokerbros_utc_header_is_not_shifted():
    # header: PokerBros Hand #...: ... - 2021/03/19 19:51:54 UTC
    assert start_time(STARS + "NLHE-6max-USD-0.50-1.00-202103.PokerBros.txt") == utc(2021, 3, 19, 19, 51, 54)


def test_et_header_is_converted_from_et():
    # header: PokerStars Game #...: ... - 2009/12/25 9:50:09 ET  (EST, UTC-5)
    assert start_time(STARS + "NLHE-6max-USD-0.05-0.10-200912.Allin-pre.txt") == utc(2009, 12, 25, 14, 50, 9)


def test_dual_stamp_uses_the_et_stamp():
    # header: ... - 2013/05/03 14:08:57 CET [2013/05/03 8:08:57 ET]  (EDT, UTC-4)
    assert start_time(STARS + "5-Card-PLO-6max-USD-0.50-1.00-201305.shows.one.txt") == utc(2013, 5, 3, 12, 8, 57)
