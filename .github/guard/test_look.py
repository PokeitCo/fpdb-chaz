# -*- coding: utf-8 -*-
"""python3 .github/guard/test_look.py (needs git and python2.7). Made-up changes, on a made-up repository."""
import os
import shutil
import subprocess
import tempfile
import unittest

LOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'look.py')
PARSER = 'import re\nfrom HandHistoryConverter import *\nclass A(HandHistoryConverter):\n    def f(self, t):\n        return re.search("a", t)\n'


class Look(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.git('init', '-q')
        self.write('pyfpdb/AToFpdb.py', PARSER)
        self.write('pyfpdb/HandHistoryConverter.py', 'import os\n')
        self.write('pyfpdb/Tool.py', 'import os\n')
        self.write('pyfpdb/test_Old.py', 'import os\n')
        self.base = self.commit()

    def tearDown(self):
        shutil.rmtree(self.d)

    def git(self, *args):
        return subprocess.check_output(('git', '-C', self.d, '-c', 'user.name=x', '-c', 'user.email=x@example.com', '-c', 'commit.gpgsign=false') + args).decode().strip()

    def write(self, name, text):
        os.makedirs(os.path.dirname(os.path.join(self.d, name)), exist_ok=True)
        with open(os.path.join(self.d, name), 'w') as f:
            f.write(text)

    def commit(self):
        self.git('add', '-A')
        self.git('commit', '-qm', 'x')
        return self.git('rev-parse', 'HEAD')

    def look(self):
        head, out = self.commit(), os.path.join(self.d, '.git', 'out')
        shutil.rmtree(out, ignore_errors=True)
        subprocess.check_call(['python3', LOOK, 'collect', self.base, head, out], cwd=self.d)
        p = subprocess.Popen(['python2.7', '-B', LOOK, 'judge', out], stdout=subprocess.PIPE)
        said = p.communicate()[0].decode()
        self.assertIn(p.returncode, (0, 3))
        self.assertEqual(p.returncode == 3, 'UNUSUAL' in said)
        return said

    def usual(self):
        self.assertNotIn('UNUSUAL', self.look())

    def unusual(self, why):
        self.assertIn(why, self.look())

    def test_a_parser_fix(self):
        self.write('pyfpdb/AToFpdb.py', PARSER.replace('"a"', '"a|b"'))
        self.write('pyfpdb/test_A.py', 'import os, codecs\nimport AToFpdb\ncodecs.open(os.path.join("a", "b"))\n')
        self.write('pyfpdb/regression-test-files/cash/A/a b.txt', 'Hand #1\n')
        self.usual()

    def test_a_new_parser(self):
        self.write('pyfpdb/BToFpdb.py', PARSER + 'import AToFpdb\n')
        self.usual()

    def test_reach(self):
        for line in ('import os', 'import socket', 'x = open("a")', 'x = eval("1")', 'x = os.environ', 'import Tool', 'import test_Old',
                     'x = getattr(re, "a" + "b")', 'x = ().__class__.__bases__'):
            self.write('pyfpdb/AToFpdb.py', PARSER + line + '\n')
            self.unusual('AToFpdb.py')

    def test_other_files(self):
        for name in ('.github/workflows/x.yml', 'pyfpdb/Hand.py', 'pyfpdb/re.py', 'pyfpdb/AToFpdb.pyc', 'pyfpdb/regression-test-files/a.py', 'x\nUSUAL.txt'):
            self.write(name, 'a: 1\n')
            self.unusual('not a site parser')
            os.remove(os.path.join(self.d, name))

    def test_links_and_deleted(self):
        os.symlink('/etc/passwd', os.path.join(self.d, 'pyfpdb/test_B.py'))
        self.unusual('a link')
        os.remove(os.path.join(self.d, 'pyfpdb/test_B.py'))
        os.remove(os.path.join(self.d, 'pyfpdb/test_Old.py'))
        self.unusual('deleted')

    def test_not_python(self):
        self.write('pyfpdb/AToFpdb.py', 'def (:\n')
        self.unusual('can not be read as Python')


if __name__ == '__main__':
    unittest.main()
