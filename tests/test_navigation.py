from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from marknow.main import create_app


class NavigationTests(TestCase):
    def setUp(self):
        root = Path(self.enterContext(TemporaryDirectory()))
        (root / 'guide').mkdir()
        (root / 'index.md').write_text('# Home', encoding='utf-8')
        (root / 'guide' / 'intro.md').write_text('# Intro', encoding='utf-8')

        app = create_app(str(root), None, 'default', False, False, False)
        app.config.update(TESTING=True, DIRECTORY=str(root), ROOT_DOCUMENT=None)
        self.client = app.test_client()

    def get_page(self, path: str) -> str:
        response = self.client.get(path)
        self.assertEqual(response.status_code, 200)
        return response.get_data(as_text=True)

    def test_root_listing_has_no_parent_link(self):
        page = self.get_page('/')
        self.assertIn('index.md', page)
        self.assertNotIn('href="../"', page)

    def test_nested_listing_keeps_parent_link(self):
        self.assertIn('href="../"', self.get_page('/guide/'))

    def test_top_level_page_has_no_up_link_or_separator(self):
        page = self.get_page('/index.md')
        self.assertIn('<h1>Home</h1>', page)
        self.assertNotIn('href="."', page)
        self.assertNotIn('<hr', page)

    def test_nested_page_keeps_up_link(self):
        self.assertIn('<a href=".">Up</a>', self.get_page('/guide/intro.md'))
