#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""PokerStars hands in other languages: headers, lines, and lines not in the lists.

The full hands are in regression-test-files/{cash,tour}/Stars/Flop, with the
language in the file name.

Run with:  python -m pytest test_PokerStarsTranslate.py
"""

from __future__ import unicode_literals

import PokerStarsToFpdb
import PokerStarsTranslate
from PokerStarsTranslate import UnknownPhrase, translate

HEADERS = (
    ("Mão PokerStars #200000020000: Torneio #3900000101, $ 1.00+$ 0.10 USD Hold'em No Limit - Nível XVIII (1200/2400) - 2024/03/29 15:33:47 ET",
     "PokerStars Hand #200000020000: Tournament #3900000101, $1.00+$0.10 USD Hold'em No Limit - Level XVIII (1200/2400) - 2024/03/29 15:33:47 ET"),
    ("ão PokerStars Zoom #200000020002:  Hold'em No Limit ($ 0.01/$ 0.02) - 2024/04/25 17:42:27 ET",
     "PokerStars Zoom Hand #200000020002: Hold'em No Limit ($0.01/$0.02) - 2024/04/25 17:42:27 ET"),
    ("Mão #200000020003 da PokerStars: Torneio #3900000104Zoom, €1.80+€0.20 EUR Hold'em No Limit - Nível XXXII (12500/25000) - 2024/04/27 1:25:34 WET [2024/04/26 20:25:34 ET]",
     "PokerStars Hand #200000020003: Zoom Tournament #3900000104, €1.80+€0.20 EUR Hold'em No Limit - Level XXXII (12500/25000) - 2024/04/27 1:25:34 WET [2024/04/26 20:25:34 ET]"),
    ("Mão de Home Game PokerStars #200000020005: {PS Pro: Clube} Torneio #3900000106, Freeroll  Hold'em No Limit - Nível I (50/100) - 2024/01/15 17:00:43 ET",
     "PokerStars Home Game Hand #200000020005: {PS Pro: Clube} Tournament #3900000106, Freeroll  Hold'em No Limit - Level I (50/100) - 2024/01/15 17:00:43 ET"),
    # convert/hand.php on the site puts 'Hand' into a header without it
    ("PokerStars Hand #200000020005: Torneio #3900000106, $ 0.98+$ 0.12 USD Hold'em No Limit - Nível I (10/20) - 2024/01/15 17:00:43 ET",
     "PokerStars Hand #200000020005: Tournament #3900000106, $0.98+$0.12 USD Hold'em No Limit - Level I (10/20) - 2024/01/15 17:00:43 ET"),
    ("Mano n.º 200000020007 de PokerStars: Torneo n.º 3900000108, 45 €+45 €+10 € EUR Hold'em No Limit - Nivel VII (400/800) - 11-10-2024 22:15:40 CET [11-10-2024 16:15:40 ET]",
     "PokerStars Hand #200000020007: Tournament #3900000108, €45+€45+€10 EUR Hold'em No Limit - Level VII (400/800) - 2024/10/11 22:15:40 CET [2024/10/11 16:15:40 ET]"),
    ("Mano n.º 200000020009 de Zoom de PokerStars:  Hold'em No Limit (0.10 €/0.25 €) - 25-09-2024 19:22:24 CET [25-09-2024 13:22:24 ET]",
     "PokerStars Zoom Hand #200000020009: Hold'em No Limit (€0.10/€0.25) - 2024/09/25 19:22:24 CET [2024/09/25 13:22:24 ET]"),
    ("Mano #200000020010 de PokerStars: Torneo n.º3900000111, 17000+3000 Hold'em sin límite -Nivel  II (50/100) - 2025/05/21 13:08:43 PT [2025/05/21 16:08:43 ET]",
     "PokerStars Hand #200000020010: Tournament #3900000111, 17000+3000 Hold'em No Limit - Level II (50/100) - 2025/05/21 13:08:43 PT [2025/05/21 16:08:43 ET]"),
    ("Main PokerStars n°200000020012 : Tournoi #3900000113, 1.50 €+3.00 €+0.50 € EUR Hold'em No Limit - Niveau X (1000/2000) - 27/09/2025 21:27:18 CET [27/09/2025 15:27:18 ET]",
     "PokerStars Hand #200000020012: Tournament #3900000113, €1.50+€3.00+€0.50 EUR Hold'em No Limit - Level X (1000/2000) - 2025/09/27 21:27:18 CET [2025/09/27 15:27:18 ET]"),
    ("Mano Sisal n° 200000020014:  Torneo #3900000115, €60+€30+€10 EUR Hold'em No Limit - Livello XIV (500/1000) [ID ADM: M000000000000] - 27/06/2025 23:54:45 CET [27/06/2025 17:54:45 ET]",
     "Sisal Hand #200000020014: Tournament #3900000115, €60+€30+€10 EUR Hold'em No Limit - Level XIV (500/1000) [ADM ID: M000000000000] - 2025/06/27 23:54:45 CET [2025/06/27 17:54:45 ET]"),
    ("Mano Snai n° 261560077612: Torneo #4018414245, €1.80+€0.20 EUR Hold'em No Limit - Livello II (20/40) [ID ADM: M665F127D6607ECA] - 27/07/2026 11:53:51 UTC [27/07/2026 7:53:51 ET]",
     "Snai Hand #261560077612: Tournament #4018414245, €1.80+€0.20 EUR Hold'em No Limit - Level II (20/40) [ADM ID: M665F127D6607ECA] - 2026/07/27 11:53:51 UTC [2026/07/27 7:53:51 ET]"),
    ("PokerStars Zoom Hand Nr. 200000020016:  Hold'em No Limit ($0.01/$0.02) - 05.01.2024 4:00:22 MEZ [04.01.2024 22:00:22 ET]",
     "PokerStars Zoom Hand #200000020016: Hold'em No Limit ($0.01/$0.02) - 2024/01/05 4:00:22 CET [2024/01/04 22:00:22 ET]"),
    ("PokerStars Zoom-Hand #100000000017:  Hold'em No Limit ($0.01/$0.02) - 05.01.2015 4:00:22 MEZ [04.01.2015 22:00:22 ET]",
     "PokerStars Zoom Hand #100000000017: Hold'em No Limit ($0.01/$0.02) - 2015/01/05 4:00:22 CET [2015/01/04 22:00:22 ET]"),
)

HAND = """Mão PokerStars #1: Torneio #2, $ 1+$ 0.10 USD Hold'em No Limit - Nível I (10/20) - 2024/03/29 15:33:47 ET
Mesa '2 9' 6-max Lugar #1 é o botão
Lugar 1: Ana (1500 em fichas, Bounty de $ 0.50)
Lugar 2: Ana: desiste (1500 em fichas) está sit out
Ana: paga o small blind 10
%s
*** CARTAS DA MÃO ***
*** SUMÁRIO ***
%s"""

LINES = (
    ("Ana: aumenta 20 para 40 e está all-in", "Ana: raises 20 to 40 and is all-in"),
    ("Ana: aumenta $ 2.40 para $ 2.50 e atingiu o cap de $ 2.50", "Ana: raises $2.40 to $2.50 and has reached the $2.50 cap"),
    ("Ana: desiste [7s 7d]", "Ana: folds [7s 7d]"),
    # a player called 'Ana: desiste'
    ("Ana: desiste: iguala 20", "Ana: desiste: calls 20"),
    ("Ana: mostra [7s 7d] (trinca, Sete)", "Ana: shows [7s 7d] (trinca, Sete)"),
    ("Aposta não-igualada ($ 0.12) voltou para Ana", "Uncalled bet ($0.12) returned to Ana"),
    ("Ana recebeu 39966 do secundário pote-2", "Ana collected 39966 from side pot-2"),
    ("Ana terminou o torneio em 22º lugar", "Ana finished the tournament in 22nd place"),
    ("Ana Acabou o torneio em 113º lugar e recebeu $ 1.70.", "Ana finished the tournament in 113th place and received $1.70."),
    ("Ana retirou a aposta da mão por $ 1.23 | Taxa de Retirar Aposta $ 0.02", "Ana cashed out the hand for $1.23 | Cash Out Fee $0.02"),
    ('Ana disse, "desiste $ 5 | nada"', 'Ana disse, "desiste $ 5 | nada"'),
)

SUMMARY = (
    ("Total pote 60 Principal pote 30. Secundário pote-1 20. Secundário pote-2 10. | comissão 0",
     "Total pot 60 Main pot 30. Side pot-1 20. Side pot-2 10. | Rake 0"),
    ("Mesa [2s Js 7h Qs 9h]", "Board [2s Js 7h Qs 9h]"),
    ("Lugar 1: Ana (Botão) (small blind) desistiu antes Flop (não apostou)", "Seat 1: Ana (button) (small blind) folded before Flop"),
    ("Lugar 1: Ana mostrou [7s 7d] e ganhou ($ 4.80) com trinca, Sete", "Seat 1: Ana showed [7s 7d] and won ($4.80) with trinca, Sete"),
    ("Lugar 1: Ana mostrou [7s 7d] e perdeu com trinca, Sete", "Seat 1: Ana showed [7s 7d] and lost with trinca, Sete"),
    ("Lugar 1: Ana escondeu as cartas [Qc 7c]", "Seat 1: Ana mucked [Qc 7c]"),
)


def raises(text):
    try:
        translate(text)
    except UnknownPhrase:
        return True
    return False


def test_headers():
    for (header, english) in HEADERS:
        assert len(PokerStarsToFpdb.PokerStars.re_Identify.findall(header)) == 1, header
        assert translate(header) == english, translate(header)
        assert len(PokerStarsToFpdb.PokerStars.re_Identify.findall(english)) == 1, english


def test_english_is_not_touched():
    for hand in ("PokerStars Hand #1: Tournament #2, $1+$0.10 USD Hold'em No Limit - Level I (10/20) - 2024/03/29 15:33:47 ET\nMesa: folds ",
                 "PokerStars Zoom Hand #1:  Hold'em No Limit ($0.01/$0.02) - 2024/01/05 4:00:22 ET\nPlatz 1: passt"):
        assert translate(hand) is hand


def test_seats():
    english = translate(HAND % ('', '')).split('\n')
    assert english[1] == "Table '2 9' 6-max Seat #1 is the button"
    assert english[2] == "Seat 1: Ana (1500 in chips, $0.50 bounty)"
    assert english[3] == "Seat 2: Ana: desiste (1500 in chips) is sitting out"
    assert english[4] == "Ana: posts small blind 10"
    assert english[-3:] == ['*** HOLE CARDS ***', '*** SUMMARY ***', '']


def test_lines():
    for (line, english) in LINES:
        got = translate(HAND % (line, '')).split('\n')[5]
        assert got == english, got


def test_summary():
    for (line, english) in SUMMARY:
        got = translate(HAND % ('', line)).split('\n')[-1]
        assert got == english, got


def test_unknown_lines_are_errors():
    for line in ("Ana: des", "Ana: faz outra coisa 20", "*** OUTRA RUA *** [2s]", "Lugar 3: Bia (1500 moedas)",
                 "Ana saiu da mão por $ 5 | Taxa $ 0.10"):
        assert raises(HAND % (line, '')), line
    for line in ("Lugar 1: Ana fez outra coisa", "Lugar 1: Bia desistiu antes Flop", "Lugar 1: Ana mostrou [7s 7d] e outra coisa"):
        assert raises(HAND % ('', line)), line

OLD_GERMAN = u"""PokerStars Hand 100000000001: Turnier #200000001, $1.00+$0.10 USD Hold'em No Limit - Level I (10/20) - 06.09.2015 14:15:20 MEZ [06.09.2015 8:15:20 ET]
Tisch '200000001 5' 9-max Platz #1 ist der Dealer
Platz 1: Anna (3000 in Chips) setzt aus
Platz 2: Bert (1500 in Chips) 
Platz 3: Carl (3000 in Chips) 
Bert: setzt Small Blind: 10
Carl: setzt Big Blind: 20
*** HOLE CARDS ***
Carl  bekommt: [Kd Ad]
Anna: passt 
Bert: erhöht 1480 auf 1500 und ist All-in
Carl: geht mit 1480
*** FLOP *** [9s Kh Kc]
*** TURN *** [9s Kh Kc] [3s]
*** RIVER *** [9s Kh Kc 3s] [6d]
*** SHOWDOWN ***
Bert: zeigt [Tc Th] (Zwei Paare, Könige und Zehnen)
Carl: zeigt [Kd Ad] (Drilling, Könige)
Carl gewinnt 3000 aus dem  Pot
Bert hat das Turnier auf Platz 87 beendet
*** ZUSAMMENFASSUNG ***
Pot gesamt: 3000 | Rake: 0 
Board: [9s Kh Kc 3s 6d]
Platz 1: Anna (Dealer) passt vor dem Flop (hat nicht gesetzt)
Platz 2: Bert (Small Blind) zeigt [Tc Th] und verliert mit Zwei Paare, Könige und Zehnen
Platz 3: Carl (Big Blind) zeigt [Kd Ad] und gewinnt (3000) mit Drilling, Könige"""


def test_german_until_2015():
    """No 'Nr.' before the number, and 'in Chips'"""
    english = translate(OLD_GERMAN).split('\n')
    assert english[0] == ("PokerStars Hand #100000000001: Tournament #200000001, $1.00+$0.10 USD Hold'em No Limit - Level I (10/20)"
                          " - 2015/09/06 14:15:20 CET [2015/09/06 8:15:20 ET]")
    assert english[2] == 'Seat 1: Anna (3000 in chips) is sitting out' and english[3] == 'Seat 2: Bert (1500 in chips)'
    assert 'Bert: raises 1480 to 1500 and is all-in' in english
    assert 'Carl collected 3000 from pot' in english
    assert 'Bert finished the tournament in 87th place' in english
    assert 'Total pot 3000 | Rake 0' in english


def test_byte_order_mark():
    assert translate('\ufeff' + OLD_GERMAN) == translate(OLD_GERMAN)


PORTUGUESE_STUD = u"""Mão PokerStars #100000000002: Torneio #200000002, $ 2.94+$ 0.36 USD 7 Card Stud Hi/Lo Limit - Nível I (75/150) - 2022/11/01 10:10:10 BRT [2022/11/01 9:10:10 ET]
Mesa '200000002 3' 8-max
Lugar 2: Ana (2985 em fichas) 
Lugar 4: Bia (95 em fichas) 
Lugar 5: Caio (5380 em fichas) 
Ana: coloca ante 15
Bia: coloca ante 15
Caio: coloca ante 15
*** 3º STREET ***
Ana recebe [7s Th 6h]
Bia recebe [9d]
Caio recebe [4h]
Caio: Sobe 20
Ana: desiste 
Bia: aumenta 55 para 75
Caio: iguala 55
*** 4º STREET ***
Bia recebe [9d] [Qh]
Caio recebe [4h] [2c]
Bia: aposta 5 e está all-in
Caio: iguala 5
*** 5º STREET ***
Bia recebe [9d Qh] [Ts]
Caio recebe [4h 2c] [8s]
*** 6º STREET ***
Bia recebe [9d Qh Ts] [3s]
Caio recebe [4h 2c 8s] [Kc]
*** RIVER ***
*** SHOW DOWN ***
Bia: mostra [3d Td 9d Qh Ts 3s Jd] (HI: dois pares, Dez e Três)
Caio: mostra [Kd 8c 4h 2c 8s Kc Kh] (HI: full house, Rei cheio de Oito)
Caio recebeu 205 do pote
Sem mão low
Bia terminou o torneio
*** SUMÁRIO ***
Total pote 205 | comissão 0 
Lugar 2: Ana desistiu no 3º Street (não apostou)
Lugar 4: Bia mostrou [3d Td 9d Qh Ts 3s Jd] e perdeu com HI: dois pares, Dez e Três
Lugar 5: Caio mostrou [Kd 8c 4h 2c 8s Kc Kh] e ganhou (205) com HI: full house, Rei cheio de Oito"""


def test_portuguese_stud():
    """Stud has no button in the table line, a bring-in and streets with a number"""
    english = translate(PORTUGUESE_STUD).split('\n')
    assert english[1] == "Table '200000002 3' 8-max "
    assert [line for line in english if 'STREET' in line] == ['*** %s STREET ***' % n for n in ('3rd', '4th', '5th', '6th')]
    assert 'Caio: brings in for 20' in english and 'Bia: raises 55 to 75' in english
    assert 'Dealt to Caio [4h 2c] [8s]' in english
    assert [line for line in english if line.startswith('Seat 2: Ana folded on the 3rd Street')]


def test_untranslated_line_with_an_accent_is_a_parse_error():
    """Any other error would stop the rest of the file"""
    from Exceptions import FpdbParseError
    import Configuration, PokerStarsToFpdb
    hhc = PokerStarsToFpdb.PokerStars(Configuration.Config(file="HUD_config.test.xml"), autostart=False, sitename='PokerStars')
    try:
        hhc.processHand(PORTUGUESE_STUD.replace(u'3º STREET', u'9º STREET'))
    except FpdbParseError:
        return
    assert False
