# -*- coding: utf-8 -*-
import os
import sys
# Force UTF-8 encoding on Windows before any other imports
os.environ["PYTHONUTF8"] = "1"
os.environ["PYTHONIOENCODING"] = "utf-8"
if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import init_db

from app.api.v1.learning_router import router as learning_router
from app.api.v1.resource_router import router as resource_router, router_recommend
from app.api.v1.assessment_router import router as assessment_router
from app.api.v1.activity_router import router as activity_router

from app.api.v1.agent_router import router as agent_router
from app import studio

from contextlib import asynccontextmanager


@asynccontextmanager
async def lifespan(app):
    startup()
    yield


app = FastAPI(
    lifespan=lifespan,
    title="EduBridge AI",
    description="教育資源整合與專業 AI Agent 平台",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["X-Student", "Content-Type"],
)

# Only publish the student-facing endpoints.
for group in (resource_router, activity_router):
    group.routes[:] = [r for r in group.routes if "GET" in r.methods and "crawl" not in r.path]

app.include_router(learning_router, prefix="/api")
app.include_router(resource_router, prefix="/api")
app.include_router(router_recommend, prefix="/api")
app.include_router(assessment_router, prefix="/api")
app.include_router(activity_router, prefix="/api")

app.include_router(agent_router, prefix="/api")
app.include_router(studio.router, prefix="/api")


@app.get("/health")
def health_check():
    from sqlalchemy import text
    from app.database import engine
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    return {"status":"ok","tutor":os.getenv("TUTOR_MODEL") if studio.enabled() else None}


def startup():
    init_db()
    _seed_sample_resources()
    # Seed activities
    from app.database import SessionLocal as _SL
    from app.crawlers.activity_crawler import seed_activities
    _db = _SL()
    try:
        seed_activities(_db)
    finally:
        _db.close()


def _seed_sample_resources():
    """Insert sample resources idempotently. Uses source_url to detect duplicates."""
    from app.database import SessionLocal
    from app.models.resource import EducationResource
    db = SessionLocal()
    try:
        samples = [
            # ── Original 6 ───────────────────────────────────────────────────
            dict(
                title="Khan Academy \u4ee3\u6578\u57fa\u790e",
                description="\u5f9e\u4e00\u6b21\u65b9\u7a0b\u5f0f\u5230\u591a\u9805\u5f0f\u7684\u5b8c\u6574\u8ab2\u7a0b",
                subject="mathematics", topic="\u4ee3\u6578",
                difficulty="intermediate", language="zh-TW",
                source_name="Khan Academy", source_url="https://zh.khanacademy.org/math/algebra",
                content_type="course", duration_minutes=180, prerequisites="\u57fa\u790e\u7b97\u8853",
            ),
            dict(
                title="\u4e00\u5143\u4e8c\u6b21\u65b9\u7a0b\u5f0f\u5b8c\u6574\u6559\u5b78",
                description="\u542b\u56e0\u5f0f\u5206\u89e3\u3001\u914d\u65b9\u6cd5\u3001\u516c\u5f0f\u6cd5\u4e09\u7a2e\u89e3\u6cd5",
                subject="mathematics", topic="\u4e00\u5143\u4e8c\u6b21\u65b9\u7a0b\u5f0f",
                difficulty="intermediate", language="zh-TW",
                source_name="\u5747\u4e00\u5e73\u53f0", source_url="https://www.junyiacademy.org/quadratic",
                content_type="video", duration_minutes=30, prerequisites="\u56e0\u5f0f\u5206\u89e3",
            ),
            dict(
                title="\u5fae\u5206\u57fa\u790e\u5165\u9580",
                description="\u6975\u9650\u3001\u5c0e\u6578\u5b9a\u7fa9\u8207\u57fa\u672c\u5fae\u5206\u898f\u5247",
                subject="mathematics", topic="\u5fae\u7a4d\u5206",
                difficulty="intermediate", language="zh-TW",
                source_name="MIT OpenCourseWare", source_url="https://ocw.mit.edu/courses/mathematics",
                content_type="course", duration_minutes=240, prerequisites="\u51fd\u6578\u6982\u5ff5",
            ),
            dict(
                title="\u7a4d\u5206\u6280\u5de7\u5927\u5168",
                description="\u63db\u5143\u7a4d\u5206\u6cd5\u3001\u5206\u90e8\u7a4d\u5206\u6cd5\u8207\u5e38\u898b\u7a4d\u5206\u516c\u5f0f",
                subject="mathematics", topic="\u7a4d\u5206",
                difficulty="advanced", language="zh-TW",
                source_name="\u5747\u4e00\u5e73\u53f0", source_url="https://www.junyiacademy.org/integral",
                content_type="article", duration_minutes=60, prerequisites="\u5fae\u5206",
            ),
            dict(
                title="\u7dda\u6027\u4ee3\u6578\u57fa\u790e\uff1a\u77e9\u9663\u8207\u884c\u5217\u5f0f",
                description="\u77e9\u9663\u904b\u7b97\u3001\u884c\u5217\u5f0f\u8a08\u7b97\u8207\u53cd\u77e9\u9663",
                subject="mathematics", topic="\u7dda\u6027\u4ee3\u6578",
                difficulty="advanced", language="zh-TW",
                source_name="MIT OpenCourseWare", source_url="https://ocw.mit.edu/courses/18-06sc-linear-algebra-fall-2011",
                content_type="course", duration_minutes=300, prerequisites="\u4ee3\u6578\u57fa\u790e",
            ),
            dict(
                title="\u56e0\u5f0f\u5206\u89e3\u7df4\u7fd2\u984c\u5eab",
                description="\u5404\u7a2e\u591a\u9805\u5f0f\u56e0\u5f0f\u5206\u89e3\u7df4\u7fd2\u8207\u89e3\u7b54",
                subject="mathematics", topic="\u56e0\u5f0f\u5206\u89e3",
                difficulty="intermediate", language="zh-TW",
                source_name="\u5747\u4e00\u5e73\u53f0", source_url="https://www.junyiacademy.org/factoring",
                content_type="exercise", duration_minutes=45, prerequisites="\u591a\u9805\u5f0f",
            ),
            # ── New 9 ────────────────────────────────────────────────────────
            dict(
                title="\u5747\u4e00\u6559\u80b2\u5e73\u53f0\uff5c\u516b\u5e74\u7d1a\u4ee3\u6578\u8207\u56e0\u5f0f\u5206\u89e3",
                description="\u5305\u542b\u4ee3\u6578\u5f0f\u3001\u4e58\u6cd5\u516c\u5f0f\u3001\u63d0\u516c\u56e0\u5f0f\u3001\u5341\u5b57\u4ea4\u4e58\u6cd5\u53ca\u4e8c\u6b21\u591a\u9805\u5f0f\u56e0\u5f0f\u5206\u89e3\u3002",
                subject="mathematics", topic="algebra",
                difficulty="intermediate", language="zh-TW",
                source_name="\u5747\u4e00\u6559\u80b2\u5e73\u53f0",
                source_url="https://www.junyiacademy.org/topics/v108_a-8",
                content_type="course", duration_minutes=120,
                prerequisites="\u4e00\u6b21\u5f0f\u904b\u7b97\u3001\u6574\u6578\u904b\u7b97",
            ),
            dict(
                title="\u5747\u4e00\u6559\u80b2\u5e73\u53f0\uff5c\u4e03\u5e74\u7d1a\u4ee3\u6578\u57fa\u790e",
                description="\u5f9e\u4ee3\u6578\u7b26\u865f\u3001\u4e00\u6b21\u5f0f\u5316\u7c21\u8207\u751f\u6d3b\u60c5\u5883\u4e2d\u7684\u4ee3\u6578\u8868\u793a\u958b\u59cb\u5b78\u7fd2\u3002",
                subject="mathematics", topic="algebra",
                difficulty="beginner", language="zh-TW",
                source_name="\u5747\u4e00\u6559\u80b2\u5e73\u53f0",
                source_url="https://www.junyiacademy.org/topics/v108_a-7",
                content_type="course", duration_minutes=90,
                prerequisites="\u57fa\u790e\u56db\u5247\u904b\u7b97",
            ),
            dict(
                title="Khan Academy\uff5c\u591a\u9805\u5f0f\u56e0\u5f0f\u5206\u89e3\u7df4\u7fd2",
                description="\u7df4\u7fd2\u63d0\u51fa\u516c\u56e0\u5f0f\u4e26\u9032\u884c\u591a\u9805\u5f0f\u56e0\u5f0f\u5206\u89e3\uff0c\u9069\u5408\u88dc\u5f37\u4e00\u5143\u4e8c\u6b21\u65b9\u7a0b\u5f0f\u5148\u5099\u80fd\u529b\u3002",
                subject="mathematics", topic="algebra",
                difficulty="intermediate", language="zh-CN",
                source_name="Khan Academy",
                source_url="https://zh.khanacademy.org/math/algebra/polynomial-factorization/factoring-polynomials-1-common-factors/e/factoring-polynomials",
                content_type="exercise", duration_minutes=30,
                prerequisites="\u591a\u9805\u5f0f\u904b\u7b97",
            ),
            dict(
                title="Khan Academy\uff5c\u77e9\u9663\u52a0\u6e1b\u6cd5\u7df4\u7fd2",
                description="\u900f\u904e\u7df4\u7fd2\u7406\u89e3\u77e9\u9663\u7dad\u5ea6\uff0c\u4ee5\u53ca\u77e9\u9663\u52a0\u6cd5\u8207\u6e1b\u6cd5\u7684\u57fa\u672c\u8a08\u7b97\u3002",
                subject="mathematics", topic="linear_algebra",
                difficulty="beginner", language="zh-CN",
                source_name="Khan Academy",
                source_url="https://zh.khanacademy.org/math/precalculus/precalc-matrices/adding-and-subtracting-matrices/e/matrix_addition_and_subtraction",
                content_type="exercise", duration_minutes=30,
                prerequisites="\u57fa\u790e\u4ee3\u6578",
            ),
            dict(
                title="Khan Academy\uff5c\u51fd\u6578\u5728\u67d0\u4e00\u9ede\u7684\u9023\u7e8c\u6027",
                description="\u900f\u904e\u4ee3\u6578\u984c\u76ee\u7df4\u7fd2\u51fd\u6578\u6975\u9650\u8207\u9023\u7e8c\u6027\u7684\u5224\u65b7\u3002",
                subject="mathematics", topic="calculus",
                difficulty="intermediate", language="zh-CN",
                source_name="Khan Academy",
                source_url="https://zh.khanacademy.org/math/differential-calculus/dc-limits/dc-point-continuity/e/continuity-at-a-point-algebraic",
                content_type="exercise", duration_minutes=35,
                prerequisites="\u51fd\u6578\u3001\u6975\u9650\u6982\u5ff5",
            ),
            dict(
                title="\u81fa\u5927\u958b\u653e\u5f0f\u8ab2\u7a0b\uff5c\u5fae\u7a4d\u5206",
                description="\u4ecb\u7d39\u5fae\u7a4d\u5206\u7684\u7406\u8ad6\u3001\u8a08\u7b97\u8207\u61c9\u7528\uff0c\u5305\u542b\u5fae\u5206\u3001\u5c0e\u51fd\u6578\u53ca\u76f8\u95dc\u61c9\u7528\u3002",
                subject="mathematics", topic="calculus",
                difficulty="intermediate", language="zh-TW",
                source_name="\u81fa\u5927\u958b\u653e\u5f0f\u8ab2\u7a0b",
                source_url="https://ocw.aca.ntu.edu.tw/courses/100S111",
                content_type="course", duration_minutes=600,
                prerequisites="\u9ad8\u4e2d\u6578\u5b78\u3001\u51fd\u6578",
            ),
            dict(
                title="\u6e05\u83ef\u5927\u5b78\u958b\u653e\u5f0f\u8ab2\u7a0b\uff5c\u5fae\u7a4d\u5206\u4e00",
                description="\u6db5\u84cb\u6975\u9650\u3001\u9023\u7e8c\u3001\u5fae\u5206\u3001\u7a4d\u5206\u8207\u5fae\u7a4d\u5206\u57fa\u672c\u5b9a\u7406\u7b49\u5167\u5bb9\u3002",
                subject="mathematics", topic="calculus",
                difficulty="intermediate", language="zh-TW",
                source_name="\u6e05\u83ef\u5927\u5b78\u958b\u653e\u5f0f\u8ab2\u7a0b",
                source_url="https://ocw.nthu.edu.tw/ocw/index.php?chid=24&cid=7&page=mobile&type=chapter",
                content_type="course", duration_minutes=900,
                prerequisites="\u9ad8\u4e2d\u6578\u5b78\u3001\u51fd\u6578\u8207\u4e09\u89d2\u51fd\u6578",
            ),
            dict(
                title="MIT OpenCourseWare\uff5cLinear Algebra",
                description="\u6db5\u84cb\u77e9\u9663\u3001\u5411\u91cf\u7a7a\u9593\u3001\u7dda\u6027\u65b9\u7a0b\u7d44\u3001\u884c\u5217\u5f0f\u3001\u7279\u5fb5\u503c\u53ca\u7dda\u6027\u8f49\u63db\u3002",
                subject="mathematics", topic="linear_algebra",
                difficulty="advanced", language="en",
                source_name="MIT OpenCourseWare",
                source_url="https://ocw.mit.edu/courses/18-06sc-linear-algebra-fall-2011/pages/syllabus",
                content_type="course", duration_minutes=1200,
                prerequisites="\u57fa\u790e\u4ee3\u6578\uff1b\u5fae\u7a4d\u5206\u975e\u5fc5\u8981\u4f46\u6709\u5e6b\u52a9",
            ),
            dict(
                title="\u4e2d\u83ef\u958b\u653e\u6559\u80b2\u5e73\u53f0\uff5c\u5fae\u7a4d\u5206\u5fae\u5b78\u7a0b",
                description="\u5f9e\u51fd\u6578\u8207\u53cd\u51fd\u6578\u958b\u59cb\uff0c\u9010\u6b65\u5b78\u7fd2\u6975\u9650\u3001\u9023\u7e8c\u3001\u5fae\u5206\u3001\u7a4d\u5206\u53ca\u5fae\u7a4d\u5206\u57fa\u672c\u5b9a\u7406\u3002",
                subject="mathematics", topic="calculus",
                difficulty="intermediate", language="zh-TW",
                source_name="\u4e2d\u83ef\u958b\u653e\u6559\u80b2\u5e73\u53f0",
                source_url="https://www.openedu.tw/course?id=588",
                content_type="course", duration_minutes=720,
                prerequisites="\u9ad8\u4e2d\u6578\u5b78",
            ),
            # ── 國中數學資源 (12 筆) ────────────────────────────────────────
            dict(
                title="\u5747\u4e00\u6559\u80b2\u5e73\u53f0\uff5c\u4e03\u5e74\u7d1a\u6574\u6578\u904b\u7b97",
                description="\u5305\u542b\u6b63\u8ca0\u6578\u3001\u7d55\u5c0d\u503c\u3001\u56db\u5247\u904b\u7b97\u8207\u904b\u7b97\u5f8b\u5247\u3002",
                subject="mathematics", topic="arithmetic",
                difficulty="beginner", language="zh-TW",
                source_name="\u5747\u4e00\u6559\u80b2\u5e73\u53f0",
                source_url="https://www.junyiacademy.org/topics/v108_m-7-integer",
                content_type="course", duration_minutes=90,
                prerequisites="\u5c0f\u5b78\u56db\u5247\u904b\u7b97",
            ),
            dict(
                title="\u5747\u4e00\u6559\u80b2\u5e73\u53f0\uff5c\u4e03\u5e74\u7d1a\u5206\u6578\u8207\u5c0f\u6578",
                description="\u5206\u6578\u7684\u52a0\u6e1b\u4e58\u9664\u3001\u5c0f\u6578\u8207\u5206\u6578\u4e92\u63db\u3001\u6bd4\u8f03\u5927\u5c0f\u3002",
                subject="mathematics", topic="arithmetic",
                difficulty="beginner", language="zh-TW",
                source_name="\u5747\u4e00\u6559\u80b2\u5e73\u53f0",
                source_url="https://www.junyiacademy.org/topics/v108_m-7-fraction",
                content_type="course", duration_minutes=75,
                prerequisites="\u6574\u6578\u904b\u7b97",
            ),
            dict(
                title="\u5747\u4e00\u6559\u80b2\u5e73\u53f0\uff5c\u4e03\u5e74\u7d1a\u4e00\u5143\u4e00\u6b21\u65b9\u7a0b\u5f0f",
                description="\u5f9e\u7b49\u5f0f\u6027\u8cea\u5230\u89e3\u4e00\u5143\u4e00\u6b21\u65b9\u7a0b\u5f0f\u8207\u61c9\u7528\u554f\u984c\u3002",
                subject="mathematics", topic="algebra",
                difficulty="beginner", language="zh-TW",
                source_name="\u5747\u4e00\u6559\u80b2\u5e73\u53f0",
                source_url="https://www.junyiacademy.org/topics/v108_m-7-linear-eq",
                content_type="course", duration_minutes=100,
                prerequisites="\u6574\u6578\u904b\u7b97\u3001\u7b49\u5f0f\u6982\u5ff5",
            ),
            dict(
                title="\u5747\u4e00\u6559\u80b2\u5e73\u53f0\uff5c\u4e03\u5e74\u7d1a\u5ea7\u6a19\u8207\u7dda\u578b\u51fd\u6578",
                description="\u5ea7\u6a19\u5e73\u9762\u3001\u9ede\u7684\u5ea7\u6a19\u3001\u7dda\u578b\u51fd\u6578\u5716\u5f62\u8207\u65dc\u7387\u3002",
                subject="mathematics", topic="algebra",
                difficulty="beginner", language="zh-TW",
                source_name="\u5747\u4e00\u6559\u80b2\u5e73\u53f0",
                source_url="https://www.junyiacademy.org/topics/v108_m-7-coordinate",
                content_type="course", duration_minutes=110,
                prerequisites="\u4e00\u5143\u4e00\u6b21\u65b9\u7a0b\u5f0f",
            ),
            dict(
                title="\u5747\u4e00\u6559\u80b2\u5e73\u53f0\uff5c\u516b\u5e74\u7d1a\u4e58\u6cd5\u516c\u5f0f\u8207\u591a\u9805\u5f0f",
                description="\u548c\u7684\u5e73\u65b9\u3001\u5dee\u7684\u5e73\u65b9\u3001\u548c\u5dee\u4e4b\u7a4d\u3001\u591a\u9805\u5f0f\u9664\u6cd5\u3002",
                subject="mathematics", topic="algebra",
                difficulty="intermediate", language="zh-TW",
                source_name="\u5747\u4e00\u6559\u80b2\u5e73\u53f0",
                source_url="https://www.junyiacademy.org/topics/v108_m-8-polynomial",
                content_type="course", duration_minutes=100,
                prerequisites="\u4ee3\u6578\u57fa\u790e\u3001\u4e00\u6b21\u5f0f",
            ),
            dict(
                title="\u5747\u4e00\u6559\u80b2\u5e73\u53f0\uff5c\u516b\u5e74\u7d1a\u5e73\u65b9\u6839\u8207\u7562\u6c0f\u5b9a\u7406",
                description="\u5e73\u65b9\u6839\u7684\u610f\u7fa9\u3001\u8fd1\u4f3c\u503c\u3001\u904b\u7b97\u4ee5\u53ca\u7562\u6c0f\u5b9a\u7406\u61c9\u7528\u3002",
                subject="mathematics", topic="geometry",
                difficulty="intermediate", language="zh-TW",
                source_name="\u5747\u4e00\u6559\u80b2\u5e73\u53f0",
                source_url="https://www.junyiacademy.org/topics/v108_m-8-sqrt",
                content_type="course", duration_minutes=90,
                prerequisites="\u6574\u6578\u904b\u7b97",
            ),
            dict(
                title="\u5747\u4e00\u6559\u80b2\u5e73\u53f0\uff5c\u4e5d\u5e74\u7d1a\u4e00\u5143\u4e8c\u6b21\u65b9\u7a0b\u5f0f",
                description="\u56e0\u5f0f\u5206\u89e3\u6cd5\u3001\u914d\u65b9\u6cd5\u3001\u516c\u5f0f\u89e3\u53ca\u5224\u5225\u5f0f\u5224\u65b7\u3002",
                subject="mathematics", topic="algebra",
                difficulty="intermediate", language="zh-TW",
                source_name="\u5747\u4e00\u6559\u80b2\u5e73\u53f0",
                source_url="https://www.junyiacademy.org/topics/v108_m-9-quadratic",
                content_type="course", duration_minutes=120,
                prerequisites="\u56e0\u5f0f\u5206\u89e3\u3001\u5e73\u65b9\u6839",
            ),
            dict(
                title="\u5747\u4e00\u6559\u80b2\u5e73\u53f0\uff5c\u4e5d\u5e74\u7d1a\u7d71\u8a08\u8207\u6a5f\u7387",
                description="\u6b21\u6578\u5206\u914d\u8868\u3001\u5e73\u5747\u6578\u3001\u4e2d\u4f4d\u6578\u3001\u773e\u6578\u3001\u6a5f\u7387\u57fa\u672c\u6982\u5ff5\u3002",
                subject="mathematics", topic="statistics",
                difficulty="beginner", language="zh-TW",
                source_name="\u5747\u4e00\u6559\u80b2\u5e73\u53f0",
                source_url="https://www.junyiacademy.org/topics/v108_m-9-statistics",
                content_type="course", duration_minutes=80,
                prerequisites="\u57fa\u790e\u7b97\u8853",
            ),
            dict(
                title="\u5747\u4e00\u6559\u80b2\u5e73\u53f0\uff5c\u516b\u5e74\u7d1a\u5168\u7b49\u4e09\u89d2\u5f62\u8207\u5e7e\u4f55\u8b49\u660e",
                description="\u4e09\u89d2\u5f62\u5168\u7b49\u689d\u4ef6\uff08SSS\u3001SAS\u3001ASA\u3001AAS\u3001RHS\uff09\u8207\u57fa\u672c\u5e7e\u4f55\u8b49\u660e\u3002",
                subject="mathematics", topic="geometry",
                difficulty="intermediate", language="zh-TW",
                source_name="\u5747\u4e00\u6559\u80b2\u5e73\u53f0",
                source_url="https://www.junyiacademy.org/topics/v108_m-8-congruent",
                content_type="course", duration_minutes=100,
                prerequisites="\u57fa\u672c\u5e7e\u4f55\u5716\u5f62",
            ),
            dict(
                title="\u5747\u4e00\u6559\u80b2\u5e73\u53f0\uff5c\u4e5d\u5e74\u7d1a\u76f8\u4f3c\u4e09\u89d2\u5f62\u8207\u6bd4\u4f8b",
                description="\u76f8\u4f3c\u5716\u5f62\u3001\u7e2e\u653e\u3001\u6bd4\u4f8b\u7dda\u6bb5\u3001\u7684\u4e09\u89d2\u5f62\u76f8\u4f3c\u6027\u8cea\u3002",
                subject="mathematics", topic="geometry",
                difficulty="intermediate", language="zh-TW",
                source_name="\u5747\u4e00\u6559\u80b2\u5e73\u53f0",
                source_url="https://www.junyiacademy.org/topics/v108_m-9-similar",
                content_type="course", duration_minutes=90,
                prerequisites="\u5168\u7b49\u4e09\u89d2\u5f62\u3001\u6bd4\u4f8b",
            ),
            dict(
                title="\u5747\u4e00\u6559\u80b2\u5e73\u53f0\uff5c\u516b\u5e74\u7d1a\u4e00\u5143\u4e00\u6b21\u4e0d\u7b49\u5f0f",
                description="\u4e0d\u7b49\u5f0f\u6027\u8cea\u3001\u89e3\u4e00\u5143\u4e00\u6b21\u4e0d\u7b49\u5f0f\u3001\u6578\u7dda\u8868\u793a\u3002",
                subject="mathematics", topic="algebra",
                difficulty="beginner", language="zh-TW",
                source_name="\u5747\u4e00\u6559\u80b2\u5e73\u53f0",
                source_url="https://www.junyiacademy.org/topics/v108_m-8-inequality",
                content_type="course", duration_minutes=70,
                prerequisites="\u4e00\u5143\u4e00\u6b21\u65b9\u7a0b\u5f0f",
            ),
            dict(
                title="\u5747\u4e00\u6559\u80b2\u5e73\u53f0\uff5c\u4e5d\u5e74\u7d1a\u5713\u7684\u6027\u8cea",
                description="\u5713\u5fc3\u89d2\u3001\u5713\u5468\u89d2\u3001\u5207\u7dda\u8207\u5f26\u3001\u5713\u8207\u76f4\u7dda\u7684\u95dc\u4fc2\u3002",
                subject="mathematics", topic="geometry",
                difficulty="intermediate", language="zh-TW",
                source_name="\u5747\u4e00\u6559\u80b2\u5e73\u53f0",
                source_url="https://www.junyiacademy.org/topics/v108_m-9-circle",
                content_type="course", duration_minutes=100,
                prerequisites="\u5168\u7b49\u4e09\u89d2\u5f62\u3001\u89d2\u5ea6",
            ),
        ]

        # Idempotent insert: only add resources whose source_url doesn't exist yet
        existing_urls = set(
            url for (url,) in db.query(EducationResource.source_url).all()
        )
        new_resources = [
            EducationResource(**r) for r in samples if r["source_url"] not in existing_urls
        ]
        if new_resources:
            db.add_all(new_resources)
            db.commit()
    finally:
        db.close()


