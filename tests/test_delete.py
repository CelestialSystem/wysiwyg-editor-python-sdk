import os
import shutil
import sys
import tempfile
import unittest

from froala_editor import File, Image, Video
from froala_editor.utils import Utils


class DeleteTest(unittest.TestCase):
    """File.delete only removes files inside the server folder (or the folder it is given)."""

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.base = os.path.join(self.root, 'app')
        os.makedirs(os.path.join(self.base, 'public'))
        # The default server path is the folder of the script that started Python.
        self._argv0 = sys.argv[0]
        sys.argv[0] = os.path.join(self.base, 'server.py')

    def tearDown(self):
        sys.argv[0] = self._argv0
        shutil.rmtree(self.root)

    def make(self, *parts):
        path = os.path.join(self.root, *parts)
        with open(path, 'w') as f:
            f.write('x')
        return path

    def test_deletes_an_uploaded_file(self):
        path = self.make('app', 'public', 'a.txt')
        File.delete('/public/a.txt')
        self.assertFalse(os.path.exists(path))

    def test_does_not_delete_outside_the_server_folder(self):
        outside = self.make('outside.txt')
        for src in ('/public/../../outside.txt', '/../outside.txt', '../outside.txt'):
            File.delete(src)
            Image.delete(src)
            Video.delete(src)
        self.assertTrue(os.path.exists(outside))

    def test_does_not_delete_through_a_symlink_out_of_the_folder(self):
        outside = self.make('outside.txt')
        os.symlink(self.root, os.path.join(self.base, 'public', 'up'))
        File.delete('/public/up/outside.txt')
        self.assertTrue(os.path.exists(outside))

    def test_missing_file_is_ignored(self):
        File.delete('/public/missing.txt')


if __name__ == '__main__':
    unittest.main()
