import hashlib
import hmac
import os
import sys
import tempfile
import unittest

from froala_editor.utils import Utils


class HmacTest(unittest.TestCase):

    def test_matches_the_standard_library(self):
        expected = hmac.new(b'key', b'message', hashlib.sha256)
        self.assertEqual(Utils.hmac('key', 'message'), expected.digest())
        self.assertEqual(Utils.hmac('key', 'message', True), expected.hexdigest())

    def test_accepts_bytes_and_non_ascii_text(self):
        expected = hmac.new(b'\x01\x02', 'é'.encode('utf-8'), hashlib.sha256).hexdigest()
        self.assertEqual(Utils.hmac(b'\x01\x02', 'é', True), expected)


class ValidationTest(unittest.TestCase):
    exts = ['png', 'jpg']
    mimes = ['image/png', 'image/jpeg']

    def test_extension_and_mime_type_must_both_match(self):
        self.assertTrue(Utils.isFileValid('/a/b.png', 'image/png', self.exts, self.mimes))
        self.assertTrue(Utils.isFileValid('/a/b.PNG', 'image/png', self.exts, self.mimes))
        self.assertFalse(Utils.isFileValid('/a/b.png', 'text/plain', self.exts, self.mimes))
        self.assertFalse(Utils.isFileValid('/a/b.txt', 'image/png', self.exts, self.mimes))
        self.assertFalse(Utils.isFileValid('/a/b', 'image/png', self.exts, self.mimes))

    def test_missing_lists_reject_everything(self):
        self.assertFalse(Utils.isFileValid('/a/b.png', 'image/png', [], self.mimes))
        self.assertFalse(Utils.isFileValid('/a/b.png', 'image/png', self.exts, None))

    def test_is_valid_takes_a_dict_a_function_or_nothing(self):
        validation = {'allowedExts': self.exts, 'allowedMimeTypes': self.mimes}
        self.assertTrue(Utils.isValid(validation, '/a/b.jpg', 'image/jpeg'))
        self.assertFalse(Utils.isValid(validation, '/a/b.gif', 'image/gif'))
        self.assertTrue(Utils.isValid(lambda path, mime: mime == 'x/y', '/a', 'x/y'))
        self.assertFalse(Utils.isValid(lambda path, mime: mime == 'x/y', '/a', 'x/z'))
        self.assertTrue(Utils.isValid(None, '/a', 'x/y'))
        self.assertFalse(Utils.isValid('not a rule', '/a', 'x/y'))


class ServerPathTest(unittest.TestCase):

    def tearDown(self):
        Utils.setServerPath(None)

    def test_defaults_to_the_folder_of_the_start_script(self):
        self.assertEqual(Utils.getServerPath(), os.path.abspath(os.path.dirname(sys.argv[0])))

    def test_set_server_path_overrides_and_resets(self):
        folder = tempfile.gettempdir()
        Utils.setServerPath(folder)
        self.assertEqual(Utils.getServerPath(), os.path.abspath(folder))
        Utils.setServerPath(None)
        self.assertEqual(Utils.getServerPath(), os.path.abspath(os.path.dirname(sys.argv[0])))


if __name__ == '__main__':
    unittest.main()
