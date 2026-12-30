# -*- coding: utf-8 -*-
"""What can the code of a parser fix do besides reading text? (Python 2.7)

A parser turns text into a hand. It has no business with files, other programs, the network,
the settings or the environment, and none with code it makes up while it runs. look.py
asks for what a fix adds of these; anything at all makes it one for Chaz.
"""
import ast
import collections
import re

# Modules a parser may start to use. Its own neighbours (other files in pyfpdb) are added by look.py
PLAIN = set('''re datetime time decimal decimal_wrapper logging math operator itertools functools collections copy string
    calendar pytz unicodedata HTMLParser htmlentitydefs BeautifulSoup xml.etree.ElementTree __future__ L10n'''.split())
FOR_TESTS = set('pytest py os sys codecs glob json unittest tempfile shutil StringIO io'.split())
# Neighbours that reach the database, the settings or the network
NOT_PLAIN = set('Database SQL Configuration Importer ImapFetcher Options interlocks'.split())
CALLS = set('''eval exec execfile compile open file input raw_input reload __import__ getattr setattr delattr globals locals
    vars __builtins__ __builtin__'''.split())
# Modules that reach further. HandHistoryConverter hands some of them on to every parser, so no import is needed
REACH = set('os sys codecs subprocess socket urllib urllib2 httplib shutil ctypes pickle cPickle marshal imp importlib'.split())
ATTRIBUTES = set('''environ getenv system popen spawn fork kill unlink rename rmtree walk listdir modules
    get_db_parameters get_import_parameters get_supported_sites supported_databases db_pass db_password db_user db_server
    get_connection get_cursor cursor execute commit connection urlopen urlretrieve socket b64decode decompress
    FileHandler func_globals'''.split()) | REACH
IN_TESTS = (CALLS - set('eval exec execfile compile input raw_input __builtins__ __builtin__'.split())
            | set('os sys codecs shutil unlink rmtree walk listdir'.split()))
FINE = set('''__init__ __name__ __class__ __dict__ __doc__ __file__ __str__ __repr__ __unicode__ __eq__ __ne__ __hash__
    __len__ __iter__ __contains__ __getitem__ __main__ __all__'''.split())
# A key or token, by its known beginnings, or a long run of letters and digits as in no card room's format
SECRET = re.compile(r'''\b(?:[sr]k|whsec|pk)_(?:live|test)?_?\w{8,}|\bAKIA[0-9A-Z]{12,}|\bgh[pousr]_\w{16,}|\bph[cx]_\w{16,}
    |-----BEGIN|\bxox[abp]-\w+|\beyJ[\w-]{16,}''', re.X)
URL = re.compile(r'(?:https?|ftp)://[^\s"\'<>]+')
HIDDEN_NAME = re.compile(r'__\w+__')


def powers(source, neighbours=(), test=False):
    """Counter of what the code uses that a parser shouldn't need."""
    found = collections.Counter()
    modules = PLAIN | (set(neighbours) - NOT_PLAIN) | (FOR_TESTS | NOT_PLAIN if test else set())
    tree = ast.parse(source)
    # getattr(hand, 'noSummary', False) is a plain question; with a name made up on the way it can be anything
    plain = set(id(n.func) for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == 'getattr'
                and len(n.args) > 1 and isinstance(n.args[1], ast.Str) and re.match(r'(?!__)\w+$', n.args[1].s)
                and n.args[1].s not in CALLS | ATTRIBUTES)
    allowed = FINE | (IN_TESTS if test else set())
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found.update('import ' + a.name for a in node.names if a.name not in modules)
        elif isinstance(node, ast.ImportFrom):
            if node.level or node.module not in modules:
                found['import %s' % node.module] += 1
            found.update('import ' + a.name for a in node.names if a.name in (CALLS | ATTRIBUTES) - allowed)
        elif isinstance(node, ast.Exec):
            found['exec'] += 1
        elif isinstance(node, ast.Name):
            if id(node) not in plain and node.id not in allowed and (node.id in CALLS | REACH or node.id.startswith('__')):
                found[node.id] += 1
        elif isinstance(node, ast.Attribute):
            if node.attr not in allowed and (node.attr in (CALLS | ATTRIBUTES) - set(['compile']) or node.attr.startswith('__')):
                found['.' + node.attr] += 1
        elif isinstance(node, ast.Str) and set(HIDDEN_NAME.findall(node.s)) - FINE:
            found['__names__ in a text'] += 1
    return found


def added(old, new, neighbours=(), test=False):
    """What `new` does that `old` (None for a new file) didn't, as a list of words."""
    try:
        now = powers(new, neighbours, test)
    except (SyntaxError, TypeError, ValueError) as e:
        return ['can not be read as Python: %s' % e.__class__.__name__]
    before = powers(old, neighbours, test) if old is not None else collections.Counter()
    return sorted((now - before).keys())


def looks_secret(old, new):
    """What a file gained that is no part of a hand: something like a key, or a web address."""
    out = []
    for what, pattern in (('something like a key or token', SECRET), ('a web address', URL)):
        if set(pattern.findall(new)) - set(pattern.findall(old or '')):
            out.append(what)
    return out
