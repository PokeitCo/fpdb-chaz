#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""iPoker tournament hands whose client leaves the uncalled bet out of the win, or has it in there."""

from decimal import Decimal

import Configuration
import iPokerToFpdb

config = Configuration.Config(file="HUD_config.test.xml")
config.get_site_id = lambda name: 0

HEADER = u"""<?xml version="1.0" encoding="utf-8"?>
<session sessioncode="4100000000">
 <general>
  <client_version>17.3.3.8</client_version>
  <uncalled_bet_enabled>false</uncalled_bet_enabled>
  <mode>real</mode>
  <gametype>Holdem NL</gametype>
  <tablename>Twister \u20ac20 SNG, 510000001</tablename>
  <tournamentcurrency>EUR</tournamentcurrency>
  <duration>00:02:26</duration>
  <gamecount>8</gamecount>
  <startdate>2017/06/05 11:31:56</startdate>
  <currency>EUR</currency>
  <nickname>Hero</nickname>
  <tournamentcode>510000001</tournamentcode>
  <tournamentname>Twister \u20ac20 SNG</tournamentname>
  <place>2</place>
  <buyin>\u20ac0.00 + \u20ac1.40 + \u20ac18.60</buyin>
  <totalbuyin>\u20ac20.00</totalbuyin>
  <win>0</win>
 </general>
"""
HAND = u""" <game gamecode="3900000001">
  <general>
   <startdate>2017/06/05 11:31:56</startdate>
   <players>
    <player seat="3" dealer="1" win="0.00" name="Hero" bet="40.00" reg_code="4100000000" rebuy="0" addon="0" chips="500.00"/>
    <player seat="6" dealer="0" win="0.00" name="Player6" bet="10.00" reg_code="" rebuy="0" addon="0" chips="500.00"/>
    <player seat="10" dealer="0" win="%s" name="Player10" bet="240.00" reg_code="" rebuy="0" addon="0" chips="500.00"/>
   </players>
  </general>
  <round no="0">
   <action no="1" cards="" player="Player6" type="1" sum="10.00"/>
   <action no="2" cards="" player="Player10" type="2" sum="20.00"/>
  </round>
  <round no="1">
   <cards player="Hero" type="Pocket">HK SQ</cards>
   <action no="3" cards="" player="Hero" type="23" sum="40.00"/>
   <cards player="Player6" type="Pocket">X X</cards>
   <action no="4" cards="" player="Player6" type="0" sum="0.00"/>
   <cards player="Player10" type="Pocket">X X</cards>
   <action no="5" cards="" player="Player10" type="23" sum="220.00"/>
   <action no="6" cards="" player="Hero" type="0" sum="0.00"/>
  </round>
 </game>
"""


def read(win):
    hhc = iPokerToFpdb.iPoker(config, in_path='x.xml', autostart=False, sitename='iPoker')
    hhc.setFileType('', 'utf8')
    hhc.whole_file = HEADER + HAND % win
    return hhc.processHand(hhc.whole_file)


def test_uncalled_bet_left_out_or_in_the_win():
    for win in ('90.00', '270.00'):
        hand = read(win)
        assert (hand.totalpot, hand.rake, hand.collectees) == (Decimal('90'), Decimal('0'), {'Player10': Decimal('90')})
