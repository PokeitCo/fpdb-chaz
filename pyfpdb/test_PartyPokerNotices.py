#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""PartyPoker's 2012 client wrote notices before an action without a new line between them."""

from decimal import Decimal

import Configuration
import PartyPokerToFpdb
from Exceptions import FpdbParseError

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0

HAND = u"""***** Hand History for Game 12080000001 *****
NL Texas Hold'em $530 USD Buy-in Trny: 73000001 Level: 1  Blinds(10/20) - Sunday,September 09, 14:06:05 EDT 2012
Table $100,000 Gtd High Roller (2700001) Table #3 ( Real Money )
Seat 1 is the button
Total number of players : 3/10
seat 1: Hero ( 4,960  )
seat 2: Player2 ( 4,930  )
seat 3: Player3 ( 5,060  )
Trny: 73000001 Level: 1
Blinds(10/20)** Dealing down cards **
Dealt to Hero [ 3d, 3h ]
Hero raises [ 40  ]
Player2 folds
Player3 calls [ 20  ]
** Dealing Flop ** [ 5c, 2h, 6c ]
Player3 checks
Hero bets [ 60  ]
Player3 folds
Hero does not show cards.Hero wins 150  chips
"""

BANK = u'Your time bank will be activated in 6 secs. If you do not want it to be used, please act now.'


def read(text):
    hhc = PartyPokerToFpdb.PartyPoker(config, in_path='x.txt', autostart=False, sitename='PartyPoker')
    hhc.setFileType('', 'utf8')
    return hhc.processHand(text)


def told(hand):
    return (hand.actions, hand.totalpot, hand.rake, hand.collectees, hand.stacks)


def test_a_notice_before_an_action():
    plain = told(read(HAND))
    assert plain[1:3] == (Decimal('90'), Decimal('0'))
    for (action, notices) in (
            ('Player3 calls', 'Player3 will be using his time bank for this hand.'),
            ('Hero raises', BANK),
            ('Hero raises', BANK + 'Hero will be using his time bank for this hand.'),
            ('Player3 checks', 'Player3 will be using their time bank for this hand.Currently you do not have any '
                               'time left in your Time Bank and your hand has been folded.'),
            ('Player2 folds', 'Player2 could not respond in time.(disconnected)'),
            ('Player2 folds', 'Player2 did not respond in time'),
            ('Player2 folds', 'There will be a break in 5 minute(s)')):
        assert HAND.count(action) == 1
        assert told(read(HAND.replace(action, notices + action))) == plain, notices


def test_an_unknown_player_or_text_is_still_refused():
    for name in ('Player9', 'Player2 will be using his time bank for this hand.Player9', 'Something else.Player2',
                 'Player9 did not respond in timePlayer2',
                 'Hero checksPlayer3 will be using his time bank for this hand.Player2'):
        try:
            read(HAND.replace('Player2 folds', name + ' folds'))
        except FpdbParseError:
            continue
        assert False, name


def test_a_notice_between_the_two_lines_of_the_header():
    plain = told(read(HAND))
    for notice in ('Please start the game play or in 3 minutes the table will close.',
                   'The high card is the Seven of diamonds. Player2 wins the button.'):
        noticed = HAND.replace(' *****\n', ' *****\n' + notice + '\n', 1)
        assert noticed != HAND and told(read(noticed)) == plain
