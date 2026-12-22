#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Short deck (6+) hands: which sites' hands are ranked, and by which game.

Run with:  python -m pytest test_ShortDeck.py
"""

import pytest

import Card
import DerivedStats


class FakeHand(object):
    def __init__(self, sitename, category):
        self.sitename = sitename
        self.gametype = {'category': category}


class NewPokerEval(object):
    SHORTDECK_GAMES = ('shortdeck', 'shortdeck_trips')


class OldPokerEval(object):
    pass


def evalgame(monkeypatch, pokereval, sitename, category='6_holdem'):
    monkeypatch.setattr(DerivedStats, 'pokereval', pokereval)
    return DerivedStats.getEvalGame(FakeHand(sitename, category))


@pytest.mark.parametrize('sitename, game', [
    ('GGPoker', 'shortdeck'),
    ('PartyPoker', 'shortdeck'),
    ('PokerStars', 'shortdeck'),
    ('WinningPoker', 'shortdeck_trips'),
])
def test_listed_site(monkeypatch, sitename, game):
    assert evalgame(monkeypatch, NewPokerEval(), sitename) == game


def test_site_that_is_not_settled(monkeypatch):
    assert evalgame(monkeypatch, NewPokerEval(), 'A new site') is None


@pytest.mark.parametrize('pokereval', [OldPokerEval(), None])
def test_pokereval_without_short_deck(monkeypatch, pokereval):
    assert evalgame(monkeypatch, pokereval, 'GGPoker') is None


def test_other_games_do_not_depend_on_the_site(monkeypatch):
    for category in Card.games:
        if category != '6_holdem':
            assert evalgame(monkeypatch, NewPokerEval(), 'GGPoker', category) == Card.games[category][1]


def test_only_known_games_are_listed():
    assert set(Card.shortDeckGames.values()) <= set(NewPokerEval.SHORTDECK_GAMES)
