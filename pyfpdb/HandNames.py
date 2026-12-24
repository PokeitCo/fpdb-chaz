#!/usr/bin/env python
# -*- coding: utf-8 -*-
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU Affero General Public License as published by
#    the Free Software Foundation, version 3 of the License.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU General Public License for more details.
#
#    You should have received a copy of the GNU Affero General Public License
#    along with this program. If not, see <http://www.gnu.org/licenses/>.
#    In the "official" distribution you can find the license in agpl-3.0.txt.
"""The finished name of each hand at showdown, saved in HandsPlayers.handString.

For the games HandsStove can't hold a name for: badugi has no place in the Rank
table, and most of the others split the pot between two kinds of hand. A split
pot's name is "OMAHA: a flush, Ace high; 2-7: 8-7-4-3-2".

pokereval does the ranking. A hand only gets a name if the money agrees with it:
when the best hand by these rules was not paid, the hand was played by other
rules, and the site's own words are kept.

pokeit.co works the same names out for hands saved before this (lib/HandNames.php
there), in the same words. Change them together: test_HandNames.py and the site's
tests/hand-names share cases.json.
"""

import Card

PHENOM = 31

# What each half of the pot is won with
HALVES = {
    'razz'     : [('l', 'a5')],
    'a5_1draw' : [('l', 'a5')],
    'a5_3draw' : [('l', 'a5')],
    '27_razz'  : [('l', '27')],
    'badugi'   : [('l', 'badugi')],
    'badacey'  : [('h', 'badugi'), ('l', 'a5')],
    'badeucey' : [('h', 'badugiAceHigh'), ('l', '27')],
    'drawmaha' : [('h', 'omaha'), ('l', '27')],
    'dramadugi': [('h', 'omaha'), ('l', 'badugi')],
    'sstudhilo': [('h', 'high'), ('l', 'a5or8')],
    'studhlreg': [('h', 'high'), ('l', 'a5')],
    's27_razz' : [('l', '27')],
    'archie'   : [('h', 'high'), ('l', 'a5or8')],
}

# The game pokereval ranks each low by. It has always known the eight or better
LOWS = {'a5': 'razz', '27': 'lowball27', 'badugi': 'badugi', 'badugiAceHigh': 'badugi_acehigh', 'a5or8': None}

LABELS = {'badugi': 'BADUGI: ', 'badugiAceHigh': 'BADUGI: ', 'omaha': 'OMAHA: ', '27': '2-7: ', 'a5': 'A-5: ',
          'draw': 'DRAW: ', 'high': 'HI: ', 'a5or8': 'LO: '}


def canRank(pokereval, category):
    """Whether this pokereval has every ranking the game needs. One from before
    the low games were added hasn't, and then the site's words are kept."""
    known = getattr(pokereval, 'LOW_GAMES', ())
    return category in HALVES and not [r for (h, r) in HALVES[category] if LOWS.get(r) and LOWS[r] not in known]


def best(pokereval, rules, cards, board=[]):
    """What the cards make: (score, kind, ranks from the most important down).
    A higher score is a better hand. None if there is no such hand."""
    if rules in LOWS:
        value, hand = pokereval.best('low', cards, [], LOWS[rules])
        value = -value
    elif rules == 'omaha':
        value, hand = pokereval.best('hi', cards, board)
    else:
        value, hand = pokereval.best('hi', cards + (board if rules == 'high' else []))
    if hand[0] == 'Nothing':
        return None
    return value, hand[0], ''.join([pokereval.card2string(c)[0] for c in hand[1:]])


def text(rules, hand, split):
    """The name of what best() returned. Straight from getHandString() on the site"""
    score, kind, cards = hand
    low = rules in LOWS
    if kind == 'Badugi':
        missing = len(cards) < 4
        if split:
            return '-'.join(cards) + (' (%d card%s)' % (len(cards), '' if len(cards) == 1 else 's') if missing else '')
        return (('a %d-card badugi, ' % len(cards)) if missing else 'a badugi, ') + '-'.join(cards)
    if kind == 'NoPair':
        return '-'.join(cards) if low else 'high card, ' + Card.names[cards[0]][0]
    if kind == 'OnePair':
        return 'a pair of ' + Card.names[cards[0]][1]
    if kind == 'TwoPair':
        return 'two pair, %s and %s' % (Card.names[cards[0]][1], Card.names[cards[2]][1])
    if kind == 'Trips':
        return 'three of a kind, ' + Card.names[cards[0]][1]
    if kind == 'Straight':
        return 'a straight, %s to %s' % (Card.names[cards[4]][0], Card.names[cards[0]][0])
    if kind == 'Flush':
        return 'a flush, %s high' % Card.names[cards[0]][0]
    if kind == 'FlHouse':
        return 'a full house, %s full of %s' % (Card.names[cards[0]][1], Card.names[cards[3]][1])
    if kind == 'Quads':
        return 'four of a kind, ' + Card.names[cards[0]][1]
    if cards[0] == 'A':
        return 'a Royal Flush'
    return 'a straight flush, %s high' % Card.names[cards[0]][0]


def finalCards(hand, player):
    """The player's cards at the end of the hand, or None if one is unknown"""
    base, evalgame, hilo, streets, last, hrange = Card.games[hand.gametype['category']]
    held = [str(c) for c in hand.join_holecards(player, asList=True)]
    if base == 'draw':
        # The last street the site gave cards for: it doesn't repeat them for a player who stood pat
        sets = [held[start:end] for (start, end) in hrange]
        sets = [s for s in sets if [c for c in s if Card.encodeCardList.get(c)]]
        cards, size = sets and sets[-1] or [], hrange[0][1]
    else:
        cards, size = held, 7
    if len(cards) != size or len(set(cards)) != size or [c for c in cards if not Card.encodeCardList.get(c)]:
        return None
    return cards


def names(pokereval, category, siteId, players, board, allIn):
    """{player: name} for the players whose cards are known.
    players: {player: (cards or None, was paid)} for everyone at showdown"""
    tries = [HALVES[category]]
    if category == 'drawmaha':
        # Also played with a high draw hand, under the same name here. The money tells which one it was
        tries.append([('h', 'omaha'), ('l', 'draw')])
    fits = [(halves, _fit(pokereval, halves, siteId, players, board, allIn)) for halves in tries]
    fits = [(halves, rows) for (halves, rows) in fits if rows is not None]
    if not fits:
        return {}
    (halves, rows), result = fits[0], {}
    split = len(halves) > 1
    for player, row in rows.iteritems():
        # When both ways fit the money, only the half they share is sure
        parts = [(LABELS[rules] if split else '') + row[half] for (half, rules) in halves
                 if half in row and not (len(fits) > 1 and half == 'l')]
        if parts:
            result[player] = '; '.join(parts)
    return result


def _fit(pokereval, halves, siteId, players, board, allIn):
    """{player: {half: name}}, or None if the best hands by these rules are not the ones that were paid"""
    made, hidden, won, top = {}, 0, {}, {}
    for player, (cards, paid) in players.iteritems():
        if not cards:
            hidden += 2 if paid else 1
            continue
        for half, rules in halves:
            if rules == 'omaha' and len(board) != 5:
                continue
            made.setdefault(half, {})[player] = best(pokereval, rules, cards, board)
    if not made:
        return {}
    for half in made:
        hands = dict([(p, h) for (p, h) in made[half].iteritems() if h])
        if hands:
            top[half] = max([h[0] for h in hands.values()])
        for p, h in hands.iteritems():
            if h[0] == top[half]:
                won[p] = True
    # A paid player whose cards we don't know can have had the best hand
    if hidden < 2:
        if [p for p in won if not players[p][1]]:
            return None
        # With nobody all in there is no side pot to win with a worse hand
        if not allIn and not hidden and len(made) == len(halves) and [p for p in players if players[p][1] and p not in won]:
            return None
    rows = {}
    for half, rules in halves:
        for p, h in made.get(half, {}).iteritems():
            # Only some places play the ace high in Badeucey's badugi
            if not h or (rules == 'badugiAceHigh' and siteId != PHENOM and 'A' in h[2]):
                continue
            name = text(rules, h, len(halves) > 1)
            # The same words for two hands, but one wins
            if h[0] == top[half] and [o for o in made[half].values() if o and o[0] != h[0] and text(rules, o, len(halves) > 1) == name]:
                name += ' - %s %s' % ('lower' if rules in LOWS else 'higher', 'flush' if 'Flush' in h[1] else 'kicker')
            rows.setdefault(p, {})[half] = name
    return rows


def nameHands(pokereval, hand, handsplayers, handsactions):
    """Write the names over the site's words, where there are any to give"""
    category = hand.gametype['category']
    if not canRank(pokereval, category) or hand.runItTimes >= 2 or hand.gametype.get('split'):
        return
    players = {}
    for name, hp in handsplayers.iteritems():
        if hp['sawShowdown']:
            players[name] = (finalCards(hand, name), hp['winnings'] > 0)
    board = []
    if 'omaha' in [rules for (half, rules) in HALVES[category]]:
        board = [str(c) for street in hand.communityStreets for c in hand.board.get(street, [])]
    dealt = board + [c for (cards, paid) in players.values() for c in cards or []]
    if len(dealt) != len(set(dealt)):
        return  # the same card twice
    allIn = [a for a in handsactions.values() if a['allIn']]
    for name, words in names(pokereval, category, hand.siteId, players, board, allIn).iteritems():
        handsplayers[name]['handString'] = words
