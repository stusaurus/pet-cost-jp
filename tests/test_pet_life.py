import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import pet_life

class PetLifeTests(unittest.TestCase):
    def test_article_metadata_and_sources(self):
        self.assertEqual(len(pet_life.ARTICLES),17)
        self.assertEqual(len({a["slug"] for a in pet_life.ARTICLES}),17)
        for a in pet_life.ARTICLES:
            body=pet_life.article_body(a)
            self.assertEqual(body.count("<h1>"),1)
            self.assertIn("編集時の確認日",body)
            if a.get("related"):
                self.assertIn("新しく買う必要はありません",body)
            else:
                self.assertNotIn('class="pet-life-related"',body)
            self.assertIn("獣医師",body)
            self.assertNotIn('data-affiliate-link',body)
            for _, url in a["sources"]:
                self.assertIn(url,body)
            self.assertNotIn('data-life-article="'+a["slug"]+'"',body)
            if a.get("related"):
                self.assertIn('categories/'+a["related"]+'/',body)

    def test_discovery_links(self):
        for a in pet_life.ARTICLES:
            if a in pet_life.ARTICLES[-3:]:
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

    def test_species_shelves_and_optional_purchase(self):
        home=pet_life.homepage_section()
        self.assertEqual(home.count('data-life-article='),3)
        self.assertIn('href="'+pet_life.BASE+'life/"',home)
        self.assertEqual(pet_life.cards(species="猫").count('data-life-article='),9)
        self.assertEqual(pet_life.cards(species="犬").count('data-life-article='),8)
        for a in pet_life.ARTICLES[-4:]:
            body=pet_life.article_body(a)
            self.assertIn(a["reviewed"],body)
            self.assertNotIn('class="pet-life-related"',body)

    def test_seasonal_feature_and_bounded_related_links(self):
        self.assertEqual(pet_life.cards(theme="季節の暮らし").count('data-life-article='),2)
        self.assertIn('季節のおすすめ',pet_life.index_body())
        self.assertEqual(pet_life.cards(theme="お手入れ").count('data-life-article='),2)
        self.assertEqual(pet_life.cards(theme="犬猫あるある").count('data-life-article='),2)
        body = pet_life.index_body()
        self.assertIn('<option value="犬猫あるある">',body)
        self.assertLess(body.index('data-life-article="cat-winter-rest"'),body.index('data-life-article="cat-keyboard-moments"'))
        self.assertLess(body.index('data-life-article="cat-keyboard-moments"'),body.index('data-life-article="dog-bedtime-circles"'))
        self.assertIn('id="life-filter-species"',body)
        self.assertIn('id="life-filter-theme"',body)
        self.assertIn('id="life-more"',body)
        self.assertEqual(body.count('data-life-article='),len(pet_life.ARTICLES))
        for a in pet_life.ARTICLES:
            self.assertEqual(body.count('data-life-article="'+a["slug"]+'"'),1)
        self.assertLess(body.index('data-life-article="cat-winter-rest"'),body.index('data-life-article="cat-high-places"'))
        self.assertLess(body.index('data-life-article="cat-high-places"'),body.index('data-life-article="dog-head-tilt"'))
        self.assertLess(body.index('data-life-article="dog-head-tilt"'),body.index('data-life-article="cat-cardboard-box"'))
        for a in pet_life.ARTICLES:
            body=pet_life.article_body(a)
            self.assertEqual(body.count('data-life-article='),3)
            self.assertIn("すべての読み物へ",body)

    def test_senses_articles_and_quiz_links(self):
        articles = [a for a in pet_life.ARTICLES if a["theme"] == "感覚の科学"]
        self.assertEqual({a["slug"] for a in articles}, {"dog-color-vision", "cat-whiskers", "dog-nose-science", "cat-low-light-vision"})
        self.assertIn('<option value="感覚の科学">', pet_life.index_body())
        for a in articles:
            self.assertEqual(a["reviewed"], "2026-12-06")
            self.assertEqual(sum(q[0] == a["slug"] for q in pet_life.QUIZ_QUESTIONS), 4)
            self.assertIn(pet_life.BASE + "life/quiz/", pet_life.article_body(a))
            self.assertEqual(len(a["sources"]), 2)
            self.assertEqual(len(a["sections"]), 4)

    def test_knowledge_quiz(self):
        questions = pet_life.QUIZ_QUESTIONS
        self.assertEqual(len(questions),66)
        self.assertEqual(len({q[1] for q in questions}),66)
        by_slug = {a["slug"]:a for a in pet_life.ARTICLES}
        self.assertEqual(sum(by_slug[q[0]]["species"] == "猫" for q in questions),33)
        self.assertEqual(sum(by_slug[q[0]]["species"] == "犬" for q in questions),33)
        body = pet_life.quiz_section()
        for slug,prompt,options,correct,explanation in questions:
            self.assertIn(slug,by_slug)
            self.assertEqual(len(options),3)
            self.assertEqual(len(set(options)),3)
            self.assertIn(correct,range(3))
            self.assertIn(pet_life.article_path(by_slug[slug]),body)
            self.assertTrue(explanation)
        self.assertEqual(body.count('data-question='),66)
        self.assertEqual(body.count('data-answer='),198)
        self.assertEqual(body.count('name="quiz-course"'),3)
        self.assertIn('全66問',body)
        self.assertIn('66問',pet_life.homepage_section())
        self.assertIn('66問',pet_life.index_body())
        self.assertIn('id="quiz-progress"',body)
        self.assertNotIn('data-affiliate-link',body)
        self.assertIn('id="life-quiz"',pet_life.index_body())
        self.assertIn(pet_life.BASE+'life/quiz/',pet_life.index_body())
        self.assertIn(pet_life.BASE+'life/quiz/',pet_life.homepage_section())
        self.assertNotIn('data-question=',pet_life.index_body())
        self.assertEqual(pet_life.quiz_body().count('<h1>'),1)
        self.assertIn('id="quiz-back"',pet_life.quiz_body())
        self.assertIn('id="quiz-daily-start"',body)
        self.assertIn('id="quiz-daily-date"',body)
        self.assertIn("Asia/Tokyo",pet_life.QUIZ_SCRIPT)
        self.assertIn("dailyRound",pet_life.QUIZ_SCRIPT)
        self.assertNotIn('localStorage',pet_life.QUIZ_SCRIPT)
        self.assertNotIn('fetch(',pet_life.QUIZ_SCRIPT)
