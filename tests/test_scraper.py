import unittest
from src.scraper import UGGScraper

class TestUGGScraper(unittest.TestCase):
    def test_parse_ssr_data_valid(self):
        scraper = UGGScraper()
        # Minimal mock HTML with SSR data
        html = """
        <html>
        <script>
        window.__SSR_DATA__ = {"test_key": "test_value"}
        window.__APOLLO_STATE__ = {}
        </script>
        </html>
        """
        data = scraper.parse_ssr_data(html)
        self.assertEqual(data, {"test_key": "test_value"})

    def test_parse_ssr_data_invalid(self):
        scraper = UGGScraper()
        html = "<html>No data here</html>"
        with self.assertRaises(ValueError):
            scraper.parse_ssr_data(html)

if __name__ == '__main__':
    unittest.main()
