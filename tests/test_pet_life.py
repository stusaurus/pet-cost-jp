import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import pet_life

class PetLifeTests(unittest.TestCase):
    def test_article_metadata_and_sources(self):
        self.assertEqual(len(pet_life.ARTICLES),2)
        self.assertEqual(len({a["slug"] for a in pet_life.ARTICLES}),2)
        for a in pet_life.ARTICLES:
            body=pet_life.article_body(a)
            self.assertEqual(body.count("<h1>"),1)
            self.assertIn("編集時の確認日",body)
            self.assertIn("新しく買う必要はありません",body)
            self.assertIn("獣医師",body)
            self.assertNotIn('data-affiliate-link',body)
            for _, url in a["sources"]:
                self.assertIn(url,body)
            self.assertNotIn('data-life-article="'+a["slug"]+'"',body)
            self.assertIn('categories/'+a["related"]+'/',body)

    def test_discovery_links(self):
        for a in pet_life.ARTICLES:
            self.assertIn(pet_life.article_path(a),pet_life.homepage_section())
            self.assertIn(pet_life.article_path(a),pet_life.index_body())
