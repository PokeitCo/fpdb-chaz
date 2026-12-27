#!/usr/bin/env python
# -*- coding: utf-8 -*-
#
#This program is free software: you can redistribute it and/or modify
#it under the terms of the GNU Affero General Public License as published by
#the Free Software Foundation, version 3 of the License.
#
#This program is distributed in the hope that it will be useful,
#but WITHOUT ANY WARRANTY; without even the implied warranty of
#MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
#GNU General Public License for more details.
#
#You should have received a copy of the GNU Affero General Public License
#along with this program. If not, see <http://www.gnu.org/licenses/>.

"""Which sites and games the parsers read, found out by reading the regression files.

    python SiteCoverage.py [FILE]        writes JSON to FILE, or to the screen

A file being there proves nothing: some are there because they fail or are refused. So every
hand and every tournament summary is read, and only these count:

  a hand      that is read without an error and whose money adds up (points games, which have
              no betting, only have to be read)
  a summary   that is read without an error and has a tournament number and a player. A hand
              that says what a player won in the tournament counts as one too

Text exported by PokerTracker is left out: it says nothing about the site's own files.
What is missing here is not proof that a site or game can't be read, only that no
regression file shows it. To add something, add a regression file.

The JSON has site ids, site names, game names and counts, nothing from the hands themselves:

  {"sites": {"27": {"name": "GGPoker", "games": {"holdem": {"cash": 5, "tour": 66}}, "results": 1}},
   "families": {"holdem": "flop"}, "read": 2976, "not_counted": 210}
"""

import codecs
import json
import logging
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = os.path.join(HERE, 'regression-test-files')
HANDS = ('.txt', '.xml')
SUMMARIES = HANDS + ('.htm', '.html', '.eml', '.xls', '.xlsx')
FAMILIES = {'hold': 'flop', 'draw': 'draw', 'stud': 'stud'}


class NoDatabase(object):
    """Reading a summary uses the database only to empty a cache."""
    def resetBulkCache(self, *args):
        pass


def site_names():
    """{id: name} of every site the importer knows, from the statements that fill the Sites table."""
    with codecs.open(os.path.join(HERE, 'Database.py'), 'r', 'utf-8') as f:
        source = f.read()
    names = dict((int(i), n) for i, n in re.findall(r"INTO Sites \(id,name,code\) VALUES \('(\d+)', '([^']+)'", source))
    new = re.search(r'newSites = \((.*?\))\)', source, re.S)
    names.update((int(i), n) for i, n in re.findall(r"\((\d+), '([^']+)'", new.group(1)))
    return names


def adds_up(hand):
    """The money that went in is the money that was won, plus the rake."""
    if hand.pointsGame:
        return True
    won, rake = sum(hand.collectees.values()), hand.rake
    put_in = sum(hand.pot.committed.values()) + sum(hand.pot.common.values())
    return bool(won) and rake is not None and rake >= 0 and hand.totalpot == won + rake and put_in >= hand.totalpot


class Reader(object):
    def __init__(self):
        import Configuration
        import IdentifySite
        self.config = Configuration.Config(file='HUD_config.test.xml')
        self.names = site_names()
        self.config.set_site_ids([(name, i) for i, name in self.names.items()])
        self.ids = IdentifySite.IdentifySite(self.config)
        self.sites = {}
        self.read, self.not_counted = 0, 0

    def site(self, site_id):
        return self.sites.setdefault(int(site_id), {'name': self.names[int(site_id)], 'games': {}, 'results': 0})

    def count(self, good):
        if good:
            self.read += 1
        else:
            self.not_counted += 1
        return good

    def file(self, path):
        text, codec = self.ids.read_file(path)
        found = self.ids.idSite(path, text, codec) if text else None
        if not found or found.site.name == 'PokerTracker':
            return
        if found.ftype == 'summary':
            self.summaries(found.site, path, text)
        elif self.hands(found.site, path, text, codec):
            self.summaries(found.site, path, text)

    def hands(self, site, path, text, codec):
        """Reads the hands of a file. True if the file also has the tournament's result."""
        converter = getattr(__import__(site.hhc_fname), site.filter_name)(
            self.config, in_path=path, sitename=site.name, autostart=False)
        converter.setFileType('', codec)
        converter.setObs(text.replace(u'\r\n', u'\n'))
        tournament = False
        for hand_text in converter.allHandsAsList():
            try:
                hand = converter.processHand(hand_text)
                good = hand is not None and adds_up(hand)
            except Exception:                    # refused or cut off, on purpose or not
                good = False
            if self.count(good):
                kind = hand.gametype['type'] == 'tour' and 'tour' or 'cash'
                game = self.site(hand.siteId)['games'].setdefault(hand.gametype['category'], {'cash': 0, 'tour': 0})
                game[kind] += 1
                tournament = tournament or kind == 'tour'
                # partypoker says in the hand how a player finished
                if kind == 'tour' and [r for r in hand.tourneyResults.values() if r[1]]:
                    self.site(hand.siteId)['results'] += 1
        return tournament and converter.summaryInFile

    def summaries(self, site, path, text):
        """Reads the tournament results of a file, split as Importer.readFile() does."""
        cls = getattr(__import__(site.summary), site.summary)
        # Merge's stores each tournament while it reads the file. There is no database here
        cls = type(cls.__name__, (cls,), {'insertOrUpdate': lambda self, *args: None})
        if path.lower().endswith(('.xls', '.xlsx')):
            cls.hhtype = 'xls'
            parts = cls.summaries_from_excel(path, 'Tourney' if site.name == 'PokerStars' else 'tournament key')
        else:
            parts = [p for p in re.split(cls.getSplitRe(cls, text), text) if p]
            if len(parts) > 1 and len(parts[0]) <= 150:
                del parts[0]
            if len(parts) > 1 and len(parts[-1]) <= 100:
                parts.pop()
        for part in parts:
            try:
                summary = cls(db=NoDatabase(), config=self.config, siteName=site.name, summaryText=part,
                              in_path=path, header=parts[0])
                good = bool(summary.tourNo and summary.players)
            except Exception:
                good = False
            if self.count(good):
                self.site(summary.siteId)['results'] += 1


def coverage(folder=FILES):
    """What the files in folder show, as described at the top."""
    import Card
    here = os.getcwd()
    os.chdir(HERE)
    try:
        reader = Reader()
        logging.disable(logging.CRITICAL)
        for kind, endings in (('cash', HANDS), ('tour', HANDS), ('summaries', SUMMARIES)):
            for root, dirs, names in os.walk(os.path.join(folder, kind)):
                dirs.sort()
                for name in sorted(names):
                    if name.lower().endswith(endings):
                        try:
                            reader.file(os.path.join(root, name))
                        except Exception as e:
                            reader.not_counted += 1
                            sys.stderr.write('%s: %s\n' % (os.path.relpath(os.path.join(root, name), folder), e.__class__.__name__))
    finally:
        logging.disable(logging.NOTSET)
        os.chdir(here)
    seen = set(g for s in reader.sites.values() for g in s['games'])
    points = ('taiwanese', 'ofc_prog', 'ofc_pr27', 'ofc_pine', 'ofc_p27')
    return {'sites': dict((str(i), s) for i, s in reader.sites.items()),
            'families': dict((g, 'points' if g in points else FAMILIES[Card.games[g][0]]) for g in seen),
            'read': reader.read, 'not_counted': reader.not_counted}


def main(argv):
    # Some parsers print while they read
    screen, sys.stdout = sys.stdout, open(os.devnull, 'w')
    try:
        text = json.dumps(coverage(), indent=1, sort_keys=True, separators=(',', ': ')) + '\n'
    finally:
        sys.stdout = screen
    if argv:
        with open(argv[0], 'w') as f:
            f.write(text)
    else:
        sys.stdout.write(text)


if __name__ == '__main__':
    main(sys.argv[1:])
