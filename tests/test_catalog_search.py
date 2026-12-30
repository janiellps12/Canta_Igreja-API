import unittest
from api.catalog_search import search_catalog

class OnlineCatalogTests(unittest.TestCase):
    def setUp(self):
        self.songs = [
            {"id": "42", "source_index": "42", "title": "Árvore nova", "lyrics": "[b]Um texto de teste[/b]", "tags": ["Entrada", "Tempo do Natal"]},
            {"id": "7", "title": "Outro canto", "lyrics": "Árvore   nova para testar", "tags": ["Partilha"]},
        ]
    def test_title_and_lyrics_ignore_accents_and_formatting(self):
        self.assertEqual([s["id"] for s in search_catalog(self.songs, "arvore nova")], ["42", "7"])
        self.assertEqual([s["id"] for s in search_catalog(self.songs, "um texto")], ["42"])
    def test_number_and_combined_filters(self):
        self.assertEqual([s["id"] for s in search_catalog(self.songs, "00042")], ["42"])
        self.assertEqual(len(search_catalog(self.songs, filters={"moment": "entrada", "season": "Tempo do Natal"})), 1)
        self.assertEqual(len(search_catalog(self.songs, filters={"moment": "Coleta Fraterna"})), 1)
        self.assertEqual(search_catalog(self.songs, filters={"season": "Advento"}), [])
    def test_lookup_and_unknown_song(self):
        self.assertEqual(search_catalog(self.songs, song_id="42")[0]["title"], "Árvore nova")
        self.assertEqual(search_catalog(self.songs, song_id="404"), [])
    def test_query_does_not_mutate_source(self):
        search_catalog(self.songs, "arvore")
        self.assertEqual([s["id"] for s in self.songs], ["42", "7"])


class CatalogRouteTests(unittest.TestCase):
    def route(self, args):
        import ast
        from pathlib import Path
        from types import SimpleNamespace
        tree = ast.parse(Path("api/main.py").read_text(encoding="utf-8"))
        route = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "obter_catalogo")
        route.decorator_list = []
        source = ast.fix_missing_locations(ast.Module(body=[route], type_ignores=[]))
        songs = [{"id": str(index), "title": "Canto " + str(index), "lyrics": "Texto", "tags": ["Entrada"]} for index in range(1, 81)]
        context = {"request": SimpleNamespace(args=args), "carregar_catalogo": lambda: songs, "search_catalog": search_catalog, "jsonify": lambda value: value}
        exec(compile(source, "api/main.py", "exec"), context)
        return context["obter_catalogo"]()
    def test_offline_pagination_contract_is_preserved(self):
        result = self.route({})
        self.assertEqual(result["total"], 80)
        self.assertFalse(result["online"])
        self.assertEqual(len(result["songs"]), 80)
    def test_online_search_and_lookup_contract(self):
        result = self.route({"online": "1", "q": "00042", "per_page": "50"})
        self.assertTrue(result["online"])
        self.assertEqual(result["total"], 1)
        self.assertEqual(result["songs"][0]["id"], "42")
        result = self.route({"online": "1", "id": "7", "per_page": "50"})
        self.assertEqual(result["songs"][0]["id"], "7")
    def test_online_pagination_and_invalid_parameters(self):
        result = self.route({"online": "1", "per_page": "50"})
        self.assertEqual(len(result["songs"]), 50)
        self.assertEqual(result["next_page"], 2)
        self.assertEqual(self.route({"page": "0"})[1], 400)
        self.assertEqual(self.route({"online": "1", "q": "x" * 501})[1], 400)

if __name__ == "__main__":
    unittest.main()
