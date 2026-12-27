#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Stars-format hand histories written by other sites.

Sisal, Snai, Chico, Betfair, RedDragon, IgnitionCasino, SwCPoker and PokerBROS write
hand histories in PokerStars format with their own name in place of 'PokerStars'.
PokerStarsToFpdb must recognise them, read the game type, and file them under
the right site. The headers below are the first lines of the anonymised
regression files added with this change.

Run with:  python -m pytest test_PokerStarsSkins.py
"""

import Configuration
import PokerStarsToFpdb

config = Configuration.Config(file="HUD_config.test.xml")

# (header, expected game info, expected sitename, expected siteId)
# siteId 2 is PokerStars: Sisal and Snai joined the PokerStars.it player pool, so they import as PokerStars.
# RedDragon is a separate room (own player pool), so it gets its own site, 32.
# Chico is BetOnline's network, so it files under BetOnline (19) like 'BetOnline Hand #'.
CASES = (
    (u"Sisal Hand #262282300593: Hold'em No Limit (\u20ac0.25/\u20ac0.50 EUR) [ADM ID: M66A43049B2C4EPS] - 2026/10/03 15:13:42 CET [2026/10/03 9:13:42 ET]\n"
     u"Table 'Lupus V' 6-max Seat #3 is the button",
     {'type': 'ring', 'base': 'hold', 'category': 'holdem', 'limitType': 'nl', 'sb': '0.25', 'bb': '0.50', 'currency': 'EUR'},
     'PokerStars', 2),
    (u"RedDragon Hand #973188867: Hold'em No Limit ($1/$2 USD) - 2025/07/05 02:05:12 UTC\n"
     u"Table 'Table 1' 9-max Seat #2 is the button",
     {'type': 'ring', 'base': 'hold', 'category': 'holdem', 'limitType': 'nl', 'sb': '1', 'bb': '2', 'currency': 'USD'},
     'RedDragon', 32),
    (u"PokerStars Hand #606006400283: Hold'em No Limit (\xa50.10/\xa50.20 RMB) - 2022/07/12 17:17:36 UTC\n"
     u"Table 'Table 1' 6-max Seat #4 is the button",
     {'type': 'ring', 'base': 'hold', 'category': 'holdem', 'limitType': 'nl', 'sb': '0.10', 'bb': '0.20', 'currency': 'CNY'},
     'PokerStars', 2),
    (u"Chico Hand #1688900985: Tournament #242256415, $50+$5 USD Hold'em No Limit - Level (600000/1200000 - Ante 150000) - 2026/11/09 2:41:48 UTC\n"
     u"Table 'CHC_242256415 3' 8-max Seat #7 is the button",
     {'type': 'tour', 'base': 'hold', 'category': 'holdem', 'limitType': 'nl', 'sb': '600000', 'bb': '1200000', 'currency': 'T$'},
     'BetOnline', 19),
    (u"Betfair Hand #262352115442: Tournament #4037821494, $0.98+$0.12 USD Hold'em No Limit - Level XXVI (1800/3600) - 2026/10/10 4:18:50 WET [2026/10/09 23:18:50 ET]\n"
     u"Table '4037821494 4' 9-max Seat #6 is the button",
     {'type': 'tour', 'base': 'hold', 'category': 'holdem', 'limitType': 'nl', 'sb': '1800', 'bb': '3600', 'currency': 'T$'},
     'Betfair', 7),
    (u"IgnitionCasino Hand #5181767512: Tournament #36421955982, $27+$3 USD Hold'em No Limit Anonymous - Level (75/150) - 2025/06/25 19:09:07 UTC\n"
     u"Table 'IGN_36421955982 1' 9-max Seat #7 is the button",
     {'type': 'tour', 'base': 'hold', 'category': 'holdem', 'limitType': 'nl', 'sb': '75', 'bb': '150', 'currency': 'T$'},
     'Bovada', 21),
    (u"SwCPoker Hand #266274898: Tournament (12-Game Freeroll [10 Chips])#266275731, 0+0 Hold'em No Limit - Level VII (25/50) - 2025/07/11 15:48:44 UTC\n"
     u"Table '266275731 4'(266274724) 6-max Seat #2 is the button",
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


def test_snai():
    _check(u"Snai Hand #263072357050: Tournament #4055716828, \u20ac18+\u20ac9+\u20ac3 EUR Hold'em No Limit - Level IX (80/160) [ADM ID: M66F31294015F0TH] - 2026/12/21 20:12:30 CET [2026/12/21 14:12:30 ET]\n"
           u"Table '4055716828 22' 8-max Seat #6 is the button",
           {'type': 'tour', 'base': 'hold', 'category': 'holdem', 'limitType': 'nl', 'sb': '80', 'bb': '160', 'currency': 'T$'},
           'PokerStars', 2)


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
    _check(u"PokerBROS Hand #2944723700173: 5 Card Omaha Pot Limit (\xa55/\xa510 CNY) - 2023/12/11 23:55:23 UTC\n"
           u"Table 'Table 1' 6-max Seat #3 is the button",
           {'type': 'ring', 'base': 'hold', 'category': '5_omahahi', 'limitType': 'pl', 'sb': '5', 'bb': '10', 'currency': 'CNY'},
           'PokerBros', 29)


def test_reddragon_site_row_exists():
    import Database
    assert (32, 'RedDragon', 'RD') in Database.Database.newSites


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


def test_tempest_and_showtime_have_their_own_buyin_type():
    # They are stored as Hold'em, so the buy-in type is what tells them apart in a report.
    table = u"\nTable 'Test' 6-max Seat #1 is the button"
    for game, kind in ((u"Tempest Hold'em No Limit ($0.10/$0.25/$0.50 - $5 Cap -  USD)", 'tempest'),
                       (u"Showtime Hold'em No Limit ($2.50/$5.00 USD)", 'showtime'),
                       (u"Hold'em No Limit ($0.25/$0.50 - $10 Cap -  USD)", 'cap'),
                       (u"Hold'em No Limit ($0.25/$0.50 USD)", 'regular')):
        _check(u"PokerStars Hand #100000000032:  %s - 2024/01/01 12:00:00 ET%s" % (game, table),
               {'type': 'ring', 'category': 'holdem', 'limitType': 'nl', 'buyinType': kind}, 'PokerStars', 2)
    _check(u"PokerStars Hand #100000000033: Tournament #100000034, $4.80+$5.00+$1.20 USD Showtime Hold'em No Limit - Level III (50/100) - 2024/01/01 12:00:00 ET%s" % table,
           {'type': 'tour', 'category': 'holdem', 'limitType': 'nl', 'buyinType': 'showtime'}, 'PokerStars', 2)


# Rooms whose hands PokerStarsSkins.toStars() rewrites first
SKINS = (
    (u"ClubGG Hand #2000000003:  Bomb Pot Hold'em No Limit (\xa52.50/\xa55 - Ante \xa525 CNY) - 2026/02/10 21:39:09 UTC",
     {'type': 'ring', 'category': 'holdem', 'limitType': 'nl', 'sb': '2.50', 'bb': '5', 'currency': 'CNY'}, 'ClubGG', 34),
    (u"PPPoker Hand #20000000000006:  Tournament #8000006, $100 USD Hold'em No Limit - Level  (400/800 - Ante 100) - 2026/04/09 20:33:32 UTC",
     {'type': 'tour', 'category': 'holdem', 'limitType': 'nl', 'sb': '400', 'bb': '800', 'currency': 'T$'}, 'PPPoker', 35),
    (u"Pokerrr2 Hand #20000000007:  Hold'em No Limit ($20/$40 USD) - 2025/06/07 17:20:28 UTC",
     {'type': 'ring', 'sb': '20', 'bb': '40', 'currency': 'USD'}, 'Pokerrr2', 36),
    (u"1WinPoker Hand #20000009:  Hold'em No Limit (0.02 $/0.04 $) - 2025/03/26 8:50:17 UTC",
     {'type': 'ring', 'sb': '0.02', 'bb': '0.04', 'currency': 'USD'}, 'EvenBet', 37),
    (u"Poker Hand #20000008:  Hold'em No Limit (0.15 $/0.30 $) - 2025/01/13 17:49:52 UTC",
     {'type': 'ring', 'sb': '0.15', 'bb': '0.30', 'currency': 'USD'}, 'EvenBet', 37),
    (u"BetPlay Hand #20000010:  Hold'em No Limit ($500/$1,000) - 2024/04/26 14:05:58 UTC",
     {'type': 'ring', 'sb': '500', 'bb': '1000', 'currency': 'COP'}, 'EvenBet', 37),
    (u"BetRivers Poker Hand #20000013: Tournament #80013, $5.00 ($4.58 + $0.42), Hold'em No Limit Level II (60/120) - 2025/08/01 18:17 EDT",
     {'type': 'tour', 'sb': '60', 'bb': '120', 'currency': 'T$'}, 'BetRivers', 38),
    (u"TigerGaming Hand #2000000015: Tournament #8000000015, $55+$5 USD Hold'em No Limit - Level VIII (700/1400) - 2024/09/26 15:13:14 ET",
     {'type': 'tour', 'sb': '700', 'bb': '1400', 'currency': 'T$'}, 'BetOnline', 19),
    (u"Winamax Hand #2000000000000000016: Omaha Pot Limit (\u20ac5/\u20ac10 EUR) - 2026/03/02 5:06:07 UTC",
     {'type': 'ring', 'category': 'omahahi', 'limitType': 'pl', 'sb': '5', 'bb': '10', 'currency': 'EUR'}, 'Winamax', 15),
)


def test_rewritten_rooms():
    import Database
    from PokerStarsSkins import toStars
    for header, expected, sitename, siteId in SKINS:
        assert PokerStarsToFpdb.PokerStars.re_Identify.search(header), header
        _check(toStars(header), expected, sitename, siteId)
        assert siteId in (15, 19) or (siteId, sitename) in [site[:2] for site in Database.Database.newSites]


def test_other_hands_are_left_alone():
    from PokerStarsSkins import toStars
    for header in [case[0] for case in CASES] + [u"Poker Hand #RC58843003: Omaha Pot Limit ($0.01/$0.02) - 2021/04/12 07:43:21"]:
        assert toStars(header) is header
    assert not PokerStarsToFpdb.PokerStars.re_Identify.search(u"Poker Hand #1171217378123557259: ShortDeck No Limit ($100) - 2021/04/01 11:44:46")


def test_winnings():
    from PokerStarsSkins import toStars
    head = u"Weplay Hand #1:  Hold'em No Limit ($0.25/$0.50) - 2025/01/21 17:56:14 UTC\n"
    # Everybody folds: the big blind collects 0.75 in the text, of which 0.25 was never called
    walk = toStars(head + u"A: posts small blind $0.25\nB: posts big blind $0.50\n*** HOLE CARDS ***\nA: folds\n"
                   u"B collected $0.75 from pot\n*** SUMMARY ***\nTotal pot $0.75 | Rake $0")
    assert u"B collected $0.50 from pot" in walk
    # Winnings before rake: the pot is the smaller number
    gross = toStars(head + u"A: bets $5\nB: calls $5\nA collected $10 from pot\n*** SUMMARY ***\n"
                    u"Total pot $9.50 | Rake $0.50\nSeat 1: A showed [As Ad] and won ($10) with a pair of Aces")
    assert u"A collected $9.50 from pot" in gross and u"won" not in gross


WINAMAX = u"""Winamax Hand #2000000000000000016: Omaha Pot Limit (\u20ac5/\u20ac10 EUR) - 2026/03/02 5:06:07 UTC
Table 'Test' 6-max Seat #3 is the button
Seat 1: ...1234... (\u20ac1000 in chips)
Seat 2: Player2 (\u20ac800 in chips)
Seat 3: Player3 (\u20ac500.50 in chips)
Player2: posts small blind \u20ac5
...1234...: posts big blind \u20ac10
*** HOLE CARDS ***
Dealt to Player3 [7s 5d 4s 3d]
Player3: raises \u20ac20 to \u20ac30
Player2: folds
...1234...: calls \u20ac20
*** FLOP *** [5c 5s 6s] {Rake: \u20ac0}
...1234...: checks
Player3: bets \u20ac40
...1234...: calls \u20ac40
*** TURN *** [5c 5s 6s] [3h] {Rake: \u20ac0}
...1234...: checks
Player3: bets \u20ac100
...1234...: calls \u20ac100
*** RIVER *** [5c 5s 6s 3h] [2s] {Rake: \u20ac0}
...1234...: checks
Player3: bets \u20ac330.50 and is all-in
...1234...: calls \u20ac330.50
*** SHOW DOWN ***
Player3: shows [7s 5d 4s 3d] (a full house, Fives full of Threes)
...1234...: shows [As Ac Qh 9s] (a flush, Ace high)
Player3 collected \u20ac1003 from pot
*** SUMMARY ***
Total pot \u20ac1006 | Rake \u20ac3
Board [5c 5s 6s 3h 2s]
Seat 1: ...1234... (big blind) showed [As Ac Qh 9s] and lost with a flush, Ace high
Seat 2: Player2 (small blind) folded before Flop
Seat 3: Player3 (button) showed [7s 5d 4s 3d] and won (\u20ac1003) with a full house, Fives full of Threes
"""


def test_winamax_in_this_layout():
    here = Configuration.Config(file="HUD_config.test.xml")
    here.get_site_id = lambda name: 15        # the test config doesn't list Winamax
    hand = PokerStarsToFpdb.PokerStars(here, autostart=False, sitename='PokerStars').processHand(WINAMAX)
    assert (str(hand.totalpot), str(hand.rake)) == ('1006.00', '3.00'), (hand.totalpot, hand.rake)
    assert dict((name, str(won)) for name, won in hand.collectees.items()) == {'Player3': '1003'}, hand.collectees
    assert [p[1] for p in hand.players] == ['...1234...', 'Player2', 'Player3']
