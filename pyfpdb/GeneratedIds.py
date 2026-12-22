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

"""Numbers for hands and tournaments whose text has none.

Only for the public converter, which keeps its hands in an account of its own
(publicDB): there a made-up number can't end up in a player's results. Every
other import refuses these hands, as it always has.

The number comes from the text, so pasting the same hand again gives the same
number (the hand is then found as a duplicate, and opened), and a different hand
gets a different one. 16 digits starting with 8: no site we read uses those, and
JavaScript and BIGINT columns hold them exactly.
"""

import hashlib

def allowed(config):
    imp = getattr(config, 'imp', None)
    return getattr(imp, 'publicDB', False) == True

def number(*parts):
    text = u'\n'.join([unicode(p) for p in parts]).encode('utf-8')
    return str(8 * 10**15 + int(hashlib.sha1(text).hexdigest(), 16) % 10**15)
