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

"""Rewrites PokerStars (and Sisal, Snai) hands in other languages into the English
layout, which PokerStarsToFpdb then reads like any other hand.

A hand is only rewritten when its header is one of the translated ones below, so
English hands never come through here:

  Portuguese  Mão PokerStars #N:            Mão #N da PokerStars:
  Spanish     Mano n.º N de PokerStars:     Mano #N de PokerStars:
  French      Main PokerStars n°N :
  Italian     Mano PokerStars n° N:         Mano Sisal n° N:         Mano Snai n° N:
  German      PokerStars Hand Nr. N:

Portuguese and Spanish come in two wordings (Brazil and Portugal, Spain and Latin
America); both are listed under the one language.

Card letters are the same in every language. The name of a made hand ('dois
pares, Dez e Sete') is kept as it was written.

A line that would change the result of the hand if it was missed (a player's
action or seat, a cash-out, a street, a summary line) raises UnknownPhrase when it is not
in the lists, so that a hand is never stored without it. Other lines that are
not listed (chat, connection messages) are passed on as they are.

To add a language: add its header to HEADERS and re_Header, and a dictionary of
its phrases to LANGUAGES. In a phrase,
  {A} is an amount, {C} is one or more groups of cards in brackets,
  {P} is a player's name, {R} is a finishing place, {N} is a number,
and {1}, {2} ... in the English text are those pieces in the order they came.
"""

from __future__ import unicode_literals

import re


class UnknownPhrase(Exception):
    """A line that matters to the hand is not in the lists below."""


AMOUNT = r'(?:[$€£]\s?)?\d+(?:[.,]\d+)*(?:\s?[$€£])?'
PIECES = {'A': '(%s)' % AMOUNT,
          'C': r'(\[[^\]]*\](?:\s?\[[^\]]*\])*)',
          'P': r'(.+?)',
          'R': r'(\d+)',
          'N': r'(\d+)'}

# ---------------------------------------------------------------------------
# The phrases of each language
#
#   seat, chips     Lugar 3: NAME (1500 em fichas)
#   sitout, late    what follows the chips of a player who is not in the hand
#   table, button   Mesa 'NAME' 6-max BUTTON
#   total, rake     Total pote 100 | comissão 0
#   board           Mesa [..]
#   allin, cap      the end of an action that puts a player all-in, or at the cap of a cap table
#   streets         the text between the asterisks
#   actions         after 'NAME: '
#   events          after 'NAME '
#   lines           whole lines
#   positions       after 'Lugar 3: NAME ' in the summary
#   results         after the positions in the summary
#   won, lost       after the shown cards in the summary
#   cashout         notes at the end of those lines
# ---------------------------------------------------------------------------

LANGUAGES = {
    'pt': {
        'seat': r'Lugar', 'chips': r'em fichas',
        'sitout': r'está sit out', 'late': r'Fora da mão',
        'table': r'Mesa', 'button': r'Lugar #{N} é o botão',
        'total': r'Total pote', 'rake': r'comissão', 'board': r'Mesa',
        'allin': r'e está all-in', 'cap': r'e atingiu o cap de {A}',
        'streets': {'CARTAS DA MÃO': 'HOLE CARDS',
                    'CARTAS HOLE'  : 'HOLE CARDS',
                    '3º STREET'    : '3rd STREET',
                    '4º STREET'    : '4th STREET',
                    '5º STREET'    : '5th STREET',
                    '6º STREET'    : '6th STREET',
                    'SUMÁRIO'      : 'SUMMARY'},
        'actions': [(r'coloca ante {A}',             'posts the ante {1}'),
                    (r'(?:paga o|é) small blind {A}', 'posts small blind {1}'),
                    (r'(?:paga o|é) big blind {A}',  'posts big blind {1}'),
                    (r'paga o small e big blinds {A}', 'posts small & big blinds {1}'),
                    (r'desiste {C}',                 'folds {1}'),
                    (r'desiste',                     'folds'),
                    (r'passa',                       'checks'),
                    (r'iguala {A}',                  'calls {1}'),
                    (r'aposta {A}',                  'bets {1}'),
                    (r'(?:aumenta|sobe) {A} para {A}', 'raises {1} to {2}'),
                    (r'Sobe {A}',                    'brings in for {1}'),
                    (r'mostra {C}',                  'shows {1}'),
                    (r'não mostra a mão',            "doesn't show hand"),
                    (r'esconde a mão',               'mucks hand'),
                    (r'está sit out',                'is sitting out')],
        'events':  [(r'recebe {C}',                  'Dealt to {name} {1}'),
                    (r'recebeu {A} do pote',         'collected {1} from pot'),
                    (r'recebeu {A} do principal pote', 'collected {1} from main pot'),
                    (r'recebeu {A} do secundário pote(-\d+)?', 'collected {1} from side pot{2}'),
                    (r'terminou o torneio em {R}º lugar', 'finished the tournament in {1} place'),
                    (r'Acabou o torneio em {R}º lugar e recebeu {A}\.?',
                                                     'finished the tournament in {1} place and received {2}.'),
                    (r'ganhou o torneio e recebeu {A} - parabéns!',
                                                     'wins the tournament and receives {1} - congratulations!'),
                    (r'vence a recompensa de {A} por eliminar {P}',
                                                     'wins the {1} bounty for eliminating {2}'),
                    (r"ganha {A} por eliminar {P} e seu próprio '?bounty'? aumenta de {A} para {A}",
                                                     'wins {1} for eliminating {2} and their own bounty increases by {3} to {4}'),
                    (r'retirou a aposta da mão por {A} \| Taxa de Retirar Aposta {A}',
                                                     'cashed out the hand for {1} | Cash Out Fee {2}')],
        'lines':   [(r'Aposta não-igualada \({A}\) voltou para {P}', 'Uncalled bet ({1}) returned to {2}')],
        'positions': {'Botão': 'button', 'small blind': 'small blind', 'big blind': 'big blind'},
        'results': [(r'desistiu antes (?:do )?Flop(?: \(não apostou\))?', 'folded before Flop'),
                    (r'desistiu no (Flop|Turn|River)', 'folded on the {1}'),
                    (r'desistiu no {R}º Street',     'folded on the {1} Street'),
                    (r'recebeu \({A}\)',             'collected ({1})'),
                    (r'escondeu as cartas {C}',      'mucked {1}')],
        'showed': r'mostrou', 'won': r'e ganhou \({A}\) com', 'lost': r'e perdeu com',
    },
    'es': {
        'seat': r'Asiento(?: n\.º)?', 'chips': r'en fichas',
        'sitout': r'está ausente', 'late': r'fuera de la mano',
        'table': r'Mesa', 'button': r'El asiento n\.º {N} es el botón',
        'total': r'(?:Bote|Pozo) total', 'rake': r'Comisión', 'board': r'(?:Comunitarias|Mesa)',
        'allin': r'y está all-in',
        'streets': {'CARTAS DE MANO' : 'HOLE CARDS',
                    'CARTAS PROPIAS' : 'HOLE CARDS',
                    'CONFRONTACIÓN'  : 'SHOW DOWN',
                    'RESUMEN'        : 'SUMMARY'},
        'actions': [(r'pone el ante {A}',            'posts the ante {1}'),
                    (r'pone (?:la )?ciega pequeña {A}', 'posts small blind {1}'),
                    (r'pone (?:la )?ciega grande {A}', 'posts big blind {1}'),
                    (r'(?:se retira|no va) {C}',     'folds {1}'),
                    (r'(?:se retira|no va)',         'folds'),
                    (r'pasa',                        'checks'),
                    (r'iguala {A}',                  'calls {1}'),
                    (r'apuesta {A}',                 'bets {1}'),
                    (r'sube {A} a {A}',              'raises {1} to {2}'),
                    (r'muestra {C}',                 'shows {1}'),
                    (r'no muestra su mano',          "doesn't show hand"),
                    (r'(?:tira|descarta) su mano sin mostrar', 'mucks hand'),
                    (r'está ausente',                'is sitting out')],
        'events':  [(r'se (?:lleva|llevó) {A} del (?:bote|pozo)', 'collected {1} from pot'),
                    (r'se (?:lleva|llevó) {A} del (?:bote principal|principal pozo)', 'collected {1} from main pot'),
                    (r'se (?:lleva|llevó) {A} del (?:bote secundario|secundario pozo)(-\d+)?',
                                                     'collected {1} from side pot{2}'),
                    (r'ha finalizado el torneo en (?:el )?{R}\.?º (?:posición|puesto)',
                                                     'finished the tournament in {1} place'),
                    (r'ha finalizado el torneo en (?:el )?{R}\.?º (?:posición|puesto) y se lleva {A}\.?',
                                                     'finished the tournament in {1} place and received {2}.'),
                    (r'gana la recompensa(?: de)? {A} por eliminar a {P}',
                                                     'wins the {1} bounty for eliminating {2}'),
                    (r'gana {A} por eliminar a {P} y su recompensa aumenta de {A} a {A}',
                                                     'wins {1} for eliminating {2} and their own bounty increases by {3} to {4}')],
        'lines':   [(r'Repartid[ao]s? a {P} {C}',    'Dealt to {1} {2}'),
                    (r'La apuesta no igualada \({A}\) (?:ha sido devuelta|se ha devuelto) a {P}',
                                                     'Uncalled bet ({1}) returned to {2}')],
        'positions': {'botón': 'button', 'ciega pequeña': 'small blind', 'ciega grande': 'big blind'},
        'results': [(r'(?:se retiró|no fue) antes del Flop(?: \(no apostó\))?', 'folded before Flop'),
                    (r'(?:se retiró|no fue) en el (Flop|Turn|River)', 'folded on the {1}'),
                    (r'recaudó \({A}\)',             'collected ({1})'),
                    (r'(?:tiró las cartas|descartó) sin mostrar {C}', 'mucked {1}')],
        'showed': r'(?:muestra|mostró)', 'won': r'y ganó \({A}\) con', 'lost': r'y perdió con',
    },
    'fr': {
        'seat': r'(?:Place|Siège)', 'chips': r'en jetons',
        'sitout': r'ne joue pas\.?', 'late': r'en dehors de la main',
        'table': r'Table', 'button': r'Siège #{N} est au bouton\.?',
        'total': r'Pot total', 'rake': r'Commission', 'board': r'Tableau',
        'allin': r'et est all-in',
        'streets': {'CARTES FERMÉES' : 'HOLE CARDS',
                    'TOURNANT'       : 'TURN',
                    'RIVIÈRE'        : 'RIVER',
                    'ABATTAGE'       : 'SHOW DOWN',
                    'SYNTHÈSE'       : 'SUMMARY'},
        'actions': [(r"met l'ante\.? {A}",           'posts the ante {1}'),
                    (r'met la petite blind\.? {A}',  'posts small blind {1}'),
                    (r'met la grosse blind\.? {A}',  'posts big blind {1}'),
                    (r'passe\.? {C}',                'folds {1}'),
                    (r'passe',                       'folds'),
                    (r'parole',                      'checks'),
                    (r'suit\.? {A}',                 'calls {1}'),
                    (r'mise\.? {A}',                 'bets {1}'),
                    (r'relance\.? {A} à {A}',        'raises {1} to {2}'),
                    (r'montre {C}',                  'shows {1}'),
                    (r'ne montre pas sa main',       "doesn't show hand"),
                    (r'cache la main perdante',      'mucks hand'),
                    (r'ne joue pas',                 'is sitting out')],
        'events':  [(r'a remporté {A} lors du pot ?\.?', 'collected {1} from pot'),
                    (r'a remporté {A} principal lors du pot ?\.?', 'collected {1} from main pot'),
                    (r'a remporté {A} parallèle(-\d+)? lors du pot ?\.?', 'collected {1} from side pot{2}'),
                    (r'a fini le tournoi en {R}(?:er|e) position\.?', 'finished the tournament in {1} place'),
                    (r'a fini le tournoi à la {R}(?:er|e|re) place et a reçu {A}\.?',
                                                     'finished the tournament in {1} place and received {2}.'),
                    (r'remporte le tournoi et reçoit {A} - félicitations !',
                                                     'wins the tournament and receives {1} - congratulations!')],
        'lines':   [(r'Distribuées(?: à)? {P} {C}',  'Dealt to {1} {2}'),
                    (r"Personne n'a suivi\. \({A}\) sont retournés à {P}\.", 'Uncalled bet ({1}) returned to {2}')],
        'positions': {'bouton': 'button', 'petite blind': 'small blind', 'grosse blind': 'big blind'},
        'results': [(r"s'est couché\.? avant (?:le )?Flop(?: \(n'a pas misé\))?", 'folded before Flop'),
                    (r"s'est couché\.? sur (?:le|la) (?:Tournant|Turn)", 'folded on the Turn'),
                    (r"s'est couché\.? sur (?:le|la) (?:Rivière|River)", 'folded on the River'),
                    (r"s'est couché\.? sur le Flop",  'folded on the Flop'),
                    (r'a remporté \({A}\)',          'collected ({1})'),
                    (r'a caché la main perdante\.? {C}', 'mucked {1}')],
        'showed': r'a montré', 'won': r'et a gagné \({A}\) avec', 'lost': r'et a perdu avec',
    },
    'it': {
        'seat': r'Posto', 'chips': r'chips',
        'sitout': r'è in sit-out', 'late': r'[^()]*\(spostato da un altro tavolo',
        'table': r'Tavolo', 'button': r'Il bottone è al posto {N}',
        'total': r'Piatto totale', 'rake': r'Rake', 'board': r'Board',
        'allin': r'ed è all-in',
        'streets': {'CARTE COPERTE' : 'HOLE CARDS',
                    'RIASSUNTO'     : 'SUMMARY'},
        'actions': [(r"mette l'ante {A}",            'posts the ante {1}'),
                    (r'(?:versa il piccolo buio|mette lo small blind) {A}', 'posts small blind {1}'),
                    (r'(?:versa il grande buio|mette il big blind) {A}', 'posts big blind {1}'),
                    (r'folda {C}',                   'folds {1}'),
                    (r'folda',                       'folds'),
                    (r'fa check',                    'checks'),
                    (r'chiama {A}',                  'calls {1}'),
                    (r'punta {A}',                   'bets {1}'),
                    (r'rilancia {A} fino a {A}',     'raises {1} to {2}'),
                    (r'mostra {C}',                  'shows {1}'),
                    (r'non mostra il punto',         "doesn't show hand"),
                    (r'non mostra le carte',         'mucks hand'),
                    (r'è in sit-out',                'is sitting out')],
        'events':  [(r'ha raccolto {A} dal piatto',  'collected {1} from pot'),
                    (r'ha raccolto {A} dal principale piatto', 'collected {1} from main pot'),
                    (r'ha raccolto {A} dal secondario piatto(-\d+)?', 'collected {1} from side pot{2}'),
                    (r'ha concluso il torneo al {R}° posto', 'finished the tournament in {1} place'),
                    (r'ha finito il torneo al {R}° posto ed? ha ricevuto {A}\.?',
                                                     'finished the tournament in {1} place and received {2}.'),
                    (r'vince il torneo e riceve {A} - congratulazioni!',
                                                     'wins the tournament and receives {1} - congratulations!')],
        'lines':   [(r'Distribuite a {P} {C}',       'Dealt to {1} {2}'),
                    (r'La puntata non vista \({A}\) è restituita a {P}', 'Uncalled bet ({1}) returned to {2}')],
        'positions': {'bottone': 'button', 'small blind': 'small blind', 'big blind': 'big blind',
                      'piccolo buio': 'small blind', 'grande buio': 'big blind'},
        'results': [(r'ha foldato prima del Flop(?: \(non ha puntato\))?', 'folded before Flop'),
                    (r'ha foldato sul (Flop|Turn|River)', 'folded on the {1}'),
                    (r'ha raccolto \({A}\)',         'collected ({1})'),
                    (r'non ha mostrato le carte {C}', 'mucked {1}')],
        'showed': r'ha mostrato', 'won': r'e ha vinto \({A}\) con', 'lost': r'e ha perso con',
    },
    'de': {
        'seat': r'Platz', 'chips': r'(?:in )?Chips',
        'sitout': r'setzt aus', 'late': r'nicht in der Hand',
        'table': r'Tisch', 'button': r'Platz #{N} ist der Dealer',
        'total': r'Pot gesamt', 'rake': r'Rake', 'board': r'Board',
        'allin': r'und ist All-in',
        'streets': {'ZUSAMMENFASSUNG' : 'SUMMARY',
                    'SHOWDOWN'        : 'SHOW DOWN'},
        'runs': {'ERSTES MAL': 'FIRST', 'ZWEITES MAL': 'SECOND'},
        'actions': [(r'setzt Ante: {A}',             'posts the ante {1}'),
                    (r'setzt Small Blind: {A}',      'posts small blind {1}'),
                    (r'setzt Big Blind: {A}',        'posts big blind {1}'),
                    (r'setzt Button-Blind {A}',      'posts button blind {1}'),
                    (r'passt {C}',                   'folds {1}'),
                    (r'passt',                       'folds'),
                    (r'checkt',                      'checks'),
                    (r'geht mit {A}',                'calls {1}'),
                    (r'setzt {A}',                   'bets {1}'),
                    (r'erhöht {A} auf {A}',          'raises {1} to {2}'),
                    (r'zeigt {C}',                   'shows {1}'),
                    (r'zeigt seine Karten nicht',    "doesn't show hand"),
                    (r'wirft Karten weg',            'mucks hand'),
                    (r'setzt aus',                   'is sitting out')],
        'events':  [(r'bekommt: {C}',                'Dealt to {name} {1}'),
                    (r'gewinnt {A} aus dem Pot',     'collected {1} from pot'),
                    (r'gewinnt {A} aus dem Haupt ?-?Pot', 'collected {1} from main pot'),
                    (r'gewinnt {A} aus dem Side ?-?Pot(-\d+)?', 'collected {1} from side pot{2}'),
                    (r'beendet das Turnier auf Platz {R}\.?', 'finished the tournament in {1} place'),
                    (r'hat das Turnier auf Platz {R}\.? beendet\.?', 'finished the tournament in {1} place'),
                    (r'hat das Turnier auf Platz {R}\.? beendet und erhält {A}\.?',
                                                     'finished the tournament in {1} place and received {2}.'),
                    (r'gewinnt das Turnier und erhält {A} - Herzlichen Glückwunsch!',
                                                     'wins the tournament and receives {1} - congratulations!'),
                    (r'gewinnt {A} für das Ausschalten von {P}\. Das eigene Bounty erhöht sich um {A} auf {A}',
                                                     'wins {1} for eliminating {2} and their own bounty increases by {3} to {4}'),
                    (r'hat für die Hand Cash-out gewählt und erhält {A} \| Cash-out-Gebühr {A}',
                                                     'cashed out the hand for {1} | Cash Out Fee {2}')],
        'lines':   [(r'Der nicht gecallte Einsatz \({A}\) ging zurück an {P}', 'Uncalled bet ({1}) returned to {2}'),
                    (r'Die Hand wurde zwei Mal gespielt', 'Hand was run twice')],
        'positions': {'Dealer': 'button', 'Small Blind': 'small blind', 'Big Blind': 'big blind', 'Button-Blind': 'button blind'},
        'results': [(r'passt vor dem Flop(?: \(hat nicht gesetzt\))?', 'folded before Flop'),
                    (r'passt auf: (Flop|Turn|River)', 'folded on the {1}'),
                    (r'gewinnt \({A}\)',             'collected ({1})'),
                    (r'wirft weg {C}',               'mucked {1}')],
        'showed': r'zeigt', 'won': r'und gewinnt \({A}\) mit', 'lost': r'und verliert mit',
        'cashout': [(r'\(per Cash-out\)\.?', '(cashed out).'),
                    (r'\(Pot nicht gutgeschrieben - Spieler hat Cash-out gewählt\)',
                                                     '(pot not awarded as player cashed out)')],
    },
}

# ---------------------------------------------------------------------------
# Headers
# ---------------------------------------------------------------------------

# (language, regex). HOME, ZOOM, SITE and HID are the parts; a part that is
# missing from a regex is never there in that language.
HEADERS = [
    # The M is sometimes left out when a hand is copied
    ('pt', r'M?ão(?P<HOME> de Home Game)? PokerStars(?P<ZOOM> Zoom)? #(?P<HID>\d+):'),
    ('pt', r'Mão #(?P<HID>\d+)(?P<ZOOM> ?Zoom)? da PokerStars:'),
    ('pt', r'PokerStars(?: Hand)? #(?P<HID>\d+):(?=\s+Torneio #)'),
    ('es', r'Mano (?:#|n\.º )(?P<HID>\d+) de (?P<ZOOM>Zoom de )?PokerStars:'),
    ('fr', r'Main PokerStars(?P<ZOOM> Zoom)? n° ?(?P<HID>\d+) ?:'),
    ('it', r'Mano (?P<SITE>PokerStars|Sisal|Snai)(?P<ZOOM> Zoom)? n° ?(?P<HID>\d+):'),
    ('de', r'PokerStars(?P<ZOOM> Zoom)? Hand Nr\. (?P<HID>\d+):'),
    # Until 2015 or so without 'Nr.'
    ('de', r'PokerStars(?P<ZOOM> Zoom)? Hand (?P<HID>\d+):'),
    # 2013 to 2016
    ('de', r'PokerStars(?P<ZOOM> Zoom)-Hand #(?P<HID>\d+):'),
]

# Any of them, for PokerStars.re_Identify (which needs no group names)
IDENTIFY = '|'.join(re.sub(r'\?P<[A-Z]+>', '?:', regex) for (language, regex) in HEADERS)

HEADER_WORDS = [(re.compile(regex), english) for (regex, english) in (
    (r'\b(?:Torneio|Torneo|Tournoi|Turnier)\s+(?:#|n\.º ?)(\d+)Zoom,', r'Zoom Tournament #\1,'),
    (r'\b(?:Torneio|Torneo|Tournoi|Turnier)\s+(?:#|n\.º ?)(\d+),',     r'Tournament #\1,'),
    (r'\bsin límite\b',                                                r'No Limit'),
    (r'\bRonda ([IVXLC\d]+), ',                                        r'Match Round \1, '),
    (r'\s+-?\s*(?:Match (Round [IVXLC\d]+), )(?:Nível|Nivel|Niveau|Livello|Level)\s+', r' - Match \1, Level '),
    (r'\s+-\s*(?:Nível|Nivel|Niveau|Livello|Level)\s+',                r' - Level '),
    (r'\[ID ADM: ',                                                    r'[ADM ID: '),
    # Dates are day first; PokerStars' own English layout is year first
    (r'\b(\d\d)[/.-](\d\d)[/.-](\d{4})(?= \d+:\d\d:\d\d)',             r'\3/\2/\1'),
    (r'\bMEZ\b',                                                       r'CET'),
    (r'\bMESZ\b',                                                      r'CEST'),
)]

re_Street   = re.compile(r'^\*\*\* (?P<STREET>[^*\[]+?) \*\*\*(?P<REST>.*)$')
re_Money    = re.compile(r'(?<![\w.,])(\d+(?:[.,]\d+)*)\s?([$€£])(?![\d.])|([$€£])\s(?=\d)')
re_Position = re.compile(r'^\((?P<POS>[^()\d]+)\)\s*')
KNOWN_STREETS = ('HOLE CARDS', 'FLOP', 'TURN', 'RIVER', 'SHOW DOWN', 'SUMMARY',
                 '3rd STREET', '4th STREET', '5th STREET', '6th STREET')


def money(text):
    """'9.50 €' and '$ 9.50' to '€9.50' and '$9.50'."""
    return re_Money.sub(lambda m: m.group(3) or m.group(2) + m.group(1), text)


def ordinal(number):
    n = int(number)
    if 10 <= n % 100 <= 20:
        return '%dth' % n
    return '%d%s' % (n, {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th'))


def expand(phrase):
    """The regex for a phrase. Spaces stand for any white space, as some lines
    have two, and the apostrophe is not always the plain one."""
    regex = re.sub(r'\{([ACPRN])\}', lambda m: PIECES[m.group(1)], phrase)
    return regex.replace(' ?', r'\s*').replace(' ', r'\s+').replace("'", "['\u2019]")


class Phrase:
    """One phrase of a language and its English text."""
    def __init__(self, phrase, english):
        self.regex   = re.compile('^' + expand(phrase) + '(?P<TAIL>\\s*\\([^\\d].*\\))?\\s*$')
        self.kinds   = re.findall(r'\{([ACPRN])\}|\((?!\?)(?<!\\\()', phrase)
        self.english = english

    def translate(self, text, name=''):
        """The English text, or None when this is another phrase."""
        m = self.regex.match(text)
        if not m:
            return None
        pieces = ['']
        for kind, piece in zip(self.kinds, m.groups()):
            if piece is None:   piece = ''
            elif kind == 'A':   piece = money(piece)
            elif kind == 'R':   piece = ordinal(piece)
            pieces.append(piece)
        # 'shows [..] (two pair)' keeps its description
        return self.english.format(*pieces, name=name) + (m.group('TAIL') or '')


class Language:
    """The compiled phrases of one language."""
    def __init__(self, words):
        self.streets   = words['streets']
        self.runs      = words.get('runs', {})
        self.positions = words['positions']
        (self.actions, self.events, self.lines, self.results) = [
            [Phrase(*pair) for pair in words[key]] for key in ('actions', 'events', 'lines', 'results')]
        self.cashout   = [(re.compile(expand(regex)), english) for (regex, english) in words.get('cashout', [])]
        compiled = lambda regex: re.compile(expand(regex), re.UNICODE)
        self.re_Seat   = compiled(r'^%s (?P<SEAT>\d+) ?: (?P<REST>.+)$' % words['seat'])
        self.re_Chips  = compiled(r'^(?P<PNAME>.+) \({A} %s ?(?:, ?[^\d$€£()]*{A}[^()]*)?\)(?: ?(?P<NOTE>.+))?$' % words['chips'])
        self.re_NotIn  = compiled(r'^(?:(?P<SITOUT>%s)|%s)' % (words['sitout'], words['late']))
        self.re_Table  = compiled(r'^%s (?P<NAME>[^\[].*?) (?P<MAX>\d+)-max(?: (?P<PLAY>\([^)]*\)))?(?: %s)?$'
                                  % (words['table'], words['button']))
        self.re_Total  = compiled(r'^%s:? {A}(?P<POTS> .*?)? \| %s:? {A}(?P<REST>.*)$' % (words['total'], words['rake']))
        self.re_Board  = compiled(r'^(?P<RUN>%s)? ?%s:? {C}$' % ('|'.join(self.runs) or '(?!)', words['board']))
        self.re_AllIn  = compiled(r' %s\.?$' % words['allin'])
        self.re_Cap    = compiled(r' %s\.?$' % words.get('cap', '(?!)'))
        self.re_Shown  = compiled(r'^%s {C}(?P<REST>.*)$' % words['showed'])
        self.re_Won    = compiled(r'(,?) %s (?=\S)' % words['won'])
        self.re_Lost   = compiled(r'(,?) %s (?=\S)' % words['lost'])


# A file can start with a byte order mark
HEADERS   = [(language, re.compile('^[\\s\ufeff]*' + regex + r'\s*', re.UNICODE)) for (language, regex) in HEADERS]
LANGUAGES = dict((language, Language(words)) for (language, words) in LANGUAGES.items())


def translate(handText):
    """One hand in English, or handText itself when it is not a translated hand."""
    lines = handText.split('\n')
    for i, line in enumerate(lines[:3]):    # a line with the number of the hand can come first
        for (language, regex) in HEADERS:
            m = regex.match(line)
            if m:
                hand = Translation(LANGUAGES[language])
                return '\n'.join([hand.header(m, line)] + [hand.line(l.strip()) for l in lines[i+1:]])
    return handText


class Translation:
    """The translation of one hand, which has to remember who sits where."""
    def __init__(self, language):
        self.language = language
        self.seats    = {}
        self.names    = []
        self.summary  = False

    def header(self, m, line):
        parts = m.groupdict()
        head = parts.get('SITE') or 'PokerStars'
        if parts.get('HOME'): head += ' Home Game'
        if parts.get('ZOOM'): head += ' Zoom'
        rest = money(line[m.end():].strip())
        for (regex, english) in HEADER_WORDS:
            rest = regex.sub(english, rest)
        return '%s Hand #%s: %s' % (head, parts['HID'], rest)

    def line(self, line):
        if not line:
            return line
        lang = self.language
        m = re_Street.match(line)
        if m:
            return self.street(line, m)
        m = lang.re_Seat.match(line)
        if m:
            if self.summary:
                return self.result(line, m.group('SEAT'), m.group('REST'))
            return self.seat(line, m.group('SEAT'), m.group('REST'))
        m = lang.re_Board.match(line)
        if m:
            run = lang.runs.get(m.group('RUN'))
            return '%sBoard %s' % (run + ' ' if run else '', m.group(2))
        if self.summary:
            m = lang.re_Total.match(line)
            if m:
                return self.total(m)
        else:
            m = lang.re_Table.match(line)
            if m:
                return self.table(m)
            english = self.player(line)
            if english:
                return english
        for phrase in lang.lines:
            english = phrase.translate(line)
            if english:
                return english
        return line

    def street(self, line, m):
        street, run = m.group('STREET'), ''
        for (phrase, english) in self.language.runs.items():
            if street.startswith(phrase + ' '):
                street, run = street[len(phrase)+1:], english + ' '
        street = self.language.streets.get(street, street)
        if street not in KNOWN_STREETS:
            raise UnknownPhrase(line)
        if street == 'SUMMARY':
            self.summary = True
        return '*** %s%s ***%s' % (run, street, m.group('REST'))

    def table(self, m):
        name = m.group('NAME')
        if name[0] in '\'"' and name[-1] == name[0]:
            name = name[1:-1]
        english = "Table '%s' %s-max " % (name, m.group('MAX'))
        if m.group('PLAY'):
            english += '(Play Money) '
        button = m.group(4)
        if button:
            english += 'Seat #%s is the button' % button
        return english

    def seat(self, line, seat, rest):
        m = self.language.re_Chips.match(rest)
        if not m:
            raise UnknownPhrase(line)
        name = m.group('PNAME')
        self.seats[seat] = name
        self.names = sorted(set(self.names + [name]), key=len, reverse=True)
        english = 'Seat %s: %s (%s in chips' % (seat, name, money(m.group(2)))
        if m.group(3):
            english += ', %s bounty' % money(m.group(3))
        english += ')'
        if m.group('NOTE'):
            note = self.language.re_NotIn.match(m.group('NOTE'))
            if not note:
                raise UnknownPhrase(line)
            english += ' is sitting out' if note.group('SITOUT') else ' out of hand'
        return english

    def player(self, line):
        """A line that starts with a player's name, or None. Longest names first,
        as one name can be the start of another."""
        unknown = False
        for name in self.names:
            if not line.startswith(name):
                continue
            rest = line[len(name):]
            m = re.match(r'\s?:\s*(?P<ACTION>.*)$', rest)
            if m:
                action, end = m.group('ACTION'), ''
                cap = self.language.re_Cap.search(action)
                if self.language.re_AllIn.search(action):
                    action, end = self.language.re_AllIn.sub('', action), ' and is all-in'
                elif cap:
                    action, end = action[:cap.start()], ' and has reached the %s cap' % money(cap.group(1))
                action = action.rstrip(' .')
                for phrase in self.language.actions:
                    english = phrase.translate(action)
                    if english:
                        return '%s: %s%s' % (name, english, end)
                unknown = True
            elif rest[:1].isspace():
                for phrase in self.language.events:
                    english = phrase.translate(rest.strip(), name)
                    if english:
                        return english if english.startswith('Dealt to ') else '%s %s' % (name, english)
                # 'cashed out the hand for 5 | Cash Out Fee 1' in a wording not seen yet
                unknown = '|' in rest and '"' not in rest
        if unknown:
            raise UnknownPhrase(line)
        return None

    def total(self, m):
        """'Total pot 30 Main pot 20. Side pot 10. | Rake 0'"""
        english = 'Total pot %s' % money(m.group(1))
        pots = re.findall(r'(?:\s|^)(%s)\.?(?=\s|$)' % AMOUNT, m.group('POTS') or '')
        for i, pot in enumerate(pots):
            if i == 0:           name = 'Main pot'
            elif len(pots) == 2: name = 'Side pot'
            else:                name = 'Side pot-%d' % i
            english += ' %s %s.' % (name, money(pot))
        return '%s | Rake %s%s' % (english, money(m.group(3)), m.group('REST'))

    def result(self, line, seat, rest):
        """What a player did, in the summary."""
        name = self.seats.get(seat)
        if name is None or not (rest + ' ').startswith(name + ' '):
            raise UnknownPhrase(line)
        rest = rest[len(name):].strip()
        english = 'Seat %s: %s' % (seat, name)
        while True:
            m = re_Position.match(rest)
            if not m or m.group('POS') not in self.language.positions:
                break
            english += ' (%s)' % self.language.positions[m.group('POS')]
            rest = rest[m.end():]
        if not rest:
            return english
        m = self.language.re_Shown.match(rest)
        if m:
            shown = self.language.re_Won.sub(lambda w: '%s and won (%s) with ' % (w.group(1), money(w.group(2))), m.group('REST'))
            shown = self.language.re_Lost.sub(r'\1 and lost with ', shown)
            if shown.strip() and ' and won ' not in shown and ' and lost ' not in shown:
                raise UnknownPhrase(line)
            for (regex, note) in self.language.cashout:
                shown = regex.sub(note, shown)
            return '%s showed %s%s' % (english, m.group(1), shown)
        for phrase in self.language.results:
            result = phrase.translate(rest)
            if result:
                return '%s %s' % (english, result)
        raise UnknownPhrase(line)
