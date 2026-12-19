#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Regression tests for Chinese and Japanese product search aliases (issue #609 item #7).

Verifies that common Chinese and Japanese product queries resolve accurately
even without whitespace word boundaries around CJK terms, while preserving
ASCII token boundaries and abstaining on unrelated CJK queries.

Run with:
    python3 -m unittest discover -s src/ui-ux-pro-max/scripts/tests -v
"""

import sys
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS_DIR))

from core import BM25, _normalize, detect_domain, search, search_stack  # noqa: E402


class TestCjkProductSearchAliases(unittest.TestCase):
    def test_exact_cjk_product_queries_from_issue_609(self):
        ecommerce_zh = search("电商", domain="product", max_results=3)
        self.assertGreater(ecommerce_zh["count"], 0)
        self.assertEqual(ecommerce_zh["results"][0]["Product Type"], "E-commerce")

        ecommerce_ja = search("ECサイト", domain="product", max_results=3)
        self.assertGreater(ecommerce_ja["count"], 0)
        self.assertEqual(ecommerce_ja["results"][0]["Product Type"], "E-commerce")

        analytics_zh = search("分析仪表盘", domain="product", max_results=3)
        self.assertGreater(analytics_zh["count"], 0)
        self.assertEqual(analytics_zh["results"][0]["Product Type"], "Analytics Dashboard")

    def test_compound_cjk_queries_without_spaces_match_products(self):
        for query in ("电商网站", "アパレルECサイト", "在线教育平台", "医療クリニック", "分析ダッシュボード"):
            with self.subTest(query=query):
                result = search(query, domain="product", max_results=3)
                self.assertGreater(result["count"], 0, f"expected hits for {query}")

    def test_auto_domain_routing_handles_cjk_product_queries(self):
        self.assertEqual(detect_domain("电商"), "product")
        self.assertEqual(detect_domain("ECサイト"), "product")

    def test_ascii_boundary_guard_and_unrelated_cjk_abstention(self):
        self.assertNotIn("ecommerce", _normalize("specサイト".lower()))
        self.assertEqual(search("天气预报", domain="product", max_results=3)["count"], 0)

        # Existing English boundary behavior stays intact
        tokens = BM25().tokenize("nav navigation navbar")
        self.assertIn("navigation", tokens)
        self.assertIn("navbar", tokens)
        self.assertNotIn("navigationigation", tokens)
        self.assertNotIn("navigationbar", tokens)


class TestFullwidthAsciiSearch(unittest.TestCase):
    def test_search_preserves_input_and_matches_ascii_results(self):
        for query, ascii_query, domain in (
            ("ＥＣサイト", "ECサイト", None),
            ("アパレルＥCサイト", "アパレルECサイト", "product"),
            ("＃Ａ１Ｂ２Ｃ３", "#A1B2C3", None),
            ("#２５６３Ｅｂ", "#2563Eb", "color"),
            ("Ｍｉｎｉｍａｌ", "Minimal", None),
            ("ｈｅｒｏ－ｆｅａｔｕｒｅｓ－ｃｔａ", "hero-features-cta", "landing"),
        ):
            with self.subTest(query=query):
                expected = search(ascii_query, domain=domain, diagnostics=True)
                actual = search(query, domain=domain, diagnostics=True)
                self.assertEqual(actual, {**expected, "query": query})

    def test_stack_identifier_preserves_input(self):
        query = "ｕｓｅＥｆｆｅｃｔＥｖｅｎｔ"
        expected = search_stack("useEffectEvent", "react", diagnostics=True)
        actual = search_stack(query, "react", diagnostics=True)
        self.assertEqual(actual, {**expected, "query": query})

    def test_routing_and_mixed_width_boundaries(self):
        self.assertEqual(detect_domain("ＥＣサイト"), "product")
        self.assertEqual(detect_domain("＃Ａ１Ｂ２Ｃ３"), "color")
        self.assertNotEqual(detect_domain("Ｘ＃Ａ１Ｂ２Ｃ３"), "color")
        for query in ("ｓｐECサイト", "１ＥＣサイト", "＿ECサイト"):
            with self.subTest(query=query):
                self.assertNotIn("ecommerce", _normalize(query))

    def test_only_fullwidth_ascii_and_space_are_folded(self):
        self.assertEqual(_normalize("Ａ１！　①㎏ｶﾅ"), "A1! ①㎏ｶﾅ")
        self.assertEqual(BM25().tokenize("ｎａｖ　Ｎａｖｂａｒ"), ["navigation", "navbar"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
