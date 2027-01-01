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
    (u"Poker Hand #25216817: 5 Card Omaha Pot Limit (2000/4000) - 2022/02/17 16:38:49 GMT",
     'ring', '5_omahahi', '2000', '4000', '2022/02/17 16:38:49'),
    (u"Hand #242633002: Hold'em No Limit (\u20ac0.05/\u20ac0.10 ante \u20ac0.01 eur) 2025/05/20 03:59:17 GMT",
     'ring', 'holdem', '0.05', '0.10', '2025/05/20 03:59:17'),
    (u"Hand #129262913: Tournament #1070249, 5 x \u20ae5 Ticket Freeroll Hold'em No Limit (50/100 play) 2024/05/03 15:05:17 GMT",
     'tour', 'holdem', '50', '100', '2024/05/03 15:05:17'),
    (u"CoinPoker Hand #21570840: Hold'em No Limit (\u20ac2.50/\u20ac5 EUR) - 2020/05/10 07:01:41 ET",
     'ring', 'holdem', '2.50', '5', '2020/05/10 11:01:41'),
    # the symbols were saved as UTF-8 and read as Windows-1251
    (u"Hand #284743503: Hold'em No Limit (\u0432\u201a\u00ac0.01/\u0432\u201a\u00ac0.02 eur) 2025/08/20 02:29:57 GMT",
     'ring', 'holdem', '0.01', '0.02', '2025/08/20 02:29:57'),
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


def test_euros_are_a_label_on_usdt_tables():
    header = u"Hand #1: Hold'em No Limit (\u20ac0.05/\u20ac0.10 eur) 2017/09/26 04:32:05 GMT\nTable '%s' 6-max Seat #1 is the button"
    for (table, currency) in ((u'NL \u20ae10 I', 'USD'), (u'Amarillo I', 'EUR')):
        assert converter().determineGameType(converter().toStars(header % table))['currency'] == currency, table


def test_cash_tables_were_in_chp_before_usdt():
    text = u"Poker Hand #1: Hold'em No Limit (0.25/0.5) %s 00:53:15 GMT\nTable 'CoinPoker NL50 I' 6-max Seat #1 is the button"
    for (date, currency) in ((u'2018/05/23', 'CHP'), (u'2020/09/30', 'CHP'), (u'2020/10/01', 'USD')):
        assert converter().determineGameType(converter().toStars(text % date))['currency'] == currency, date


def test_blank_lines_after_a_hand_do_not_hang():
    text = u"Hand #1: Hold'em No Limit (1/2) 2025/05/20 03:59:17 GMT\nTable '1'\n"
    assert len([h for h in CoinPoker.re_SplitHands.split(text + u'\n' * 500 + u'x\n\n' + text) if h.strip()]) == 2


def test_dead_small_blind_is_not_part_of_a_call():
    lines = converter().actions([
        u"Seat 1: A (10 in chips)", u"Seat 2: B (10 in chips)",
        u"B: posts big blind 1", u"A: posts small blind (dead) 0.50", u"A: ALLIN 9.50"], u'$')
    assert lines[2:] == [u"B: posts big blind 1", u"A: posts small blind 0.50", u"A: raises 8.50 to 9.50 and is all-in"], lines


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


# A player who comes back posts both blinds, the small one dead
DEAD_SMALL_BLIND = u"""Hand #100000031: Omaha Pot Limit (1.00/2.00 ante 0.20 ) 2025/01/01 12:00:00 GMT
Table 'PLO \u20ae200 made 1' 7-max Seat #1 is the button
Seat 1: Ann (210.50 in chips)
Seat 3: Bob (120.40 in chips)
Seat 4: Cid (130.30 in chips)
Seat 5: Dee (200.00 in chips)
Seat 6: Eve (900.20 in chips)
Cid: posts the ante 0.20
Dee: posts the ante 0.20
Eve: posts the ante 0.20
Ann: posts the ante 0.20
Bob: posts the ante 0.20
Cid: posts small blind 1.00
Dee: posts big blind 2.00
Bob: posts small blind (dead) and big blind 3.00
*** HOLE CARDS ***
Eve: folds
Ann: folds
Bob: checks
Cid: folds
Dee: checks
*** FLOP *** [Ah Kh 7c]
Bob: checks
Dee: bets 4
Bob: calls 4
*** TURN *** [Ah Kh 7c] [2d]
Bob: checks
Dee: checks
*** RIVER *** [Ah Kh 7c 2d] [3s]
Bob: checks
Dee: checks
*** SHOW DOWN ***
Bob: shows [Qs Qd 9c 8c] (a pair of Queens)
Dee: shows [As Ks 9d 8d] (two pair, Aces and Kings)
Dee collected 14.40 from pot
*** SUMMARY ***
Total pot 15.00 | Rake 0.60
Board [ Ah Kh 7c 2d 3s ]
Game ended: 2025/01/01 12:01:00 GMT
Seat 1: Ann (button) folded before Flop
Seat 3: Bob showed [Qs Qd 9c 8c]
Seat 4: Cid (small blind) folded before Flop
Seat 5: Dee (big blind) showed [As Ks 9d 8d] and won (14.40) with two pair, Aces and Kings
Seat 6: Eve folded before Flop
"""


def test_dead_small_blind_and_byte_order_mark():
    for text in (DEAD_SMALL_BLIND, u'\ufeff' + DEAD_SMALL_BLIND):
        config.get_site_id = lambda name: 0
        hand = converter().processHand(text)
        assert (str(hand.totalpot), str(hand.rake)) == ('15.00', '0.60')
        assert str(hand.collectees['Dee']) == '14.40'


# The button's ante is returned, as nobody else posted one, and the raise is in the collected amount
RETURNED_ANTE = u"""Hand #70000001: 5 Card Omaha Pot Limit (5.00/10.00 ante 2.00 ) 2023/04/18 10:10:10 GMT
Table '5PLO \u20ae1,000 I' 7-max Seat #7 is the button
Seat 4: Ann (1000.00 in chips)
Seat 7: Bob (1000.00 in chips)
Bob: posts the ante 2.00
Uncalled bet (2.00) returned to Bob
Ann: posts big blind 10.00
Bob: posts small blind 5.00
*** HOLE CARDS ***
Bob: raises 20.00 to 30.00
Ann: folds
Bob collected 40.00 from pot
Bob: doesn't show hand
*** SUMMARY ***
Total pot 40.00 | Rake 0.00
Board [ ]
Game ended: 2023/04/18 10:10:20 GMT
Seat 4: Ann (big blind) folded before Flop
Seat 7: Bob (button) collected (40.00)
"""


def test_a_returned_ante_is_not_the_uncalled_bet():
    config.get_site_id = lambda name: 0
    hand = converter().processHand(RETURNED_ANTE)
    assert (str(hand.totalpot), str(hand.rake)) == ('20.00', '0.00')
    assert str(hand.collectees['Bob']) == '20.00'


# Cid is all-in with the ante. The client still gives the whole blind: chips nobody has, that aren't in the pots
ANTE_ALL_IN = u"""CoinPoker Hand #70000100001: NLH (600/1,200/180) 2026/12/02 18:26:44 MSK
Tournament '\u20ae5.50 Made Up' '100001' 7-max Seat #1 is the button
Seat 1: Ann (50,000 in chips)
Seat 2: Bob (40,000 in chips)
Seat 3: Cid (82.38 in chips)
Ann: posts ante 180
Bob: posts ante 180
Cid: posts ante 82.38 ALLIN
Bob: posts small blind 600
Cid: posts big blind 1,200
*** HOLE CARDS ***
Dealt to Ann
Dealt to Bob
Dealt to Cid [8h 2c]
Ann: raises 1,800 to 2,400
Bob: folds
Ann: RETURN 1,800
*** FLOP *** [Ts 5c Qs]
*** TURN *** [Ts 5c Qs] [2s]
*** RIVER *** [Ts 5c Qs 2s] [Js]
*** SHOWDOWN ***
Ann: shows [Tc 6c] (One Pair)
Ann collected 247.14 from pot
Ann: shows [Tc 6c] (One Pair)
Ann collected 1,395.24 from pot
Cid: shows [8h 2c] (One Pair)
*** SUMMARY ***
Total pot 1,642.38
Board [ Ts 5c Qs 2s Js ]
Game ended: 2026/12/02 18:27:35 MSK
Seat 1: Ann showed [Tc 6c] and won (1,642.38) with One Pair
Seat 2: Bob folded before Flop (didn't bet)
Seat 3: Cid showed [8h 2c] and lost with One Pair
"""


def test_no_blind_from_a_player_who_is_all_in_with_the_ante():
    config.get_site_id = lambda name: 0
    small = ANTE_ALL_IN.replace(u'Bob: posts small blind 600\nCid: posts big blind 1,200',
                                u'Cid: posts small blind 600\nBob: posts big blind 1,200') \
        .replace(u'RETURN 1,800', u'RETURN 1,200').replace(u'1,395.24', u'2,595.24').replace(u'1,642.38', u'2,842.38')
    for (text, pot, blind) in ((ANTE_ALL_IN, '1642.38', 'small blind'), (small, '2842.38', 'big blind')):
        hand = converter().processHand(text)
        assert (str(hand.totalpot), str(hand.rake), str(hand.collectees['Ann'])) == (pot, '0.00', pot)
        posts = [(act[0], act[1]) for act in hand.actions['BLINDSANTES'] if act[1] != 'ante']
        assert posts == [('Bob', blind)]
