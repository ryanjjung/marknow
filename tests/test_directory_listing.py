import unittest
from pathlib import Path, PureWindowsPath
from tempfile import TemporaryDirectory

from marknow.lib.renderer import get_directory_listing
from marknow.main import create_app


class DirectoryListingTest(unittest.TestCase):
    def test_windows_entries_use_just_their_names(self):
        # Exercise Windows path semantics even when the tests run on POSIX.
        class WindowsEntry(PureWindowsPath):
            def iterdir(self):
                return iter((self / 'z.md', self / 'Guides', self / 'a.md'))

            def is_dir(self):
                return self.name == 'Guides'

        self.assertEqual(get_directory_listing(WindowsEntry('C:/My Notes')), (['Guides'], ['a.md', 'z.md']))

    def test_child_links_are_relative_to_each_listing(self):
        root = Path(self.enterContext(TemporaryDirectory()))
        (root / 'Notes').mkdir()
        (root / 'Notes' / 'first page.md').write_text('# First page', encoding='utf-8')
        app = create_app(str(root), '', 'default', verbose=False, disable_dir_list=False, disable_refresh=False)
        app.config.update(TESTING=True, DIRECTORY=str(root), ROOT_DOCUMENT=None)
        client = app.test_client()

        self.assertIn('href="Notes/"', client.get('/').get_data(as_text=True))
        self.assertIn('href="first page.md"', client.get('/Notes/').get_data(as_text=True))
