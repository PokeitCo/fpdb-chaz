#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""The cache queries name their columns in the order the values arrive in.

Database.py builds every cache row from CACHE_KEYS and hands it to the insert and update
queries in SQL.py by position, so a query that lists two columns the other way round saves
their numbers swapped without any error.

Run with:  python -m pytest test_CacheColumns.py
"""

import re

import pytest

import Database
import SQL

KEYS = [k.lower() for k in Database.CACHE_KEYS]
CACHES = ['hudcache', 'cardscache', 'positionscache', 'SC', 'TC']
SERVERS = ['postgresql', 'mysql', 'sqlite']


def query(server, name):
    return SQL.Sql(db_server=server).query[name]


@pytest.mark.parametrize('server', SERVERS)
@pytest.mark.parametrize('cache', CACHES)
def test_insert(server, cache):
    columns = re.search(r'\((.*?)\)', query(server, 'insert_' + cache), re.S).group(1)
    columns = [c.strip().lower() for c in columns.split(',')]
    assert columns[-len(KEYS):] == KEYS


@pytest.mark.parametrize('server', SERVERS)
@pytest.mark.parametrize('cache', CACHES)
def test_update(server, cache):
    added = re.findall(r'(\w+)\s*=\s*(\w+)\s*\+\s*(?:%s|\?)', query(server, 'update_' + cache))
    assert [a.lower() for a, b in added] == KEYS
    assert [b.lower() for a, b in added] == KEYS


@pytest.mark.parametrize('server', SERVERS)
def test_rebuild(server):
    insert, select = re.split(r'(?i)\bselect\b', query(server, 'rebuildCache'), 1)
    columns = [c.lower() for c in re.findall(r',\s*(\w+)', insert)]
    values = [v.lower() for v in re.split(r'\n\s*,', re.split(r'(?i)\bfrom\b', select, 1)[0])[1:]]
    assert sorted(columns) == sorted(KEYS)
    assert len(values) == len(columns)
    for column, value in zip(columns, values):
        if column == 'n':
            assert 'count(1)' in value
        elif column in ('showdownwinnings', 'nonshowdownwinnings'):
            assert 'sawshowdown' in value and 'totalprofit' in value
        else:
            assert re.search(r'\b%s\b' % column, value), (column, value)


@pytest.mark.parametrize('server', SERVERS)
def test_hands_players(server):
    columns = re.search(r'\((.*?)\)', query(server, 'store_hands_players'), re.S).group(1)
    columns = [c.strip().lower() for c in columns.split(',')]
    # HANDS_PLAYERS_KEYS is kept back to front, see Database.py
    assert columns == ['handid', 'playerid'] + [k.lower() for k in reversed(Database.HANDS_PLAYERS_KEYS)]
