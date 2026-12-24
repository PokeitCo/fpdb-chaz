#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""A tournament summary that arrives after the player typed in the result by hand.

pokeit.co (lib/TourneyResults.php) fills typed results in and notes the columns in
TourneysPlayers.comment. The site's own values have to win.

Run with:  python -m pytest test_TypedResults.py
With Postgres, as on the servers, in an empty database whose name has "test" in it (its tables are dropped):
  TYPED_TEST_PG="host user password database" python -m pytest test_TypedResults.py
"""

import os

import pytest

import Configuration
Configuration.set_logfile("fpdb-log.txt")
import Database
import TourneySummary


class Summary(TourneySummary.TourneySummary):
    def parseSummary(self):
        pass


@pytest.fixture
def db():
    config = Configuration.Config(file='HUD_config.test.xml')
    pg = os.environ.get('TYPED_TEST_PG', '').split()
    if pg:
        assert 'test' in pg[3]
        db = Database.Database(config, autoconnect=False)
        db.db_server = 'postgresql'
        db.sql = Database.SQL.Sql(db_server='postgresql')
        db.connect(backend=db.PGSQL, host=pg[0], user=pg[1], password=pg[2], database=pg[3])
        db.callHud = db.cacheSessions = False
    else:
        params = config.get_db_parameters
        config.get_db_parameters = lambda: dict(params(), **{'db-databaseName': ':memory:'})
        db = Database.Database(config)
    db.recreate_tables()
    yield db
    db.connection.rollback()
    db.connection.close()


def summary(db, results=({},), **more):
    """What a site's summary says; each of `results` is one entry of the hero."""
    s = Summary(db, db.config, 'PokerStars', '')
    s.siteId, s.tourNo, s.hero = 2, '777', 'Hero'
    s.gametype = {'category': 'holdem', 'limitType': 'nl', 'mix': 'none'}
    s.maxseats, s.buyinCurrency = 9, 'NA'
    for name, value in more.items():
        setattr(s, name, value)
    for e in results:
        s.addPlayer(e.get('rank'), 'Hero', e.get('winnings'), e.get('currency', 'USD'), e.get('rebuys'), e.get('addons'), e.get('kos'))
    return s


def typed(db, columns, **values):
    """As pokeit.co fills it in: tp columns by name, tourneys as t_, tourneytypes as tt_."""
    c = db.get_cursor()
    for table, prefix in (('TourneyTypes', 'tt_'), ('Tourneys', 't_'), ('TourneysPlayers', '')):
        for name, value in values.items():
            table_prefix = name.split('_')[0] + '_' if '_' in name else ''
            if table_prefix == prefix:
                c.execute(('UPDATE %s SET %s=%%s' % (table, name[len(prefix):])).replace('%s', db.sql.query['placeholder']), (value,))
    c.execute('UPDATE TourneysPlayers SET comment=%s'.replace('%s', db.sql.query['placeholder']), ('typed:0123456789ab ' + columns,))
    db.commit()


def stored(db):
    c = db.get_cursor()
    c.execute('SELECT tp.entryId, tp.rank, tp.winnings, tp.rebuyCount, tp.koCount, tp.comment, t.entries, t.prizepool, tt.currency, tt.buyin, tt.fee, tt.koBounty '
              'FROM TourneysPlayers tp INNER JOIN Tourneys t ON t.id=tp.tourneyId INNER JOIN TourneyTypes tt ON tt.id=t.tourneyTypeId ORDER BY tp.entryId')
    names = ('entry', 'rank', 'winnings', 'rebuys', 'kos', 'comment', 'entries', 'prizepool', 'currency', 'buyin', 'fee', 'bounty')
    return [dict(zip(names, row)) for row in c.fetchall()]


def test_the_sites_result_replaces_the_typed_one(db):
    summary(db, buyin=1000, fee=100, buyinCurrency='USD').insertOrUpdate()
    typed(db, 'rank winnings winningscurrency t.entries', rank=3, winnings=15000, winningsCurrency='USD', t_entries=100)
    summary(db, [{'rank': 1, 'winnings': 20000}], buyin=1000, fee=100, buyinCurrency='USD', entries=142, prizepool=142000).insertOrUpdate()
    row, = stored(db)
    assert (row['rank'], row['winnings'], row['entries'], row['prizepool']) == (1, 20000, 142, 142000)
    assert row['comment'] == 'typed:site'


def test_what_the_site_leaves_out_stays_typed(db):
    summary(db, buyin=1000, fee=100, buyinCurrency='USD').insertOrUpdate()
    typed(db, 'rank winnings winningscurrency rebuycount t.entries', rank=3, winnings=15000, winningsCurrency='USD', rebuyCount=2, t_entries=100)
    summary(db, [{'rank': 1, 'winnings': 0}], buyin=1000, fee=100, buyinCurrency='USD').insertOrUpdate()
    row, = stored(db)
    assert (row['rank'], row['winnings'], row['rebuys'], row['entries']) == (1, 0, 2, 100)
    assert row['comment'] == 'typed:site rebuycount t.entries'


def test_a_summary_without_a_result_changes_nothing(db):
    summary(db, buyin=1000, fee=100, buyinCurrency='USD').insertOrUpdate()
    typed(db, 'rank winnings winningscurrency', rank=3, winnings=15000, winningsCurrency='USD')
    before = stored(db)
    summary(db, buyin=1000, fee=100, buyinCurrency='USD').insertOrUpdate()
    assert stored(db) == before


def test_the_sites_buyin_replaces_the_typed_one(db):
    summary(db).insertOrUpdate()
    typed(db, 'winnings winningscurrency tt.currency tt.buyin tt.fee', winnings=0, winningsCurrency='EUR', tt_currency='EUR', tt_buyin=700, tt_fee=70)
    summary(db, buyin=1000, buyinCurrency='USD').insertOrUpdate()
    row, = stored(db)
    assert (row['currency'], row['buyin'], row['fee'], row['winnings']) == ('USD', 1000, 0, 0)
    assert row['comment'] == 'typed:site winnings winningscurrency'


def test_a_typed_result_makes_room_for_several_entries(db):
    summary(db, buyin=1000, fee=100, buyinCurrency='USD').insertOrUpdate()
    typed(db, 'winnings winningscurrency', winnings=15000, winningsCurrency='USD')
    summary(db, [{}, {'rank': 2, 'winnings': 9000}], buyin=1000, fee=100, buyinCurrency='USD').insertOrUpdate()
    assert [(r['entry'], r['winnings']) for r in stored(db)] == [(1, None), (2, 9000)]


def test_without_typed_results_the_first_value_stays_as_before(db):
    summary(db, [{'rank': 3, 'winnings': 15000}], buyin=1000, fee=100, buyinCurrency='USD', entries=100).insertOrUpdate()
    summary(db, [{'rank': 1, 'winnings': 20000}], buyin=1000, fee=100, buyinCurrency='USD', entries=142).insertOrUpdate()
    row, = stored(db)
    assert (row['rank'], row['winnings'], row['entries'], row['comment']) == (3, 15000, 100, None)
