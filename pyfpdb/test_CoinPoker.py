#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""CoinPoker hands: telling them from GGPoker's, and rewriting them to PokerStars' layout.

The full hands are in regression-test-files/{cash,tour}/CoinPoker; these tests
cover the parts with choices in them (see CoinPokerToFpdb.py).

Run with:  python -m pytest test_CoinPoker.py
"""

import Configuration
import CoinPokerToFpdb
import GGPokerToFpdb
from Exceptions import FpdbParseError

config = Configuration.Config(file="HUD_config.test.xml")
CoinPoker = CoinPokerToFpdb.CoinPoker

HEADERS = (
    # header, type, category, sb, bb, start in UTC
    (u"CoinPoker Hand #97137600141: PLO 4 (\u20ae0.25/\u20ae0.50/\u20ae0.08) 2026/07/25 18:34:38 CEST",
     'ring', 'omahahi', '0.25', '0.50', '2026/07/25 16:34:38'),
    (u"CoinPoker Hand #176112700105: NLH (\u20ae0.05/\u20ae0.10) 2026/11/12 11:42:41 +09",
     'ring', 'holdem', '0.05', '0.10', '2026/11/12 02:42:41'),
    (u"CoinPoker Hand #272250800330: NLH (250,000/500,000/75,000) 2026/11/24 20:27:07 -03",
     'ring', 'holdem', '250000', '500000', '2026/11/24 23:27:07'),
    (u"CoinPoker Hand #327623952: Hold'em No Limit (50/100 ante 16.67) - 2025/11/13 22:54:50 GMT",
     'ring', 'holdem', '50', '100', '2025/11/13 22:54:50'),
    (u"CoinPoker Hand #339312334: Hold'em No Limit (0.01/0.02 ) 2025/12/05 07:26:49 GMT",
     'ring', 'holdem', '0.01', '0.02', '2025/12/05 07:26:49'),
    (u"CoinPoker Hand #1332037981062524928: 5 Card Omaha Pot Limit (\u20ae0.20/\u20ae0.50 - Ante \u20ae0.20 CPCC) - 2026/10/19 04:51:30 +00",
     'ring', '5_omahahi', '0.20', '0.50', '2026/10/19 04:51:30'),
    (u"CoinPoker Hand #389636425: Tournament #1447462, \u20ae138+\u20ae12 CPCC Hold'em No Limit - Level (200/400 - Ante 50) - 2026/02/22 18:28:09 UTC",
     'tour', 'holdem', '200', '400', '2026/02/22 18:28:09'),
    (u"Poker Hand #336953720: Tournament #1396548, \u20ae500 Sunday Main Event HR Hold'em No Limit - Level? (600/1200) - 2025/11/30 20:30:16",
     'tour', 'holdem', '600', '1200', '2025/11/30 20:30:16'),
    (u"Poker Hand #178768717: Hold'em No Limit (50/100) 2024/12/02 23:23:40 GMT",
     'ring', 'holdem', '50', '100', '2024/12/02 23:23:40'),
    (u"Coinpoker Hand #175211500838: Hold'em No Limit ($0.01/$0.02 USD) - 2026/11/10 23:00:39 EST",
     'ring', 'holdem', '0.01', '0.02', '2026/11/11 04:00:39'),
)


def converter():
    return CoinPoker(config, autostart=False)


def test_headers():
    for (header, type, category, sb, bb, start) in HEADERS:
        assert CoinPoker.re_Identify.search(header), header
        assert not GGPokerToFpdb.GGPoker.re_Identify.search(header), header
        stars = converter().toStars(header + u"\nTable '1' 6-max Seat #1 is the button")
        info = converter().determineGameType(stars)
        got = (info['type'], info['category'], info['sb'], info['bb'])
        assert got == (type, category, sb, bb), (header, got)
        assert stars.split(u'\n')[0].endswith(u' - %s UTC' % start), stars


def test_leaves_gg_hands_alone():
    for header in (
        u"Poker Hand #RC58843003: Omaha Pot Limit ($0.01/$0.02) - 2021/04/12 07:43:21",
        u"Poker Hand #1171217378123557259: ShortDeck No Limit ($100) - 2021/04/01 11:44:46",
    ):
        assert not CoinPoker.re_Identify.search(header), header
        assert GGPokerToFpdb.GGPoker.re_Identify.search(header), header


def test_unknown_game_is_a_parse_error():
    try:
        converter().toStars(u"CoinPoker Hand #1: Badugi (\u20ae1/\u20ae2) 2026/11/12 11:42:41 GMT\nTable '1' 6-max")
    except FpdbParseError:
        return
    assert False


def test_time_zones():
    hhc = converter()
    # 'MST' in July is Arizona, which keeps standard time
    assert hhc.utcTime(u'2026/07/01 12:00:00', u'MST') == u'2026/07/01 19:00:00 UTC'
    assert hhc.utcTime(u'2026/07/01 12:00:00', u'NDT') == u'2026/07/01 14:30:00 UTC'
    assert hhc.utcTime(u'2026/07/01 02:00:00', u'+0530') == u'2026/06/30 20:30:00 UTC'
    assert hhc.utcTime(u'2026/07/01 12:00:00', None) == u'2026/07/01 12:00:00 UTC'


def test_buy_ins():
    hhc = converter()
    for (name, expected) in (
        (u'\u20ae8.80 Thursday Asia Grind', u'$8.80+$0 USD '),
        (u'BoM: \u20ae25 Cavalry Charge', u'$25+$0 USD '),
        (u'\u20ae1,000 High Roller', u'$1000+$0 USD '),
        (u'\u20ae138+\u20ae12 CPCC', u'$138+$12 USD '),
        (u'\u20ae8.88 Fortune Turbo *\u20ae88 ADDED*', u'$8.88+$0 USD '),
        (u'\u20ae4.40 Sat to \u20ae44 Main Event', u'$4.40+$0 USD '),
        # the amount is the target tournament's, or the prize pool's
        (u'20 Seats to \u20ae150 CoinMasters LATAM', u''),
        (u'\u20ae10,000 GTD Daily', u''),
        (u'Bankroll Starter Freeroll', u'Freeroll '),
    ):
        assert hhc.buyIn(name) == expected, (name, hhc.buyIn(name))


def test_all_in_is_a_bet_a_call_or_a_raise():
    lines = converter().actions([
        u"Seat 1: A (\u20ae10 in chips)", u"Seat 2: B: x (\u20ae4 in chips)", u"Seat 3: C (\u20ae20 in chips)",
        u"A: posts small blind \u20ae0.50", u"B: x: posts auto big blind \u20ae1",
        u"*** HOLE CARDS ***",
        u"C: ALLIN \u20ae3", u"A: ALLIN \u20ae9.50", u"B: x: ALLIN \u20ae3", u"A: RETURN \u20ae6",
        u"*** FLOP *** [2c 3c 4c]", u"C: ALLIN \u20ae5"], u'$')
    assert lines[3:] == [
        u"A: posts small blind 0.50", u"B: x: posts big blind 1",
        u"*** HOLE CARDS ***",
        u"C: raises 2 to 3 and is all-in", u"A: raises 7.00 to 10.00 and is all-in", u"B: x: calls 3 and is all-in",
        u"Uncalled bet ($6) returned to A",
        u"*** FLOP *** [2c 3c 4c]", u"C: bets 5 and is all-in"], lines


def test_run_it_twice_street_names():
    hhc = converter()
    # FIRST with no SECOND is a street dealt once
    assert hhc.streets([u'*** FIRST FLOP *** [a]', u'*** FIRST TURN *** [b]', u'*** SECOND TURN *** [c]', u'*** FIRST SHOWDOWN ***',
                        u'*** SECOND SHOWDOWN ***']) == [
        u'*** FLOP *** [a]', u'*** FIRST TURN *** [b]', u'*** SECOND TURN *** [c]', u'*** FIRST SHOW DOWN ***', u'*** SECOND SHOW DOWN ***']
    # the older client repeats the plain names
    assert hhc.streets([u'*** RIVER *** [a]', u'*** SHOW DOWN ***', u'*** RIVER *** [b]', u'*** SHOW DOWN ***', u'*** RNG ***', u'x']) == [
        u'*** FIRST RIVER *** [a]', u'*** FIRST SHOW DOWN ***', u'*** SECOND RIVER *** [b]', u'*** SECOND SHOW DOWN ***']
