# -*- coding: utf-8 -*-
from sqlalchemy.orm import Session
from typing import List, Dict
from app.repositories.resource_repo import resource_repo

TOPIC_MAP = {
    "algebra": ["代數", "方程式", "函數", "因式分解"],
    "calculus": ["微積分", "微分", "積分", "極限"],
    "linear_algebra": ["線性代數", "矩陣", "向量"],
    "differential_equation": ["微分方程式", "ODE"],
    "statistics": ["統計", "機率"],
    "geometry": ["幾何", "三角函數"],
    "arithmetic": ["算術", "四則運算"],
}

LEVEL_MAP = {
    "elementary": "beginner",
    "middle_school": "beginner",
    "high_school": "intermediate",
    "university": "advanced",
}


def get_recommendations(
    db: Session,
    student_level: str,
    category: str,
    error_type: str | None = None,
    weak_areas: list | None = None,
) -> List[Dict]:
    difficulty = LEVEL_MAP.get(student_level, "intermediate")
    topics = TOPIC_MAP.get(category, [category])
    all_weak = list(set((weak_areas or []) + [category]))

    results = []
    seen_ids = set()

    for topic in topics:
        resources = resource_repo.search(db, topic=topic, difficulty=difficulty)
        for r in resources:
            if r.id not in seen_ids:
                seen_ids.add(r.id)
                reason = f"根據你的程度（{student_level}）與題目類別（{category}）推薦"
                if error_type:
                    reason += f"，針對錯誤類型「{error_type}」補強"
                results.append({
                    "id": r.id,
                    "title": r.title,
                    "difficulty": r.difficulty,
                    "reason": reason,
                    "source_name": r.source_name,
                    "source_url": r.source_url,
                    "content_type": r.content_type,
                })

    return results[:5]

