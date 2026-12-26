#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""PartyPoker: chat that looks like an action, "fish bets", on a line of its own."""

from decimal import Decimal

import Configuration
import PartyPokerToFpdb

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0

HAND = u"""***** Hand History for Game 12750000001 *****
$2 USD NL Texas Hold'em - Monday, March 11, 11:29:19 EDT 2013
Table Anytown (Real Money)
Seat 2 is the button
Total number of players : 3/6 
Seat 4: Player4 ( $0.53 USD )
Seat 5: Hero ( $3.18 USD )
Seat 2: Player2 ( $2.10 USD )
Player4 posts small blind [$0.01 USD].
Hero posts big blind [$0.02 USD].
** Dealing down cards **
Dealt to Hero [  6c Kc ]
Player2 folds
Player4 calls [$0.01 USD]
Hero checks
** Dealing Flop ** [ 7d, 3s, 3c ]
Player4 bets [$0.03 USD]
Hero folds
Player4 does not show cards.
Player4 wins $0.07 USD
"""


def read(text):
    hhc = PartyPokerToFpdb.PartyPoker(config, in_path='x.txt', autostart=False, sitename='PartyPoker')
    hhc.setFileType('', 'utf8')
    return hhc.processHand(text)


def told(hand):
    return (hand.actions, hand.totalpot, hand.rake, hand.collectees, hand.stacks)


def refused(text):
    try:
        read(text)
    except Exception:
        return True
    return False


def test_chat_that_bets():
    plain = told(read(HAND))
    assert plain[1:3] == (Decimal('0.04'), Decimal('0'))
    assert told(read(HAND + 'Fish bets\nfish raises\n')) == plain


def test_anything_that_could_be_an_action_is_still_refused():
    assert refused(HAND + 'Fish bets [$0.03 USD]\n')
    assert refused(HAND + 'Fish folds\n')
    assert refused(HAND + 'Hero bets\n')
