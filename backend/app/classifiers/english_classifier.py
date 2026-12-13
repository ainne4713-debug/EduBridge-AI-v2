# -*- coding: utf-8 -*-
"""
English question classifier.
Categorizes into: grammar, vocabulary, reading_comprehension, translation, writing, listening
"""
import re
from dataclasses import dataclass


@dataclass
class EnglishClassification:
    subject: str  # "english"
    category: str  # grammar/vocabulary/reading/translation/writing
    subtype: str
    confidence: float


# Keywords for classification
RULES = [
    # Grammar
    (["\u6587\u6cd5", "\u6642\u614b", "tense", "grammar", "\u53e5\u578b", "sentence",
      "\u4e3b\u8a5e", "\u52d5\u8a5e", "\u5f62\u5bb9\u8a5e", "\u526f\u8a5e", "verb", "adjective",
      "\u95dc\u4fc2\u4ee3\u540d\u8a5e", "\u88ab\u52d5", "passive", "\u5047\u8a2d\u8a9e\u6c23",
      "conditional", "\u52a0s", "\u904e\u53bb\u5f0f", "\u73fe\u5728\u5f0f", "\u672a\u4f86\u5f0f",
      "\u4e0d\u5b9a\u8a5e", "infinitive", "gerund", "\u52d5\u540d\u8a5e"],
     "grammar", "grammar_correction", 0.90),

    # Vocabulary
    (["\u55ae\u5b57", "\u5b57\u5f59", "vocabulary", "word", "\u610f\u601d", "meaning",
      "\u540c\u7fa9\u8a5e", "synonym", "\u53cd\u7fa9\u8a5e", "antonym", "\u7247\u8a9e",
      "phrase", "idiom", "\u6210\u8a9e", "\u7ffb\u8b6f\u9019\u500b\u5b57"],
     "vocabulary", "word_meaning", 0.88),

    # Translation
    (["\u7ffb\u8b6f", "translate", "translation", "\u4e2d\u7ffb\u82f1", "\u82f1\u7ffb\u4e2d",
      "\u600e\u9ebc\u8aaa", "how to say", "\u7528\u82f1\u6587"],
     "translation", "translation", 0.92),

    # Reading comprehension
    (["\u95b1\u8b80\u7406\u89e3", "reading comprehension", "\u6587\u7ae0\u7406\u89e3",
      "\u4e3b\u65e8", "main idea", "\u63a8\u8ad6", "infer", "\u7af9", "\u77ed\u6587"],
     "reading_comprehension", "passage_analysis", 0.87),

    # Writing
    (["\u4f5c\u6587", "\u5beb\u4f5c", "essay", "writing", "\u6539\u5beb", "rewrite",
      "\u6bb5\u843d", "paragraph", "\u4fe1\u4ef6", "letter", "\u6587\u7ae0\u7d50\u69cb"],
     "writing", "essay_writing", 0.85),

    # Fill in the blank (cloze)
    (["\u586b\u7a7a", "fill in", "blank", "cloze", "___", "choose"],
     "grammar", "fill_in_blank", 0.85),
]


class EnglishClassifier:
    def classify(self, question: str) -> EnglishClassification:
        text = question.strip().lower()

        best = None
        best_conf = 0.0

        for keywords, category, subtype, base_conf in RULES:
            matches = sum(1 for kw in keywords if kw.lower() in text)
            if matches > 0:
                conf = min(base_conf + 0.02 * (matches - 1), 0.99)
                if conf > best_conf:
                    best_conf = conf
                    best = (category, subtype, conf)

        if best is None:
            # Default: if contains English words mixed with Chinese, likely translation
            if re.search(r"[a-zA-Z]{3,}", question) and re.search(r"[\u4e00-\u9fff]", question):
                return EnglishClassification("english", "translation", "mixed_language", 0.70)
            return EnglishClassification("english", "unknown", "unknown", 0.0)

        return EnglishClassification("english", best[0], best[1], round(best[2], 3))


english_classifier = EnglishClassifier()
