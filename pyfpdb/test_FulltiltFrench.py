#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Hands of Full Tilt's French site start with 'Full Tilt Poker.fr Game #'.

Run with:  python -m pytest test_FulltiltFrench.py
"""

import os

import Configuration
import IdentifySite

SAMPLE = os.path.join('regression-test-files', 'cash', 'FTP', 'Flop', 'NLHE-6max-EUR-0.01-0.02.201008.Weird.table.character.txt')


def test_full_tilt_fr_is_full_tilt():
    ids = IdentifySite.IdentifySite(Configuration.Config(file="HUD_config.test.xml"))
    text, codec = ids.read_file(SAMPLE)
    french = text.replace(u'Full Tilt Poker Game #', u'Full Tilt Poker.fr Game #')
    assert french != text
    for hands in (text, french):
        assert ids.idSite(SAMPLE, hands, codec).site.name == 'Full Tilt Poker'
