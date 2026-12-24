import os
import tempfile
import unittest

from grep import codebase_grep


class CodebaseGrepTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = folder.name

    def write(self, path, content):
        full = os.path.join(self.root, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, 'wb') as f:
            f.write(content)
        return full

    def found(self, pattern='needle', **options):
        result = codebase_grep(self.root, pattern, **options)
        return [os.path.relpath(m['file'], self.root) for m in result['matches']]

    def test_reports_file_line_and_content(self):
        path = self.write('src/a.py', b'one\n  a needle here\n')
        self.assertEqual(codebase_grep(self.root, r'needle\s'), {
            'matches': [{'file': path, 'line': 2, 'content': 'a needle here'}],
            'truncated': False,
        })

    def test_skips_excluded_directories(self):
        for folder in ('.git', 'node_modules', 'venv', '.venv', '__pycache__', 'src/node_modules'):
            self.write(f'{folder}/a.py', b'needle')
        self.write('src/a.py', b'needle')
        self.assertEqual(self.found(), ['src/a.py'])

    def test_extension_needs_a_whole_match(self):
        for name in ('a.py', 'happy', 'b.d.ts', 'c.ts'):
            self.write(name, b'needle')
        self.assertEqual(self.found(file_extension='py'), ['a.py'])
        self.assertEqual(self.found(file_extension='.py'), ['a.py'])
        self.assertEqual(self.found(file_extension='.d.ts'), ['b.d.ts'])

    def test_case(self):
        self.write('a', b'Needle')
        self.assertEqual(self.found(), ['a'])
        self.assertEqual(self.found(case_sensitive=True), [])

    def test_says_when_results_are_cut_off(self):
        self.write('a', b'needle\n' * 3)
        self.assertFalse(codebase_grep(self.root, 'needle', max_results=3)['truncated'])
        cut = codebase_grep(self.root, 'needle', max_results=2)
        self.assertEqual((len(cut['matches']), cut['truncated']), (2, True))

    def test_skips_binary_but_reads_other_encodings(self):
        self.write('binary', b'\0needle')
        self.write('latin', b'needle\ncaf\xe9\nneedle\n')
        self.assertEqual(self.found(), ['latin', 'latin'])

    def test_unreadable_files_do_not_stop_the_search(self):
        os.symlink('missing', os.path.join(self.root, 'a-broken-link'))
        os.mkfifo(os.path.join(self.root, 'b-pipe'))
        locked = self.write('c-locked', b'needle')
        os.chmod(locked, 0)
        self.write('z', b'needle')
        self.assertIn('z', self.found())


if __name__ == '__main__':
    unittest.main()
