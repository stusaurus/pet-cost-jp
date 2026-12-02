import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import pet_life

class PetLifeTests(unittest.TestCase):
    def test_article_metadata_and_sources(self):
        self.assertEqual(len(pet_life.ARTICLES),3)
        self.assertEqual(len({a["slug"] for a in pet_life.ARTICLES}),3)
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

    def test_litter_checklist_local_only(self):
        a=next(a for a in pet_life.ARTICLES if a["slug"]=="cat-litter-room")
        body=pet_life.article_body(a)
        check=pet_life.checklist(a)
        self.assertEqual(check.count('type="checkbox"'),4)
        self.assertIn('type="reset"',check)
        self.assertNotIn(' name=',check)
        self.assertNotIn(' action=',check)
        self.assertNotIn('type="submit"',check)
        self.assertIn('尿が出ない',body)
        self.assertIn('すぐに動物病院へ',body)
        self.assertIn('cat-litter-room.svg',body)
        self.assertTrue((Path(__file__).resolve().parents[1]/"assets/living/cat-litter-room.svg").is_file())
        for other in pet_life.ARTICLES:
            if other!=a:
                self.assertEqual(pet_life.checklist(other),"")

    def test_distinct_original_article_scenes(self):
        self.assertEqual(len({a["art"] for a in pet_life.ARTICLES}),len(pet_life.ARTICLES))
        for a in pet_life.ARTICLES:
            self.assertEqual(a["art"],a["slug"])
            image=Path(__file__).resolve().parents[1]/"assets/living"/(a["art"]+".svg")
            self.assertTrue(image.is_file())
            self.assertLess(image.stat().st_size,20000)
            self.assertIn('width="640" height="480"',image.read_text())
            self.assertIn(a["art"]+".svg",pet_life.article_body(a))
