#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""GG hands don't say their time zone: the name of the file, in UTC, gives it.

Run with:  python -m pytest test_GGPokerTimes.py
"""

from __future__ import unicode_literals

import codecs
import datetime

import pytest

import Configuration
import GGPokerToFpdb

HANDS = 'regression-test-files/cash/GGPoker/Flop/PLO-6max-USD-0.5-1.00-202006.txt'  # 13 hands, the first at 13:14:21
SPLIT = 'GGPoker_1234-%s - PLOBronze5 - 0.5 - 1 - 6max_1766750000.12_%06d.txt'


def blocks():
    with codecs.open(HANDS, 'r', 'utf-8-sig') as f:
        return [b for b in f.read().replace('\r\n', '\n').strip().split('\n\n') if b.strip()]


def first_time(folder, name, hands):
    path = folder.join(name)
    path.write_text('\n\n\n'.join(hands) + '\n\n\n', 'utf-8')
    config = Configuration.Config(file='HUD_config.test.xml')
    config.get_site_id = lambda name: 0
    hhc = GGPokerToFpdb.GGPoker(config, in_path=path.strpath, autostart=False)
    hhc.start()
    done = hhc.getProcessedHands()
    assert len(done) == len(hands)
    return min(h.startTime for h in done).replace(tzinfo=None)


def at(hour, minute, day=13):
    return datetime.datetime(2020, 6, day, hour, minute, 21)


EASTERN = at(17, 14)


@pytest.mark.parametrize('name, start', [
    ('GG20200613-1014 - PLOBronze5 - 0.5 - 1 - 6max.txt', at(10, 14)),   # UTC+3
    ('GG20200613-1712 - PLOBronze5 - 0.5 - 1 - 6max.txt', at(17, 14)),   # UTC-4
    ('GG20200613-0014 - PLOBronze5 - 0.5 - 1 - 6max.txt', at(0, 14)),    # UTC+13
    ('GG20200614-0014 - PLOBronze5 - 0.5 - 1 - 6max.txt', at(0, 14, 14)),  # UTC-11
    ('GG20200613-0744 - PLOBronze5 - 0.5 - 1 - 6max.txt', at(7, 44)),    # UTC+5:30
    ('GG20200613-1644 - PLOBronze5 - 0.5 - 1 - 6max.txt', at(16, 44)),   # UTC-3:30
    ('GG20200613-1314 - PLOBronze5 - 0.5 - 1 - 6max.txt', at(13, 14)),   # the same time: UTC
    (SPLIT % ('GG20200613-1014', 1), at(10, 14)),
])
def test_clock_from_file_name(tmpdir, name, start):
    assert first_time(tmpdir, name, blocks()) == start


@pytest.mark.parametrize('name', [
    'hands.txt',
    'GG20200613-1040 - PLOBronze5 - 0.5 - 1 - 6max.txt',   # no time zone is 2:34 from UTC
    'GG20200601-1014 - PLOBronze5 - 0.5 - 1 - 6max.txt',   # another day
    'GG20209913-1014 - PLOBronze5 - 0.5 - 1 - 6max.txt',
    SPLIT % ('GG20200613-1014', 2),                        # the first hand is in piece 1
])
def test_eastern_when_the_name_does_not_help(tmpdir, name):
    assert first_time(tmpdir, name, blocks()) == EASTERN


def many(count):
    hand, start = blocks()[0], datetime.datetime(2020, 6, 13, 13, 14, 21)
    return [hand.replace('#OM190765880', '#OM%d' % (190765880 + i))
                .replace('2020/06/13 13:14:21', (start + datetime.timedelta(minutes=i)).strftime('%Y/%m/%d %H:%M:%S'))
            for i in range(count)]


def test_newest_hand_on_top(tmpdir):
    name = SPLIT % ('GG20200613-1014', 1)
    assert first_time(tmpdir, name, many(100)[::-1]) == at(10, 14)
    # With a second piece beside it, this one may miss the first hands of the session
    tmpdir.join(SPLIT % ('GG20200613-1014', 2)).write('')
    assert first_time(tmpdir, name, many(100)[::-1]) == EASTERN
    assert first_time(tmpdir, name, many(100)) == at(10, 14)


def test_any_piece_with_the_first_time_in_its_name(tmpdir):
    name = 'GGPoker_1234-GG20200613-0914 - PLOBronze5 - 0.5 - 1 - 6max_first20200613121421_1766750000.12_000002.txt'
    assert first_time(tmpdir, name, blocks()) == at(10, 14)
