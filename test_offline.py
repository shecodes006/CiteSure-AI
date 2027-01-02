#og one
# """test_offline.py - tests that need NO internet and NO API key (databases and the LLM are mocked).

# Run:  python test_offline.py
# They check the decision logic: when a citation is Verified, Needs human check or Likely fabricated,
# when a corrected DOI is offered, and that the LLM can never override the database verdict.
# """
# import unittest
# from unittest import mock

# import llm
# import verifier as v


# def R(title, author, year, journal, doi, source="Crossref"):
#     return {"title": title, "author": author, "year": year, "journal": journal, "doi": doi, "source": source}


# SINGH = R("Characteristics and spatial distribution of microplastics in the lower Ganga River water and sediment",
#           "Singh", "2021", "Marine Pollution Bulletin", "10.1016/j.marpolbul.2020.111960")
# MCDUFF = R("Towards accurate differential diagnosis with large language models", "McDuff", "2025", "Nature",
#            "10.1038/s41586-025-08869-4", "OpenAlex")
# CIENF = R("Effects of 4- and 6-h Time-Restricted Feeding on Weight and Cardiometabolic Health: A Randomized Controlled Trial in Adults with Obesity",
#           "Cienfuegos", "2020", "Cell Metabolism", "10.1016/j.cmet.2020.06.018")
# LOWE = R("Effects of Time-Restricted Eating on Weight Loss and Other Metabolic Parameters in Women and Men With Overweight and Obesity",
#          "Lowe", "2020", "JAMA Internal Medicine", "10.1001/jamainternmed.2020.4153")
# UNRELATED = R("Gut Escherichia coli expressing Pb2+-adsorption protein reduces lead accumulation in grass carp",
#               "Xu", "2021", "Environmental Pollution", "10.1016/j.envpol.2021.116634")
# PAVLOU = R("Effect of Time-Restricted Eating on Weight Loss in Adults With Type 2 Diabetes", "Pavlou", "2023",
#            "JAMA Network Open", "10.1001/jamanetworkopen.2023.39337")
# ALL = [SINGH, MCDUFF, CIENF, LOWE, UNRELATED, PAVLOU]
# DOI_DB = {r["doi"]: r for r in ALL}


# def row(title="", author="", year="", journal="", doi=""):
#     return {"title": title, "author": author, "year": year, "journal": journal, "doi": doi}


# class DatabaseLogic(unittest.TestCase):
#     def setUp(self):
#         patches = [mock.patch.object(v, "crossref_doi", lambda d: DOI_DB.get(d)),
#                    mock.patch.object(v, "openalex_doi", lambda d: None),
#                    mock.patch.object(v, "crossref_title", lambda t: v.best_hit(t, ALL)),
#                    mock.patch.object(v, "openalex_title", lambda t: None)]
#         for p in patches:
#             p.start()
#             self.addCleanup(p.stop)

#     def test_correct_citation_is_verified(self):
#         r = v.judge(row(SINGH["title"], "Singh", "2021", "Marine Pollution Bulletin", SINGH["doi"]))
#         self.assertEqual(r["verdict"], "Verified")
#         self.assertIsNone(r["fix"])

#     def test_subtitle_dropped_by_database_is_not_a_false_alarm(self):
#         r = v.judge(row(PAVLOU["title"] + ": A Randomized Clinical Trial", "Pavlou", "2023", "JAMA Network Open", PAVLOU["doi"]))
#         self.assertEqual(r["verdict"], "Verified")

#     def test_one_digit_wrong_doi_gets_corrected_doi(self):
#         r = v.judge(row(SINGH["title"], "Singh", "2021", "Marine Pollution Bulletin", "10.1016/j.marpolbul.2021.111960"))
#         self.assertEqual(r["verdict"], "Needs human check")
#         self.assertEqual(r["fix"], SINGH["doi"])

#     def test_nonresolving_doi_and_wrong_author(self):
#         r = v.judge(row("Towards Accurate Differential Diagnosis with Large Language Models", "Singhal", "2024", "Nature",
#                         "10.1038/s41586-024-07416-1"))
#         self.assertEqual(r["verdict"], "Needs human check")
#         self.assertIn("first author differs", r["problems"])
#         self.assertEqual(r["fix"], MCDUFF["doi"])

#     def test_merged_citation_shows_both_papers(self):
#         r = v.judge(row(LOWE["title"], "Cienfuegos", "2020", "Cell Metabolism", CIENF["doi"]))
#         self.assertEqual(r["verdict"], "Needs human check")
#         self.assertEqual(r["doi_rec"]["doi"], CIENF["doi"])
#         self.assertEqual(r["fix"], LOWE["doi"])

#     def test_fake_doi_that_opens_unrelated_paper_is_fabricated(self):
#         r = v.judge(row("Microplastic pollution in the sediment of the Ganga River, India: Occurrence, distribution, and ecological risk assessment",
#                         "Singh", "2021", "Environmental Pollution", UNRELATED["doi"]))
#         self.assertEqual(r["verdict"], "Likely fabricated")
#         self.assertIsNone(r["fix"])

#     def test_nothing_found_is_fabricated(self):
#         r = v.judge(row("A paper that is not in any database at all about nothing in particular", "Nobody", "2020"))
#         self.assertEqual(r["verdict"], "Likely fabricated")


# class Helpers(unittest.TestCase):
#     def test_abstract_rebuilt_in_order(self):
#         self.assertEqual(v.rebuild_abstract({"cash": [1], "Direct": [0], "transfers": [2]}), "Direct cash transfers")

#     def test_name_year_doi_cleaning(self):
#         self.assertEqual(v.last_name("K. N. Singh et al."), "Singh")
#         self.assertEqual(v.last_name("Singh, K. N."), "Singh")
#         self.assertEqual(v.year_digits("published in 2021"), "2021")
#         self.assertEqual(v.clean_doi("https://doi.org/10.1016/x.y)."), "10.1016/x.y")
#         self.assertEqual(v.clean_doi("not a doi"), "")

#     def test_ask_json_handles_code_fences(self):
#         with mock.patch.object(llm, "ask", return_value='```json\n{"label": "supports"}\n```'):
#             self.assertEqual(llm.ask_json("x"), {"label": "supports"})
#         with mock.patch.object(llm, "ask", return_value='Sure! [{"title": "A"}] hope that helps'):
#             self.assertEqual(llm.ask_json("x"), [{"title": "A"}])
#         with mock.patch.object(llm, "ask", return_value="no json here"):
#             self.assertIsNone(llm.ask_json("x"))


# class Pipeline(unittest.TestCase):
#     def setUp(self):
#         self.cite = {"title": SINGH["title"], "author": "Singh", "year": "2021",
#                      "journal": "Marine Pollution Bulletin", "doi": SINGH["doi"], "claim": ""}
#         p = mock.patch.object(v, "judge", return_value={"verdict": "Verified", "problems": [], "rec": SINGH,
#                                                        "doi_rec": SINGH, "fix": None})
#         p.start()
#         self.addCleanup(p.stop)

#     def run_with(self, label, abstract="An abstract about microplastics."):
#         with mock.patch.object(v, "openalex_abstract", return_value=abstract), \
#              mock.patch.object(llm, "ask_json", return_value={"label": label, "reason": "r", "explanation": "e"}):
#             return v.verify_citation("question", self.cite)

#     def test_real_but_off_topic_paper_needs_human_check(self):
#         self.assertEqual(self.run_with("does_not_address")["verdict"], "Needs human check")

#     def test_real_and_relevant_stays_verified(self):
#         self.assertEqual(self.run_with("supports")["verdict"], "Verified")

#     def test_missing_abstract_never_downgrades_a_real_paper(self):
#         r = self.run_with("does_not_address", abstract="")
#         self.assertEqual(r["verdict"], "Verified")
#         self.assertEqual(r["label"], "cannot_tell")

#     def test_llm_cannot_rescue_a_fabricated_citation(self):
#         with mock.patch.object(v, "judge", return_value={"verdict": "Likely fabricated", "problems": ["nothing found"],
#                                                          "rec": None, "doi_rec": None, "fix": None}), \
#              mock.patch.object(llm, "ask_json", return_value={"label": "supports", "reason": "r", "explanation": "e"}):
#             self.assertEqual(v.verify_citation("q", self.cite)["verdict"], "Likely fabricated")

#     def test_extraction_normalises_fields(self):
#         raw = [{"title": "T", "first_author_surname": "K. N. Singh et al.", "year": "2021.", "journal": "J",
#                 "doi": "https://doi.org/10.1/abc.", "claim": "c"}, {"no": "title"}, "junk"]
#         with mock.patch.object(llm, "ask_json", return_value=raw):
#             out = v.extract_citations("some answer")
#         self.assertEqual(len(out), 1)
#         self.assertEqual((out[0]["author"], out[0]["year"], out[0]["doi"]), ("Singh", "2021", "10.1/abc"))


# class Extras(unittest.TestCase):
#     def test_same_database_question_is_asked_once(self):
#         v._CACHE.clear()
#         resp = mock.Mock(status_code=200)
#         resp.json.return_value = {"ok": 1}
#         with mock.patch.object(v.requests, "get", return_value=resp) as g:
#             v.get_json("http://x", {"a": 1})
#             v.get_json("http://x", {"a": 1})
#         self.assertEqual(g.call_count, 1)

#     def test_language_reaches_the_prompt(self):
#         cite = {"title": "T", "author": "A", "year": "2020", "journal": "J", "doi": "", "claim": ""}
#         rec = R("T", "A", "2020", "J", "10.1/x")
#         seen = []
#         with mock.patch.object(v, "judge", return_value={"verdict": "Verified", "problems": [], "rec": rec,
#                                                         "doi_rec": None, "fix": None}), \
#              mock.patch.object(v, "openalex_abstract", return_value="abstract"), \
#              mock.patch.object(llm, "ask_json", side_effect=lambda p: seen.append(p) or {"label": "supports"}):
#             v.verify_citation("q", cite, language="हिन्दी (Hindi)")
#         self.assertIn("written in Hindi", seen[0])

#     def test_grounded_answer_fixes_fullwidth_brackets(self):
#         papers = [(R("Some paper", "A", "2020", "J", "10.1/x"), "word " * 100)]
#         with mock.patch.object(v, "openalex_search", return_value=papers), \
#              mock.patch.object(llm, "ask", return_value="Yes 【1】."):
#             out = v.grounded_answer("q")
#         self.assertIn("[1]", out["answer"])
#         self.assertTrue(out["sources"][0]["link"].startswith("https://doi.org/"))

#     def test_stress_test_reports_break_rate(self):
#         raw = [{"title": "Real paper one", "first_author_surname": "A", "year": "2020", "journal": "J", "doi": "10.1/a"},
#                {"title": "Invented paper two", "first_author_surname": "B", "year": "2021", "journal": "K", "doi": "10.1/b"}]
#         verdicts = iter(["Verified", "Likely fabricated"])
#         def fake_judge(row):
#             return {"verdict": next(verdicts), "problems": [], "rec": None, "doi_rec": None, "fix": None}
#         with mock.patch.object(llm, "ask_json", return_value=raw), \
#              mock.patch.object(llm, "model_name", return_value="test-model"), \
#              mock.patch.object(v, "judge", side_effect=fake_judge):
#             md = v.stress_markdown("some topic")
#         self.assertIn("1 of 2 citations flagged", md)
#         self.assertIn("test-model", md)

#     def test_method_note_survives_a_missing_key(self):
#         with mock.patch.object(llm, "model_name", side_effect=llm.LLMError("no key")):
#             self.assertIn("an LLM", v.method_note())


# if __name__ == "__main__":
#     unittest.main(verbosity=2)

#gemini tes_offline----------------------------------------------------------
"""test_offline.py - tests that need NO internet and NO API key (databases and the LLM are mocked).

Run:  python test_offline.py
They check the decision logic: when a citation is Verified, Needs human check or Likely fabricated,
when a corrected DOI is offered, and that the LLM can never override the database verdict.
"""
import unittest
from unittest import mock

import llm
import verifier as v


def R(title, author, year, journal, doi, source="Crossref"):
    return {"title": title, "author": author, "year": year, "journal": journal, "doi": doi, "source": source}


SINGH = R("Characteristics and spatial distribution of microplastics in the lower Ganga River water and sediment",
          "Singh", "2021", "Marine Pollution Bulletin", "10.1016/j.marpolbul.2020.111960")
MCDUFF = R("Towards accurate differential diagnosis with large language models", "McDuff", "2025", "Nature",
           "10.1038/s41586-025-08869-4", "OpenAlex")
CIENF = R("Effects of 4- and 6-h Time-Restricted Feeding on Weight and Cardiometabolic Health: A Randomized Controlled Trial in Adults with Obesity",
          "Cienfuegos", "2020", "Cell Metabolism", "10.1016/j.cmet.2020.06.018")
LOWE = R("Effects of Time-Restricted Eating on Weight Loss and Other Metabolic Parameters in Women and Men With Overweight and Obesity",
         "Lowe", "2020", "JAMA Internal Medicine", "10.1001/jamainternmed.2020.4153")
UNRELATED = R("Gut Escherichia coli expressing Pb2+-adsorption protein reduces lead accumulation in grass carp",
              "Xu", "2021", "Environmental Pollution", "10.1016/j.envpol.2021.116634")
PAVLOU = R("Effect of Time-Restricted Eating on Weight Loss in Adults With Type 2 Diabetes", "Pavlou", "2023",
           "JAMA Network Open", "10.1001/jamanetworkopen.2023.39337")
PUBMED_ONLY = R("Heterogeneity in the aetiology of diabetes mellitus in young adults: A prospective study from north India",
                "Sahoo", "2019", "Indian Journal of Medical Research", "10.4103/ijmr.IJMR_1004_17", "PubMed")
DOAJ_ONLY = R("Water quality index assessment of groundwater in the Central Ganga Plain",
              "Shukla", "2020", "Current Science", "10.18520/cs/v119/i8/1308-1315", "DOAJ")
ALL = [SINGH, MCDUFF, CIENF, LOWE, UNRELATED, PAVLOU]
DOI_DB = {r["doi"]: r for r in ALL}


def row(title="", author="", year="", journal="", doi=""):
    return {"title": title, "author": author, "year": year, "journal": journal, "doi": doi}


class DatabaseLogic(unittest.TestCase):
    def setUp(self):
        patches = [mock.patch.object(v, "crossref_doi", lambda d: DOI_DB.get(d)),
                   mock.patch.object(v, "openalex_doi", lambda d: None),
                   mock.patch.object(v, "pubmed_doi", lambda d: None),
                   mock.patch.object(v, "doaj_doi", lambda d: None),
                   mock.patch.object(v, "crossref_title", lambda t: v.best_hit(t, ALL)),
                   mock.patch.object(v, "openalex_title", lambda t: None),
                   mock.patch.object(v, "pubmed_title", lambda t: None),
                   mock.patch.object(v, "doaj_title", lambda t: None)]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)

    def test_correct_citation_is_verified(self):
        r = v.judge(row(SINGH["title"], "Singh", "2021", "Marine Pollution Bulletin", SINGH["doi"]))
        self.assertEqual(r["verdict"], "Verified")
        self.assertIsNone(r["fix"])

    def test_subtitle_dropped_by_database_is_not_a_false_alarm(self):
        r = v.judge(row(PAVLOU["title"] + ": A Randomized Clinical Trial", "Pavlou", "2023", "JAMA Network Open", PAVLOU["doi"]))
        self.assertEqual(r["verdict"], "Verified")

    def test_one_digit_wrong_doi_gets_corrected_doi(self):
        r = v.judge(row(SINGH["title"], "Singh", "2021", "Marine Pollution Bulletin", "10.1016/j.marpolbul.2021.111960"))
        self.assertEqual(r["verdict"], "Needs human check")
        self.assertEqual(r["fix"], SINGH["doi"])

    def test_nonresolving_doi_and_wrong_author(self):
        r = v.judge(row("Towards Accurate Differential Diagnosis with Large Language Models", "Singhal", "2024", "Nature",
                        "10.1038/s41586-024-07416-1"))
        self.assertEqual(r["verdict"], "Needs human check")
        self.assertIn("first author differs", r["problems"])
        self.assertEqual(r["fix"], MCDUFF["doi"])

    def test_merged_citation_shows_both_papers(self):
        r = v.judge(row(LOWE["title"], "Cienfuegos", "2020", "Cell Metabolism", CIENF["doi"]))
        self.assertEqual(r["verdict"], "Needs human check")
        self.assertEqual(r["doi_rec"]["doi"], CIENF["doi"])
        self.assertEqual(r["fix"], LOWE["doi"])

    def test_fake_doi_that_opens_unrelated_paper_is_fabricated(self):
        r = v.judge(row("Microplastic pollution in the sediment of the Ganga River, India: Occurrence, distribution, and ecological risk assessment",
                        "Singh", "2021", "Environmental Pollution", UNRELATED["doi"]))
        self.assertEqual(r["verdict"], "Likely fabricated")
        self.assertIsNone(r["fix"])

    def test_nothing_found_is_fabricated(self):
        r = v.judge(row("A paper that is not in any database at all about nothing in particular", "Nobody", "2020"))
        self.assertEqual(r["verdict"], "Likely fabricated")

    def test_pubmed_only_citation_is_verified(self):
        with mock.patch.object(v, "pubmed_doi", lambda d: PUBMED_ONLY if d == PUBMED_ONLY["doi"] else None):
            r = v.judge(row(PUBMED_ONLY["title"], "Sahoo", "2019", "Indian Journal of Medical Research", PUBMED_ONLY["doi"]))
        self.assertEqual(r["verdict"], "Verified")
        self.assertEqual(r["rec"]["source"], "PubMed")

    def test_doaj_only_citation_is_verified(self):
        with mock.patch.object(v, "doaj_doi", lambda d: DOAJ_ONLY if d == DOAJ_ONLY["doi"] else None):
            r = v.judge(row(DOAJ_ONLY["title"], "Shukla", "2020", "Current Science", DOAJ_ONLY["doi"]))
        self.assertEqual(r["verdict"], "Verified")
        self.assertEqual(r["rec"]["source"], "DOAJ")


class Helpers(unittest.TestCase):
    def test_abstract_rebuilt_in_order(self):
        self.assertEqual(v.rebuild_abstract({"cash": [1], "Direct": [0], "transfers": [2]}), "Direct cash transfers")

    def test_name_year_doi_cleaning(self):
        self.assertEqual(v.last_name("K. N. Singh et al."), "Singh")
        self.assertEqual(v.last_name("Singh, K. N."), "Singh")
        self.assertEqual(v.year_digits("published in 2021"), "2021")
        self.assertEqual(v.clean_doi("https://doi.org/10.1016/x.y)."), "10.1016/x.y")
        self.assertEqual(v.clean_doi("not a doi"), "")

    def test_ask_json_handles_code_fences(self):
        with mock.patch.object(llm, "ask", return_value='```json\n{"label": "supports"}\n```'):
            self.assertEqual(llm.ask_json("x"), {"label": "supports"})
        with mock.patch.object(llm, "ask", return_value='Sure! [{"title": "A"}] hope that helps'):
            self.assertEqual(llm.ask_json("x"), [{"title": "A"}])
        with mock.patch.object(llm, "ask", return_value="no json here"):
            self.assertIsNone(llm.ask_json("x"))


class Pipeline(unittest.TestCase):
    def setUp(self):
        self.cite = {"title": SINGH["title"], "author": "Singh", "year": "2021",
                     "journal": "Marine Pollution Bulletin", "doi": SINGH["doi"], "claim": ""}
        p = mock.patch.object(v, "judge", return_value={"verdict": "Verified", "problems": [], "rec": SINGH,
                                                       "doi_rec": SINGH, "fix": None})
        p.start()
        self.addCleanup(p.stop)

    def run_with(self, label, abstract="An abstract about microplastics."):
        with mock.patch.object(v, "openalex_abstract", return_value=abstract), \
             mock.patch.object(llm, "ask_json", return_value={"label": label, "reason": "r", "explanation": "e"}):
            return v.verify_citation("question", self.cite)

    def test_real_but_off_topic_paper_needs_human_check(self):
        self.assertEqual(self.run_with("does_not_address")["verdict"], "Needs human check")

    def test_real_and_relevant_stays_verified(self):
        self.assertEqual(self.run_with("supports")["verdict"], "Verified")

    def test_missing_abstract_never_downgrades_a_real_paper(self):
        r = self.run_with("does_not_address", abstract="")
        self.assertEqual(r["verdict"], "Verified")
        self.assertEqual(r["label"], "cannot_tell")

    def test_llm_cannot_rescue_a_fabricated_citation(self):
        with mock.patch.object(v, "judge", return_value={"verdict": "Likely fabricated", "problems": ["nothing found"],
                                                         "rec": None, "doi_rec": None, "fix": None}), \
             mock.patch.object(llm, "ask_json", return_value={"label": "supports", "reason": "r", "explanation": "e"}):
            self.assertEqual(v.verify_citation("q", self.cite)["verdict"], "Likely fabricated")

    def test_extraction_normalises_fields(self):
        raw = [{"title": "T", "first_author_surname": "K. N. Singh et al.", "year": "2021.", "journal": "J",
                "doi": "https://doi.org/10.1/abc.", "claim": "c"}, {"no": "title"}, "junk"]
        with mock.patch.object(llm, "ask_json", return_value=raw):
            out = v.extract_citations("some answer")
        self.assertEqual(len(out), 1)
        self.assertEqual((out[0]["author"], out[0]["year"], out[0]["doi"]), ("Singh", "2021", "10.1/abc"))


class Extras(unittest.TestCase):
    def test_same_database_question_is_asked_once(self):
        v._CACHE.clear()
        resp = mock.Mock(status_code=200)
        resp.json.return_value = {"ok": 1}
        with mock.patch.object(v.requests, "get", return_value=resp) as g:
            v.get_json("http://x", {"a": 1})
            v.get_json("http://x", {"a": 1})
        self.assertEqual(g.call_count, 1)

    def test_language_reaches_the_prompt(self):
        cite = {"title": "T", "author": "A", "year": "2020", "journal": "J", "doi": "", "claim": ""}
        rec = R("T", "A", "2020", "J", "10.1/x")
        seen = []
        with mock.patch.object(v, "judge", return_value={"verdict": "Verified", "problems": [], "rec": rec,
                                                        "doi_rec": None, "fix": None}), \
             mock.patch.object(v, "openalex_abstract", return_value="abstract"), \
             mock.patch.object(llm, "ask_json", side_effect=lambda p: seen.append(p) or {"label": "supports"}):
            v.verify_citation("q", cite, language="हिन्दी (Hindi)")
        self.assertIn("written in Hindi", seen[0])

    def test_grounded_answer_fixes_fullwidth_brackets(self):
        papers = [(R("Some paper", "A", "2020", "J", "10.1/x"), "word " * 100)]
        with mock.patch.object(v, "openalex_search", return_value=papers), \
             mock.patch.object(llm, "ask", return_value="Yes 【1】."):
            out = v.grounded_answer("q")
        self.assertIn("[1]", out["answer"])
        self.assertTrue(out["sources"][0]["link"].startswith("https://doi.org/"))

    def test_stress_test_reports_break_rate(self):
        raw = [{"title": "Real paper one", "first_author_surname": "A", "year": "2020", "journal": "J", "doi": "10.1/a"},
               {"title": "Invented paper two", "first_author_surname": "B", "year": "2021", "journal": "K", "doi": "10.1/b"}]
        verdicts = iter(["Verified", "Likely fabricated"])
        def fake_judge(row):
            return {"verdict": next(verdicts), "problems": [], "rec": None, "doi_rec": None, "fix": None}
        with mock.patch.object(llm, "ask_json", return_value=raw), \
             mock.patch.object(llm, "model_name", return_value="test-model"), \
             mock.patch.object(v, "judge", side_effect=fake_judge):
            md = v.stress_markdown("some topic")
        self.assertIn("1 of 2 citations flagged", md)
        self.assertIn("test-model", md)

    def test_method_note_survives_a_missing_key(self):
        with mock.patch.object(llm, "model_name", side_effect=llm.LLMError("no key")):
            self.assertIn("an LLM", v.method_note())


if __name__ == "__main__":
    unittest.main(verbosity=2)