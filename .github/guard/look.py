# -*- coding: utf-8 -*-
"""May this pull request go live without the owner looking at it?

    python3 look.py collect BASE TREE OUT    writes the changed files to OUT, in the folders old and new
    python2.7 look.py judge OUT              prints what is unusual about them; exits 3 if anything is

Used by .github/workflows/parser-guard.yml, always in the version of the live branch, so a pull
request can't change it. Nothing of the pull request is run or imported: its files are only read.

Usual is a change to site parsers and test files, with code that only reads text.
"""
from __future__ import print_function
import json
import os
import re
import subprocess
import sys

SAFE_FILES = re.compile(r'^pyfpdb/(\w+ToFpdb\.py|(?!Tourney|Sitename)\w+Summary\.py|regression-test-files/.+\.(txt|xml|html?|eml|xlsx?)|test_\w+\.py)$')
PARSER = re.compile(r'^pyfpdb/(\w+ToFpdb|\w+Summary)\.py$')


def git(*args):
    return subprocess.check_output(('git',) + args)


def collect(base, tree, out):
    """Each changed file gets a number; index.json says which name and kind it has."""
    os.makedirs(os.path.join(out, 'old'))
    os.makedirs(os.path.join(out, 'new'))
    parts, files = git('diff-tree', '-r', '-z', '--no-renames', base, tree).split(b'\0'), []
    for i in range(0, len(parts) - 1, 2):
        was, now, old, new, what = parts[i][1:].decode('ascii').split(' ')
        n = len(files)
        files.append({'name': parts[i + 1].decode('utf-8', 'replace'), 'was': was, 'now': now})
        for side, mode, blob in (('old', was, old), ('new', now, new)):
            if mode in ('100644', '100755'):
                with open(os.path.join(out, side, str(n)), 'wb') as f:
                    f.write(git('cat-file', 'blob', blob))
    # What the live parsers import from this folder already; anything else there is new to a parser
    have = set(n.decode('utf-8', 'replace') for n in git('ls-tree', '-r', '-z', '--name-only', base, 'pyfpdb/').split(b'\0'))
    used = set()
    for name in have:
        if PARSER.match(name):
            used.add(name[7:-3])
            for a, b in re.findall(r'^[ \t]*(?:from[ \t]+(\w+)[ \t]+import|import[ \t]+(\w+))', git('show', base + ':' + name).decode('utf-8', 'replace'), re.M):
                used.add(a or b)
    used = [n for n in used if 'pyfpdb/%s.py' % n in have and not n.startswith('test_')]
    used += [f['name'][7:-3] for f in files if PARSER.match(f['name']) and f['name'] not in have]
    with open(os.path.join(out, 'index.json'), 'w') as f:
        json.dump({'files': files, 'neighbours': sorted(used)}, f)


def judge(out):
    import code_check
    with open(os.path.join(out, 'index.json')) as f:
        index = json.load(f)
    unusual = []

    def read(side, n):
        path = os.path.join(out, side, str(n))
        if not os.path.exists(path):
            return None
        with open(path, 'rb') as x:
            return x.read()
    for n, f in enumerate(index['files']):
        found, old, new = [], read('old', n), read('new', n)
        if not SAFE_FILES.match(f['name']):
            found.append('not a site parser or a test file')
        if f['now'] == '000000':
            found.append('deleted')
        elif f['now'] not in ('100644', f['was']) or new is None:
            found.append('a link, a program or another repository instead of a plain file')
        else:
            found += code_check.looks_secret(old, new)
            if f['name'].endswith('.py'):
                found += code_check.added(old, new, index['neighbours'], os.path.basename(f['name']).startswith('test_'))
        # repr: a file name can't write lines of its own into the log
        unusual += ['%s: %s' % (json.dumps(f['name']), w) for w in found]
    print('%d files changed' % len(index['files']))
    print('\n'.join('UNUSUAL  ' + u for u in unusual) or 'Only site parsers and test files, and they only read text.')
    return 3 if unusual else 0


if __name__ == '__main__':
    if sys.argv[1] == 'collect':
        collect(*sys.argv[2:5])
    else:
        sys.exit(judge(sys.argv[2]))
