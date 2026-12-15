import os
import shutil
import tempfile
import unittest

from froala_editor import File, Video
from froala_editor.adapters import BaseAdapter
from froala_editor.utils import Utils


class FakeAdapter(BaseAdapter):
    """Stands in for a framework request: one uploaded file with a name, a mime type and content."""

    def __init__(self, filename, mimetype, content=b'hello'):
        BaseAdapter.__init__(self, None)
        self.filename = filename
        self.mimetype = mimetype
        self.content = content

    def getFilename(self, fieldname):
        return self.filename

    def getMimetype(self, fieldname):
        return self.mimetype

    def saveFile(self, fieldname, fullNamePath):
        with open(fullNamePath, 'wb') as f:
            f.write(self.content)


class UploadTest(unittest.TestCase):

    def setUp(self):
        self.base = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.base, 'public'))
        Utils.setServerPath(self.base)

    def tearDown(self):
        Utils.setServerPath(None)
        shutil.rmtree(self.base)

    def path(self, link):
        return os.path.join(self.base, link.lstrip('/'))

    def test_upload_then_delete_round_trip(self):
        link = File.upload(FakeAdapter('notes.txt', 'text/plain'), '/public/')['link']
        self.assertRegex(link, r'^/public/[0-9a-f]{32}\.txt$')
        with open(self.path(link), 'rb') as f:
            self.assertEqual(f.read(), b'hello')

        File.delete(link, '/public/')
        self.assertFalse(os.path.exists(self.path(link)))

    def test_names_are_unique(self):
        links = {File.upload(FakeAdapter('a.txt', 'text/plain'), '/public/')['link'] for _ in range(50)}
        self.assertEqual(len(links), 50)

    def test_invalid_upload_is_removed_and_rejected(self):
        with self.assertRaises(Exception):
            File.upload(FakeAdapter('evil.exe', 'application/octet-stream'), '/public/')
        self.assertEqual(os.listdir(os.path.join(self.base, 'public')), [])

    def test_video_upload_uses_the_same_naming(self):
        link = Video.upload(FakeAdapter('clip.mp4', 'video/mp4'), '/public/')['link']
        self.assertRegex(link, r'^/public/[0-9a-f]{32}\.mp4$')
        self.assertTrue(os.path.exists(self.path(link)))

    def test_delete_with_a_folder_stays_in_that_folder(self):
        other = os.path.join(self.base, 'settings.py')
        with open(other, 'w') as f:
            f.write('x')
        File.delete('/settings.py', '/public/')
        File.delete('/public/../settings.py', '/public/')
        self.assertTrue(os.path.exists(other))


if __name__ == '__main__':
    unittest.main()
