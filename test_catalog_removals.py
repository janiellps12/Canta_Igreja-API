import tempfile
import unittest
from pathlib import Path
from catalog_removals import removed_song_ids, filtered_indices, filtered_suggestions

class CatalogRemovalsTests(unittest.TestCase):
    def test_only_full_song_removals_leave_the_catalogue(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "removals.json"
            path.write_text('{"10":{"song":{"snapshot":{}}},"20":{"chord":{"snapshot":{}}}}', encoding="utf-8")
            self.assertEqual(removed_song_ids(path), {10})
    def test_book_indices_keep_order_and_numbers(self):
        self.assertEqual(filtered_indices([[10,"4"],[20,"5"],[30,"6"]], {20}), [[10,"4"],[30,"6"]])
    def test_suggestions_skip_removed_songs_and_empty_lists(self):
        original = [{"titulo":"Missa","itens":[{"id_musica":10},{"id_musica":20}]}]
        self.assertEqual(filtered_suggestions(original, {10})[0]["itens"], [{"id_musica":20}])
        self.assertEqual(len(original[0]["itens"]), 2)
        self.assertEqual(filtered_suggestions(original, {10,20}), [])
if __name__ == "__main__":
    unittest.main()
