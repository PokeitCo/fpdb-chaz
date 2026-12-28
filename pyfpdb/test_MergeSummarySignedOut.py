#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""CarbonPoker's tournament page, saved while signed out: the form to sign in comes before the results. Made up."""

import Configuration
from Exceptions import FpdbParseError
from MergeSummary import MergeSummary

config = Configuration.Config(file="HUD_config.test.xml")


def row(name, value):
    return u'<tr>\n<th align="right" width="150">\n%s\n</th>\n<td>%s\n\n</td>\n</tr>\n' % (name, value)


FORM = u'<table><tr>\n<td>Username</td>\n<td><input type="text" name="username" value="" /></td></tr></table>\n'
DETAILS = (u'<table>\n<tr>\n<th align="right" width="150">Game ID</th>\n<td>10000001-1</td>\n</tr>\n' + row('Name', u'$50 Sample Stud')
           + row('Status', u'Finished') + row('Game Type', u'Fixed Limit Seven Card Stud') + row('Total Prizepool', u'60.00')
           + row('Buy In', u'20.00') + row('Entry Fee', u'2.00') + row('Bounty', u'0.00') + row('Addons', u'0') + row('Rebuys', u'0')
           + row('Start Time', u'Fri 3rd January 2014, 16:30:00') + u'</table>\n')
PLAYERS = (u'<table>\n<tr>\n<td>1</td>\n<td>Player1</td>\n<td>$42.00</td></tr>\n<tr>\n<td>2</td>\n<td>Player2</td>\n<td>$18.00</td></tr>\n'
           u'<tr>\n<td>3</td>\n<td>Player3</td>\n<td>$0.00</td></tr>\n</table>\n')
PAGE = u'<html><head><title>Online Poker Tournament Details - CarbonPoker</title></head><body>%s</body></html>'


class DB:
    def resetBulkCache(self, *args):
        pass


def read(body):
    return MergeSummary(db=DB(), config=config, siteName='Merge', summaryText=PAGE % body, in_path='x.html')


def check(s):
    assert (s.tourNo, s.gametype['category'], s.gametype['limitType']) == ('10000001', 'studhi', 'fl')
    assert (s.buyin, s.fee, s.prizepool, s.entries) == (2000, 200, 6000, 3)
    assert s.ranks == {'Player1': [1], 'Player2': [2], 'Player3': [3]}
    assert s.winnings == {'Player1': [4200], 'Player2': [1800], 'Player3': [0]}
    assert str(s.startTime) == '2014-01-03 21:30:00+00:00'


def test_signed_out():
    check(read(FORM + DETAILS + PLAYERS))


def test_signed_in():
    old = PLAYERS.replace(u'<tr>\n<td>', u'<tr><td align="center">\n').replace(u'</td></tr>', u'</td>\n</tr>')
    check(read(DETAILS + old))


def test_signed_in_with_these_rows_as_before():
    assert read(DETAILS + PLAYERS).entries == 0


def refused(body):
    try:
        read(body)
    except FpdbParseError:
        return True


def test_only_all_of_a_finished_tournament():
    assert refused(FORM + DETAILS.replace(u'Finished', u'Running') + PLAYERS)
    assert refused(FORM + DETAILS + PLAYERS.replace(u'$42.00', u'$41.00'))
    assert refused(FORM + DETAILS + PLAYERS.replace(u'$0.00', u''))
    assert refused(FORM + DETAILS + PLAYERS.replace(u'$', u''))
    assert refused(FORM + DETAILS + u'<table></table>')
    assert refused(FORM + DETAILS.replace(u'Start Time', u'Time') + PLAYERS)
    assert refused(FORM + DETAILS.replace(u'Buy In', u'Price') + PLAYERS)
    assert refused(FORM + DETAILS.replace(u'Seven', u'Five') + PLAYERS)
    for name in (u'Name', u'Bounty', u'Rebuys', u'Addons'):
        assert refused(FORM + DETAILS.replace(u'>\n%s\n<' % name, u'>\nSomething\n<') + PLAYERS)
    assert refused(FORM + DETAILS.replace(row('Rebuys', u'0'), row('Rebuys', u'5.00')) + PLAYERS)
    assert refused(FORM + DETAILS + PLAYERS.replace(u'<td>3</td>', u'<td>4</td>'))      # a row is missing
