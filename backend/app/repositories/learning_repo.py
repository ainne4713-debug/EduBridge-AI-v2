from sqlalchemy.orm import Session
from typing import List, Dict, Any
from app.models.learning import LearningRecord
from app.schemas.learning_schemas import LearningRecordCreate

# Categories excluded from ability scoring
EXCLUDED_CATEGORIES = {"unknown", "unsupported"}
# Minimum attempts required for "ready" status
MIN_ATTEMPTS_READY = 3


class LearningRepository:
    def create(self, db: Session, record: LearningRecordCreate) -> LearningRecord:
        db_record = LearningRecord(owner=db.info["owner"], **record.model_dump())
        db.add(db_record)
        db.commit()
        db.refresh(db_record)
        return db_record

    def get_all(self, db: Session, skip: int = 0, limit: int = 100) -> List[LearningRecord]:
        return db.query(LearningRecord).filter_by(owner=db.info["owner"]).order_by(LearningRecord.id.desc()).offset(skip).limit(limit).all()

    def get_profile(self, db: Session) -> Dict[str, Any]:
        records = db.query(LearningRecord).filter_by(owner=db.info["owner"]).all()
        if not records:
            return {"scores": {}, "categories": {}, "total_questions": 0, "correct_count": 0}

        category_stats: Dict[str, Dict[str, int]] = {}
        for r in records:
            # Skip excluded categories entirely
            if r.category in EXCLUDED_CATEGORIES:
                continue
            # Skip records without a definitive correct/incorrect result
            if r.correct is None:
                continue
            if r.category not in category_stats:
                category_stats[r.category] = {"total": 0, "correct": 0}
            category_stats[r.category]["total"] += 1
            if r.correct:
                category_stats[r.category]["correct"] += 1

        # Build scores (only for ready categories)
        scores = {}
        categories = {}
        for cat, stats in category_stats.items():
            attempted = stats["total"]
            correct = stats["correct"]
            score = round(correct / attempted * 100, 1) if attempted > 0 else 0

            if attempted >= MIN_ATTEMPTS_READY:
                status = "ready"
                scores[cat] = score
            elif attempted > 0:
                status = "insufficient"
            else:
                status = "no_data"

            categories[cat] = {
                "score": score if attempted > 0 else None,
                "attempted_count": attempted,
                "correct_count": correct,
                "status": status,
            }

        total = len(records)
        correct_total = sum(1 for r in records if r.correct)
        return {
            "scores": scores,
            "categories": categories,
            "total_questions": total,
            "correct_count": correct_total,
        }


learning_repo = LearningRepository()
