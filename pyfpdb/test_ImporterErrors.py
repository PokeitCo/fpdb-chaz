#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Values that were stored wrong, one test for each kind. Names and numbers are made up.

Run with:  python -m pytest test_ImporterErrors.py
"""

from __future__ import unicode_literals

import codecs
import datetime
import os
import re
from decimal import Decimal

import pytest
import pytz

import Configuration
import Database
import DerivedStats
import IdentifySite
import AbsoluteToFpdb
import BetOnlineToFpdb
import BovadaToFpdb
import CakeToFpdb
import EntractionToFpdb
import EverleafToFpdb
import iPokerToFpdb
import MergeSummary
import MergeToFpdb
import PacificPokerToFpdb
import PartyPokerToFpdb
import PkrToFpdb
import PokerStarsToFpdb
import FullTiltPokerSummary
import PokerStarsSummary
import PokerTrackerSummary
import WinamaxSummary
import WinningSummary

HERE = os.path.dirname(os.path.abspath(__file__))
config = Configuration.Config(file=str(os.path.join(HERE, 'HUD_config.test.xml')))
config.set_site_ids([(s.name, sid) for sid, s in IdentifySite.IdentifySite(config).sitelist.items()]
                    + [('PokerMaster', 25), ('Run It Once Poker', 26), ('BetOnline', 19), ('PokerBros', 29)])

ranked = pytest.mark.skipif(not DerivedStats.pokereval, reason='needs pokereval')


def sample(*path):
    path = os.path.join(HERE, 'regression-test-files', *path)
    for codepage in ('utf-8-sig', 'cp1252'):
        try:
            with codecs.open(path, 'r', codepage) as f:
                return f.read().replace('\r\n', '\n')
        except UnicodeDecodeError:
            pass


def parse(converter, text):
    hhc = converter(config, in_path='-', autostart=False)
    hhc.readFile = lambda: None
    hhc.obs = hhc.whole_file = text
    hhc.start()
    assert (hhc.numErrors, hhc.numPartial) == (0, 0)
    return hhc.getProcessedHands()


def stats(hand):
    hand.dbid_hands = 1
    hand.dbid_pids = dict([(p[1], i) for i, p in enumerate(hand.players)])
    hand.stats.getStats(hand)
    return hand.stats


def utc(*args):
    return pytz.utc.localize(datetime.datetime(*args))


# --- Every site

STARS = """PokerStars Hand #100000000001:  Hold'em No Limit ($1/$2 USD) - 2020/01/10 12:00:00 ET
Table 'Madeup' 6-max Seat #1 is the button
Seat 1: Anna ($100 in chips)
Seat 2: Bert ($1 in chips)
Seat 3: Cleo ($100 in chips)
Seat 4: Dirk ($0 in chips)
Bert: posts small blind $1 and is all-in
Cleo: posts big blind $2
*** HOLE CARDS ***
Anna: raises $4 to $6
Cleo: folds
Uncalled bet ($4) returned to Anna
*** FLOP *** [2c 3d 9h]
*** TURN *** [2c 3d 9h] [Ks]
*** RIVER *** [2c 3d 9h Ks] [5c]
*** SHOW DOWN ***
Bert: shows [Ah Ad] (a pair of Aces)
Anna: shows [Qh Qd] (a pair of Queens)
Anna collected $2 from side pot
Bert collected $3 from main pot
*** SUMMARY ***
Total pot $5 Main pot $3. Side pot $2. | Rake $0
Board [2c 3d 9h Ks 5c]
Seat 1: Anna (button) showed [Qh Qd] and won ($2) with a pair of Queens
Seat 2: Bert (small blind) showed [Ah Ad] and won ($3) with a pair of Aces
Seat 3: Cleo (big blind) folded before Flop
"""


def test_blind_that_is_all_in_counts_on_street_0():
    players = stats(parse(PokerStarsToFpdb.PokerStars, STARS)[0]).getHandsPlayers()
    assert players['Bert']['street0AllIn'] is True
    assert 'street-1AllIn' not in players['Bert']


def test_player_without_chips_is_not_in_the_hand():
    assert [p[1] for p in parse(PokerStarsToFpdb.PokerStars, STARS)[0].players] == ['Anna', 'Bert', 'Cleo']


TWO_RIVERS = """PokerStars Hand #100000000002:  Hold'em No Limit ($1/$2 USD) - 2020/01/10 12:00:00 ET
Table 'Madeup' 2-max Seat #1 is the button
Seat 1: Anna ($100 in chips)
Seat 2: Bert ($100 in chips)
Anna: posts small blind $1
Bert: posts big blind $2
*** HOLE CARDS ***
Anna: calls $1
Bert: checks
*** FLOP *** [2c 3d 9h]
Bert: checks
Anna: checks
*** TURN *** [2c 3d 9h] [Ks]
Bert: bets $98 and is all-in
Anna: calls $98 and is all-in
*** FIRST RIVER *** [2c 3d 9h Ks] [Qc]
*** SECOND RIVER *** [2c 3d 9h Ks] [4c]
*** FIRST SHOW DOWN ***
Bert: shows [Ah Ad] (a pair of Aces)
Anna: shows [Qh Qd] (three of a kind, Queens)
Anna collected $100 from pot
*** SECOND SHOW DOWN ***
Bert: shows [Ah Ad] (a pair of Aces)
Anna: shows [Qh Qd] (a pair of Queens)
Bert collected $100 from pot
*** SUMMARY ***
Total pot $200 | Rake $0
Hand was run twice
FIRST Board [2c 3d 9h Ks Qc]
SECOND Board [2c 3d 9h Ks 4c]
Seat 1: Anna (button) (small blind) showed [Qh Qd] and won ($100) with three of a kind, Queens, and lost with a pair of Queens
Seat 2: Bert (big blind) showed [Ah Ad] and lost with a pair of Aces, and won ($100) with a pair of Aces
"""


@ranked
def test_river_run_twice_ranks_both_boards():
    hand = parse(PokerStarsToFpdb.PokerStars, TWO_RIVERS)[0]
    rows = stats(hand).getHandsStove()
    anna = hand.dbid_pids['Anna']
    # street, board, what the hand is made of
    assert [(r[2], r[3], r[7]) for r in rows if r[1] == anna and r[2] == 3] == [(3, 1, 'QQQK9'), (3, 2, 'QQK94')]


@ranked
def test_all_in_ev_of_two_boards_is_one_pot():
    hand = parse(PokerStarsToFpdb.PokerStars, STARS)[0]
    s = stats(hand)
    ev = {}
    # Every river is known: each player is far ahead on one of the two boards
    for boards in ([['2c', '3d', '9h', 'Ks', '5c']], [['2c', '3d', '9h', 'Ks', '5c'], ['2c', '3d', '9h', 'Ks', '5c']]):
        cards = dict([(p, {'cards': [['Ah', 'Ad']] * 2, 'hole': h, 'eq': 0, 'committed': 0}) for p, h in
                      (('Anna', [str('Qh'), str('Qd')]), ('Bert', [str('Ah'), str('Ad')]))])
        streets = {'PREFLOP': 0, 'FLOP': 1, 'TURN': 2, 'RIVER': 3}
        dealt = dict([(street, {'board': boards, 'allin': street == 'RIVER'}) for street in streets])
        s.getAllInEV(hand, 'holdem', ['Anna', 'Bert'], dealt, streets, cards)
        ev[len(boards)] = [s.handsplayers[p]['allInEV'] for p in ('Anna', 'Bert')]
    assert ev[1] == ev[2]


def test_sessions_that_become_one_keep_their_tournaments():
    db = Database.Database(config)
    db.sessionTimeout = 30
    db.s = {'bk': []}
    day = datetime.datetime(2020, 1, 10, 12, 0)
    for hid, minutes, tid in ((1, 0, 11), (2, 50, 22), (3, 25, 33)):
        db.storeSessions(hid, {'Anna': 5}, day + datetime.timedelta(minutes=minutes), tid, [5], 'UTC')
    assert len(db.s['bk']) == 1
    assert db.s['bk'][0]['tourneys'] == set([11, 22, 33])


@pytest.mark.parametrize('buyin', [None, 500])
def test_tournament_type_is_found_again(buyin):
    db = Database.Database(config)
    db.recreate_tables()
    c = db.get_cursor()
    row = [None] * db.sql.query['getTourneyTypeId'].count('?')
    row[:9] = [2, 'USD', buyin, None, 'holdem', 'nl', 9, False, False]
    insert = db.sql.query['insertTourneyType'].replace('%s', db.sql.query['placeholder'])
    c.execute(insert, row)
    c.execute(db.sql.query['getTourneyTypeId'], row)
    assert len(c.fetchall()) == 1
    row[2] = 700
    c.execute(db.sql.query['getTourneyTypeId'], row)
    assert c.fetchall() == []


# --- PokerStars

@pytest.mark.parametrize('stamp,start', [
    ('2020/01/10 12:00:00 CET', utc(2020, 1, 10, 11, 0)),
    ('2020/07/10 12:00:00 CET', utc(2020, 7, 10, 10, 0)),
    ('2020/01/10 12:00:00 UTC', utc(2020, 1, 10, 12, 0)),
    ('2020/01/10 12:00:00 ET', utc(2020, 1, 10, 17, 0)),
    ('2020/01/10 12:00:00', utc(2020, 1, 10, 17, 0)),
    # The ET clock is the one that counts, whatever the first one is called
    ('2020/01/10 18:00:00 CUST [2020/01/10 12:00:00 ET]', utc(2020, 1, 10, 17, 0)),
])
def test_time_zone(stamp, start):
    text = STARS.replace('2020/01/10 12:00:00 ET', stamp)
    assert parse(PokerStarsToFpdb.PokerStars, text)[0].startTime == start


def test_flop_with_the_heros_cards():
    hand = parse(PokerStarsToFpdb.PokerStars, sample('cash', 'Stars', 'Flop', 'PLO-2max-USD-2.50-5.00-202310.bad.flop.txt'))[0]
    assert (hand.board['FLOP'], hand.board['TURN'], hand.board['RIVER']) == (['7s', '4h', 'Qc'], ['Qd'], ['8d'])
    assert [len(hand.actions[s]) for s in ('FLOP', 'TURN', 'RIVER')] == [2, 2, 2]


# --- Everleaf

@pytest.mark.parametrize('game,base,category', [
    ("PL Omaha Hi/Lo", 'hold', 'omahahilo'),
    ("PL Omaha", 'hold', 'omahahi'),
    ("7 Card Stud", 'stud', 'studhi'),
    ("7 Card Stud Hi/Lo", 'stud', 'studhilo'),
    ("Razz", 'stud', 'razz'),
])
def test_everleaf_games(game, base, category):
    info = EverleafToFpdb.Everleaf(config, autostart=False).determineGameType(
        "Everleaf Gaming Game #1\n***** Hand history for game #1 *****\nBlinds $0.50/$1 %s - 2010/03/01 - 10:00:00\nTable Madeup\n" % game)
    assert (info['base'], info['category']) == (base, category)


@pytest.mark.parametrize('name', ['7-Stud-EUR-0.05-0.10.201108-new-format.txt', '7-Stud-USD-0.05-0.10.201107.txt'])
def test_everleaf_stud_streets(name):
    hands = parse(EverleafToFpdb.Everleaf, sample('cash', 'Everleaf', 'Stud', name))
    assert any([hand.actions['SEVENTH'] for hand in hands])
    for hand in hands:
        assert 'ealing 4th' not in hand.streets['THIRD']


# --- PKR, Absolute, 888

def test_pkr_play_money():
    hand = parse(PkrToFpdb.Pkr, sample('cash', 'PKR', 'Flop', 'NLHE-10max-play-5-10-201108.txt'))[0]
    assert hand.gametype['currency'] == 'play'
    assert hand.actions['BLINDSANTES']


ABSOLUTE = """Stage #1000000001: Holdem  No Limit $2 - 2010-01-10 12:00:00 (ET)
Table: MADEUP AVE (Real Money) Seat #1 is the dealer
Seat 1 - ANNA ($100 in chips)
Seat 2 - BERT ($100 in chips)
Seat 3 - CLEO ($50 in chips)
BERT - Posts small blind $1
CLEO - Posts big blind $2
*** POCKET CARDS ***
ANNA - Raises $60 to $60
BERT - Folds
CLEO - All-In $48
*** FLOP *** [2c 3d 9h]
*** TURN *** [2c 3d 9h] [Ks]
*** RIVER *** [2c 3d 9h Ks] [5c]
*** SHOW DOWN ***
ANNA - returned ($10) : not called
CLEO - Shows [Ah Ad] (One pair, aces)
ANNA - Shows [Qh Qd] (One pair, queens)
CLEO Collects $101 from main pot
*** SUMMARY ***
Total Pot($101)
Board [2c 3d 9h Ks 5c]
Seat 1: ANNA (dealer) HI:lost with One pair, queens [Qh Qd - P:Qh,P:Qd,B:Ks,B:9h,B:5c]
Seat 2: BERT (small blind) Folded on the POCKET CARDS
Seat 3: CLEO (big blind) won Total ($101) HI:($101) with One pair, aces [Ah Ad - P:Ah,P:Ad,B:Ks,B:9h,B:5c]
"""


def test_absolute_all_in_for_less_is_a_call_and_the_clock_is_eastern():
    hand = parse(AbsoluteToFpdb.Absolute, ABSOLUTE)[0]
    assert hand.actions['PREFLOP'][-1][:2] == ('CLEO', 'calls')
    assert hand.startTime == utc(2010, 1, 10, 17, 0)


def test_888_practice_tournament():
    text = sample('tour', 'PacificPoker', 'Flop', 'NLHE-PM-MTT-10-20120221.txt')
    assert parse(PacificPokerToFpdb.PacificPoker, text)[0].buyinCurrency == 'play'


# --- Fixed limit tournaments

def blinds(converter, text):
    info = converter(config, autostart=False).determineGameType(text)
    return Decimal(info['sb']), Decimal(info['bb'])


def test_bovada_blinds_are_as_posted():
    text = sample('tour', 'Bovada', 'Flop', 'PLO8-USD-MTT - $10-$1 - 201207.allin.call.pf.txt')
    assert blinds(BovadaToFpdb.Bovada, text) == (75, 150)
    # Should the header ever give the bets, the big blind is the first of its numbers
    assert blinds(BovadaToFpdb.Bovada, text.replace('Big blind/Bring in 150', 'Big blind/Bring in 75')) == (Decimal('37.5'), 75)


CAKE = """Hand#1A00000000000001 - Madeup T1000001 -- TICKET -- $5 + $1 -- 10 Max -- Table 1 -- 0/100/200 FL Hold'em -- 2012/05/01 - 12:00:00
Anna: posts big blind %s
***SHOW DOWN***
"""

ENTRACTION = """Game # 1000000001 - Texas Hold'em Fixed Limit 100/200 - Table "Madeup 1000001 2"

Big Blind:                  Anna                        (%s.00)
"""


@pytest.mark.parametrize('converter,text', [(CakeToFpdb.Cake, CAKE), (EntractionToFpdb.Entraction, ENTRACTION)])
def test_big_blind_is_not_half_of_the_small_blind(converter, text):
    assert blinds(converter, text % 100) == (50, 100)
    assert blinds(converter, text % 200) == (100, 200)


# --- Bovada

def test_bovada_board_of_2012():
    hand = parse(BovadaToFpdb.Bovada, sample('cash', 'Bovada', 'Flop', 'PLO-USD-2.00-4.00-201205.multiway.allin.txt'))[0]
    assert [len(hand.board[s]) for s in ('FLOP', 'TURN', 'RIVER')] == [3, 1, 1]


def test_bovada_stud_all_in_deals_one_card_to_a_street():
    hands = parse(BovadaToFpdb.Bovada, sample('tour', 'Bovada', 'Stud', '7-Stud-USD-MTT - $10-$1 - 201206.txt'))
    hand = [h for h in hands if h.handid == '2633123306'][0]
    winner = [p for p in hand.players if p[0] == 3][0][1]
    assert hand.join_holecards(winner, asList=True) == ['7s', '5s', '3d', '3h', '5d', '7c', '5h']


@pytest.mark.parametrize('sb,bb', [('2', None), (None, '4')])
def test_bovada_missing_blind(sb, bb):
    hand = lambda: None
    hand.gametype, hand.handid = {'sb': sb, 'bb': bb}, '1'
    BovadaToFpdb.Bovada(config, autostart=False).fixBlinds(hand)
    assert (Decimal(hand.sb), Decimal(hand.bb)) == (2, 4)


# --- PartyPoker, BetOnline, iPoker, Merge

def test_party_converted_hands_keep_their_number():
    text = sample('cash', 'PartyPoker', 'Flop', 'NLHE-6max-USD-0.01-0.02-201812.converted.txt')
    first, second = [parse(PartyPokerToFpdb.PartyPoker, text)[0] for i in range(2)]
    assert first.handid == second.handid
    # The start time in seconds, and three digits from the text
    assert first.handid[:-3] == str(int((first.startTime - utc(1970, 1, 1)).total_seconds()))
    other = parse(PartyPokerToFpdb.PartyPoker, text.replace('Player1', 'Anna'))[0]
    assert other.handid != first.handid


@pytest.mark.parametrize('line', ['Hero shows 10h Ah', 'Hero: shows 10h Ah', 'Hero: shows [10h Ah]'])
def test_betonline_shown_cards(line):
    hhc, shown = BetOnlineToFpdb.BetOnline(config, autostart=False), []
    hand = lambda: None
    hand.handText, hand.addShownCards = line, lambda cards, player: shown.append((player, cards))
    hhc.readShowdownActions(hand)
    assert shown == [('Hero', ['Th', 'Ah'])]


@pytest.mark.parametrize('missing', [('startdate',), ('duration',), ('gamecount',), ('startdate', 'duration', 'gamecount')])
def test_ipoker_header_without_a_line(missing):
    text = '\n'.join(['<session sessioncode="1">', '<general>', '<gametype>Holdem NL $1/$2</gametype>', '<tablename>Madeup</tablename>',
                      '<tablecurrency>USD</tablecurrency>', '<smallblind>$1</smallblind>', '<bigblind>$2</bigblind>',
                      '<duration>00:01:00</duration>', '<gamecount>1</gamecount>', '<startdate>2020-01-10 12:00:00</startdate>',
                      '<currency>USD</currency>', '<nickname>Anna</nickname>', '</general>', '<game gamecode="1">', '<general>',
                      '<startdate>2020-01-10 12:00:00</startdate>'])
    header, game = text.split('</general>', 1)
    for tag in missing:
        header = re.sub('<%s>.*\n' % tag, '', header)
    info = iPokerToFpdb.iPoker(config, autostart=False).determineGameType(header + '</general>' + game)
    assert (info['category'], info['sb'], info['bb']) == ('holdem', '1', '2')


def test_merge_seats_after_stakes():
    m = MergeToFpdb.Merge.re_HandInfo.search('<game id="1-2" starttime="20200110120000" numholecards="2" gametype="1" '
                                             'stakes="$1/$2" seats="6" realmoney="true" data="1|Madeup|1">')
    assert m.group('SEATS') == '6'


# --- Summaries

class NoDatabase(object):
    def __getattr__(self, name):
        return lambda *args, **kwargs: None


def summary(cls, text, header='', path='-'):
    s = cls.__new__(cls)
    s.hhtype = getattr(cls, 'hhtype', 'summary')    # normally set as the file is read
    s.parseSummary, parse_later = lambda: None, cls.parseSummary
    s.__init__(db=NoDatabase(), config=config, siteName='PokerStars', summaryText=text, in_path=path, header=header)
    parse_later(s)
    return s


PT4 = """PokerTracker 4 Tournament Summary
Site: PokerStars
Game: Holdem
Tournament #: 1000001
Started: 2016/09/18 09:48:12
Finished: 2016/09/18 09:58:34
Buyin: %(cur)s7.50
Fee: %(cur)s0.50
Table Type: MTT (9 max)
Tourney Type: No Limit
Players: 20

Place: 1, Player: Anna, Won: %(cur)s50.00,
Place: 2, Player: Bert, Won: %(cur)s0.00,
"""


def test_pokertracker_prize_pool_in_cents():
    assert summary(PokerTrackerSummary.PokerTrackerSummary, PT4 % {'cur': '$'}).prizepool == 15000


def test_stars_prize_pool_in_cents():
    text = sample('summaries', 'Stars', 'NLHE-USD-MTT-4max-2.00-201011.Stars.local.format.txt')
    result = summary(PokerStarsSummary.PokerStarsSummary, text)
    assert (result.buyin, int(result.entries), result.prizepool) == (200, 440, 88000)


def test_merge_prize_pool_in_cents():
    path = os.path.join(HERE, 'regression-test-files', 'tour', 'Merge', 'Flop', 'NLHE-USD-STT-201202.exported.txt')
    result = summary(MergeSummary.MergeSummary, sample('tour', 'Merge', 'Flop', 'NLHE-USD-STT-201202.exported.txt'), path=path)
    assert (result.buyin, int(result.entries), result.prizepool) == (2100, 2, 4200)


@pytest.mark.parametrize('cur', ['SC', 'P'])
def test_pokertracker_points(cur):
    s = summary(PokerTrackerSummary.PokerTrackerSummary, PT4 % {'cur': cur})
    assert (s.buyin, s.buyinCurrency, s.winnings['Anna']) == (750, 'PSFP', [5000])


def test_winning_rank_is_unknown_and_the_winnings_stay():
    s = WinningSummary.WinningSummary
    text = sample('summaries', 'Winning', 'PlayerTransactionHistory.html')
    row = [t for t in s.getSplitRe(s, text).split(text) if s.re_HTMLTourneyInfo.search(t)][0]
    for name, limit in (("Hold'em", 'nl'), ('Omaha', 'pl'), ('Omaha HiLow', 'pl'), ('Seven Cards Stud', 'fl')):
        game = re.sub(r"<td>(Hold'em|Omaha HiLow|Omaha)</td>", '<td>%s</td>' % name, row)
        result = summary(s, game, header=text)
        assert result.gametype['limitType'] == limit
        assert result.ranks.values() == [[None]]
        assert result.winnings.values()[0][0] is not None


def test_winamax_speed_with_windows_line_ends():
    text = sample('summaries', 'Winamax', 'NLHE-EUR-HUSNG-4.70-201302.semiturbo.txt')
    for ends in ('\n', '\r\n'):
        assert summary(WinamaxSummary.WinamaxSummary, text.replace('\n', ends)).speed == 'Turbo'


def test_full_tilt_xls_starts_at_entry_1():
    s = FullTiltPokerSummary.FullTiltPokerSummary
    texts = s.summaries_from_excel(os.path.join(HERE, 'regression-test-files', 'summaries', 'FTP', 'HORSE-2max-SnG-USD-200604.xls'), 'tournament key')
    s.hhtype = 'xls'
    try:
        assert summary(s, texts[0], header=texts[0]).players.values() == [[1]]
    finally:
        s.hhtype = 'text'


def test_stars_archive_seat_won_in_a_satellite_is_not_a_re_entry():
    s = PokerStarsSummary.PokerStarsSummary
    text = sample('summaries', 'Stars', 'PokerStars-MTT-Archive-2012.ignore.bounties.htm')
    row = [t for t in s.getSplitRe(s, text).split(text) if '<td align="center">2012090065</td><td align="right">' in t][0]
    result = summary(s, row, header=text)
    assert result.isReEntry is False
    assert result.ranks.values() == [[1579]]
