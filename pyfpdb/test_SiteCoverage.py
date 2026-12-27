#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Which sites and games the regression files show as read (SiteCoverage.py).

Run with:  python -m pytest test_SiteCoverage.py
"""

import os
import shutil

import pytest

import SiteCoverage


def every(folder):
    return sorted(os.path.relpath(os.path.join(r, n), SiteCoverage.FILES)
                  for r, d, names in os.walk(os.path.join(SiteCoverage.FILES, folder)) for n in names)


def files(tmpdir, *paths):
    """A folder with only these regression files."""
    for path in paths:
        to = str(tmpdir.join(path))
        if not os.path.isdir(os.path.dirname(to)):
            os.makedirs(os.path.dirname(to))
        shutil.copy(os.path.join(SiteCoverage.FILES, path), to)
    return str(tmpdir)


def test_every_site_has_a_name():
    names = SiteCoverage.site_names()
    assert (names[1], names[26], names[27], names[40]) == ('Full Tilt Poker', 'Run It Once Poker', 'GGPoker', 'Betclic')
    assert sorted(names) == range(1, max(names) + 1)


def test_a_result_without_hands(tmpdir):
    found = SiteCoverage.coverage(files(tmpdir, 'summaries/GGPoker/NLHE-MTT-USD-10-2-10-202609.bounty.made.up.txt'))
    assert found['sites'] == {'27': {'name': 'GGPoker', 'games': {}, 'results': 1}}


def test_a_hand_that_is_cut_off_does_not_count(tmpdir):
    folder = files(tmpdir, every('cash/Betclic')[0])
    whole = SiteCoverage.coverage(folder)
    assert whole['sites']['40']['games'] and whole['read']
    path = [os.path.join(r, n) for r, d, names in os.walk(folder) for n in names][0]
    with open(path) as f:
        text = f.read()
    with open(path, 'w') as f:
        f.write(text[:len(text) / whole['read'] / 2])
    cut = SiteCoverage.coverage(folder)
    assert cut['sites'] == {} and cut['not_counted'] == 1


def test_merge_has_the_result_in_the_hands(tmpdir):
    path = [p for p in every('tour/Merge') if p.endswith('NLHE-HU-USD-5.75-STT-201208.new.header.format.txt')][0]
    merge = SiteCoverage.coverage(files(tmpdir, path))['sites']['12']
    assert merge['games'].keys() == ['holdem'] and merge['games']['holdem']['tour'] and merge['results']


@pytest.mark.parametrize('path', ['cash/PokerTracker', 'summaries/PokerTracker'])
def test_text_from_pokertracker_says_nothing_about_a_site(tmpdir, path):
    some = [p for p in every(path) if p.endswith('.txt')][:3]
    assert some and SiteCoverage.coverage(files(tmpdir, *some))['sites'] == {}
