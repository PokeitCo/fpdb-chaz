#!/usr/bin/env python
# -*- coding: utf-8 -*-
#
#    This program is free software; you can redistribute it and/or modify
#    it under the terms of the GNU General Public License as published by
#    the Free Software Foundation; either version 2 of the License, or
#    (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
#    GNU General Public License for more details.
#
#    You should have received a copy of the GNU General Public License
#    along with this program; if not, write to the Free Software
#    Foundation, Inc., 59 Temple Place, Suite 330, Boston, MA 02111-1307 USA
########################################################################

"""Rewrites French and Swedish Unibet hands into the English layout, which
UnibetToFpdb then reads like any other hand. The cards are translated too.

  French   Partie N : Table NAME - 1.00/2.00 - ...
  Swedish  Spel #N: Bord NAME - 1.00/2.00 - ...

A line that is not in the lists below raises UnknownPhrase, so that a hand is never
stored without it. Connection messages ('NAME est ...', 'NAME är ...') are left out.
"""

from __future__ import unicode_literals

import re


class UnknownPhrase(Exception):
    """A line that is not in the lists below."""


IDENTIFY = r'Partie \d+ ?: Table |Spel #\d+: Bord '

# Every form of the line that gives a player's cards, in the untranslated text
re_Dealt = re.compile(r'^(?:Dealt to|Distribué à|Delat ut till) (?P<PNAME>.+?)(?:\[Unibet_\w+\])? \[\w', re.MULTILINE|re.UNICODE)

A = r'([$€£]?\d[\d.,]*)'

FRENCH = (
    (r'Partie (\d+) ?: Table (.+)',                         r'Game #\1: Table \2'),
    (r'\*+ Joueurs assis \*+',                              r'*** Seated players ***'),
    (r'\*+ Blinds et bouton \*+',                           r'*** Blinds and button ***'),
    (r'\*+ Cartes fermées \*+',                             r'*** Hole cards ***'),
    (r'\*+ Préflop \*+',                                    r'*** Preflop ***'),
    (r'\*+ (Flop|Turn|River) \*+ (\[.+\])',                 r'*** \1 *** \2'),
    (r'\*+ Abattage \*+',                                   r'*** Showdown ***'),
    (r'\*+ Sommaire \*+',                                   r'*** Summary ***'),
    (r'Siège (\d+) ?: (.+) \(%s\) ?- Butin %s' % (A, A),    r'Seat \1: \2 (\3) - \4 bounty'),
    (r'Siège (\d+) ?: (.+) \(%s\)' % A,                    r'Seat \1: \2 (\3)'),
    (r'(.+) possède le bouton',                            r'\1 has the button'),
    (r"(.+) place l[’']ante %s" % A,                      r'\1 posts ante \2'),
    (r'(.+) place le petit blind %s' % A,                  r'\1 posts small blind \2'),
    (r'(.+) place le gros blind %s' % A,                   r'\1 posts big blind \2'),
    (r'A distribué les cartes à (.+)',                     r'Dealt in \1'),
    (r'Distribué à (.+) (\[.+\])',                         r'Dealt to \1 \2'),
    (r'(.+) se couche',                                    r'\1 folds'),
    (r'(.+) checke',                                       r'\1 checks'),
    (r'(.+) suit à %s' % A,                                r'\1 calls \2'),
    (r'(.+) mise %s' % A,                                  r'\1 bets \2'),
    (r'(.+) relance de %s à %s' % (A, A),                  r'\1 raises \2 to \3'),
    (r'Mise non suivie rendue à (.+) : %s' % A,            r'Uncalled bet returned to \1: \2'),
    (r'(.+) montre (\[.+\]), (.+)',                        r'\1 shows \2, \3'),
    (r'(.+) remporte pot principal, %s' % A,               r'\1 wins main pot, \2'),
    (r'(.+) remporte pot annexe #(\d+),? %s' % A,          r'\1 wins side pot #\2, \3'),
    (r'(.+) remporte %s' % A,                              r'\1 wins \2'),
    (r'(.+) a terminé le classement à la (\w+) place',     r'\1 finished the tournament in \2 place'),
    (r'Totale pot (.+)',                                   r'Total pot \1'),
    (r'Place (\d+) ?: (.+?) ?: a misé (.+)',               r'Seat \1: \2: bet \3'),
)

SWEDISH = (
    (r'Spel #(\d+): Bord (.+)',                            r'Game #\1: Table \2'),
    (r'\*+ Antalet spelare \*+',                            r'*** Seated players ***'),
    (r'\*+ Blindar och knapp \*+',                          r'*** Blinds and button ***'),
    (r'\*+ Hålkort \*+',                                    r'*** Hole cards ***'),
    (r'\*+ Innan flop \*+',                                 r'*** Preflop ***'),
    (r'\*+ (Flop|Turn|River) \*+ (\[.+\])',                 r'*** \1 *** \2'),
    (r'\*+ Sammanfattning \*+',                             r'*** Summary ***'),
    (r'Platser (\d+): (.+) \(%s\)' % A,                    r'Seat \1: \2 (\3)'),
    (r'Platser (\d+): (.+) \(%s\) \(sitter ut\)' % A,      r'Seat \1: \2 (\3) (sitting out)'),
    (r'(.+) har knappen',                                  r'\1 has the button'),
    (r'(.+) lägger lilla mörken %s' % A,                   r'\1 posts small blind \2'),
    (r'(.+) lägger stora mörken %s' % A,                   r'\1 posts big blind \2'),
    (r'Dealt in (.+)',                                     r'Dealt in \1'),
    (r'Delat ut till (.+) (\[.+\])',                       r'Dealt to \1 \2'),
    (r'(.+) lägger sig',                                   r'\1 folds'),
    (r'(.+) passar',                                       r'\1 checks'),
    (r'(.+) synar %s' % A,                                 r'\1 calls \2'),
    (r'(.+) satsar %s' % A,                                r'\1 bets \2'),
    (r'(.+) höjer %s med %s' % (A, A),                     r'\1 raises \2 to \3'),
    (r'(.+) visar (\[.+\]), (.+)',                         r'\1 shows \2, \3'),
    (r'(.+) vinner %s' % A,                                r'\1 wins \2'),
    (r'Totalpot (.+?) Avgift (.+)',                        r'Total pot \1 Rake \2'),
    (r'Totalpot (.+)',                                     r'Total pot \1'),
    (r'Säte (\d+): (.+?): satsar (.+)',                    r'Seat \1: \2: bet \3'),
)

ALLIN = {'fr': ', et fait tapis', 'sv': None}   # not seen in Swedish yet
CONNECTION = {'fr': r'.+ est .+', 'sv': r'.+ är .+'}
LINES = dict((lang, [(re.compile('^' + rx + '$'), en) for rx, en in lines])
             for lang, lines in (('fr', FRENCH), ('sv', SWEDISH)))

# 1 is the ace, and V, D, R are the jack, queen and king; pique, coeur, carreau, trefle
RANKS = {'fr': {'1': 'A', 'R': 'K', 'D': 'Q', 'V': 'J', '10': 'T'}, 'sv': {}}
SUITS = {'fr': {'Pi': 's', 'Co': 'h', 'Ca': 'd', 'Tr': 'c'},
         # spader, hjarter, ruter, klover
         'sv': {'s': 's', 'h': 'h', 'r': 'd', 'k': 'c'}}
CARD = {'fr': re.compile(r'^(10|[1-9RDV])(Pi|Co|Ca|Tr)$'),
        'sv': re.compile(r'^([2-9TJQKA])([shrk])$')}
re_Cards = re.compile(r'\[(?!Unibet_)([^\]]+)\]')


def cards(lang, line):
    def group(m):
        out = []
        for card in m.group(1).split():
            c = CARD[lang].match(card)
            if not c:
                raise UnknownPhrase(line)
            out.append(RANKS[lang].get(c.group(1), c.group(1)) + SUITS[lang][c.group(2)])
        return '[%s]' % ' '.join(out)
    return re_Cards.sub(group, line)


def translate(handText):
    """The hand in English; handText itself if it is in English already."""
    m = re.match('\ufeff?(?:(Partie)|(Spel)) #?\\d', handText)
    if not m:
        return handText
    lang = 'fr' if m.group(1) else 'sv'
    out = []
    for line in handText.lstrip('\ufeff').split('\n'):
        line = line.strip()
        if not line:
            continue
        allin = ''
        if ALLIN[lang] and line.endswith(ALLIN[lang]):
            line, allin = line[:-len(ALLIN[lang])], ', and is all-in'
        for rx, en in LINES[lang]:
            if rx.match(line):
                line = rx.sub(en, line)
                break
        else:
            if re.match(CONNECTION[lang], line):
                continue
            raise UnknownPhrase(line)
        if line.startswith(('Dealt to ', '*** ')) or ' shows [' in line:
            line = cards(lang, line)
        out.append(line + allin)
    # The header can keep the game and the prize in French
    out[0] = out[0].replace(' - Limite du pot Omaha', ' - Pot Limit Omaha').replace(' - Prix total ', ' - Total prize ')
    # Swedish calls the showdown 'Sammanfattning' too
    while out.count('*** Summary ***') > 1:
        out[out.index('*** Summary ***')] = '*** Showdown ***'
    return '\n'.join(out)
