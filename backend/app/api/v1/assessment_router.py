# -*- coding: utf-8 -*-
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.assessment import AssessmentRecord
from app.schemas.assessment_schemas import AssessmentSubmit, AssessmentResult

router = APIRouter(prefix="/assessment", tags=["Assessment"])

# Deep personality profiles per RIASEC type
PROFILES = {
    "R": {
        "name": "\u5be6\u7528\u578b", "en": "Realistic",
        "color": "#2563eb",
        "core_description": "\u4f60\u662f\u4e00\u500b\u52d9\u5be6\u3001\u8173\u8e0f\u5be6\u5730\u7684\u4eba\u3002\u4f60\u504f\u597d\u900f\u904e\u5be6\u969b\u884c\u52d5\u4f86\u89e3\u6c7a\u554f\u984c\uff0c\u800c\u4e0d\u662f\u7d19\u4e0a\u8ac7\u5175\u3002\u4f60\u5c0d\u65bc\u80fd\u770b\u5230\u3001\u6478\u5230\u3001\u64cd\u4f5c\u5230\u7684\u4e8b\u7269\u6709\u5f37\u70c8\u7684\u8208\u8da3\uff0c\u559c\u6b61\u7528\u96d9\u624b\u5275\u9020\u51fa\u5177\u9ad4\u7684\u6210\u679c\u3002",
        "personality": ["\u52d9\u5be6\u53ef\u9760", "\u8010\u5fc3\u8e0f\u5be6", "\u52d5\u624b\u80fd\u529b\u5f37", "\u91cd\u8996\u6548\u7387", "\u559c\u6b61\u6236\u5916\u6d3b\u52d5"],
        "learning_style": "\u4f60\u662f\u300c\u505a\u4e2d\u5b78\u300d\u7684\u5178\u578b\u3002\u6bd4\u8d77\u7d14\u7406\u8ad6\u8b1b\u8ff0\uff0c\u4f60\u66f4\u9069\u5408\u900f\u904e\u5be6\u9a57\u3001\u5be6\u4f5c\u3001\u5c08\u984c\u88fd\u4f5c\u4f86\u5b78\u7fd2\u3002\u5efa\u8b70\u5728\u5b78\u7fd2\u6578\u5b78\u6642\u642d\u914d\u7a0b\u5f0f\u5be6\u4f5c\u6216\u5de5\u7a0b\u61c9\u7528\u984c\u3002",
        "interpersonal": "\u4f60\u50be\u5411\u65bc\u7528\u884c\u52d5\u800c\u975e\u8a9e\u8a00\u4f86\u8868\u9054\u81ea\u5df1\u3002\u5728\u5718\u968a\u4e2d\uff0c\u4f60\u901a\u5e38\u662f\u90a3\u500b\u9ed8\u9ed8\u57f7\u884c\u4efb\u52d9\u7684\u4eba\uff0c\u5225\u4eba\u4fe1\u4efb\u4f60\u7684\u53ef\u9760\u6027\u3002",
        "challenges": "\u53ef\u80fd\u6703\u5c0d\u62bd\u8c61\u7406\u8ad6\u8ab2\u7a0b\u611f\u5230\u4e0d\u8010\u7169\u3002\u5efa\u8b70\u5c07\u7406\u8ad6\u8207\u5be6\u969b\u61c9\u7528\u9023\u7d50\uff0c\u627e\u5230\u300c\u9019\u500b\u77e5\u8b58\u53ef\u4ee5\u7528\u5728\u54ea\u88e1\u300d\u7684\u52d5\u6a5f\u3002",
        "famous_examples": ["\u99ac\u65af\u514b (Elon Musk)", "\u5927\u8c37\u7fd4\u5e73"],
        "fields": ["\u5de5\u7a0b\u5b78", "\u6a5f\u68b0\u8a2d\u8a08", "\u96fb\u6a5f\u5de5\u7a0b", "\u5efa\u7bc9", "\u904b\u52d5\u79d1\u5b78", "\u8fb2\u696d\u79d1\u6280"],
    },
    "I": {
        "name": "\u7814\u7a76\u578b", "en": "Investigative",
        "color": "#7c3aed",
        "core_description": "\u4f60\u64c1\u6709\u5f37\u70c8\u7684\u6c42\u77e5\u6b32\u8207\u5206\u6790\u80fd\u529b\u3002\u4f60\u559c\u6b61\u63a2\u7d22\u4e8b\u7269\u80cc\u5f8c\u7684\u539f\u7406\uff0c\u5c0d\u300c\u70ba\u4ec0\u9ebc\u300d\u7684\u554f\u984c\u6c38\u9060\u5145\u6eff\u8208\u8da3\u3002\u4f60\u50be\u5411\u65bc\u7368\u7acb\u601d\u8003\uff0c\u4e26\u4e14\u80fd\u5920\u9577\u6642\u9593\u5c08\u6ce8\u65bc\u8907\u96dc\u554f\u984c\u3002",
        "personality": ["\u597d\u5947\u5fc3\u5f37\u70c8", "\u908f\u8f2f\u6e05\u6670", "\u5206\u6790\u529b\u5f37", "\u7368\u7acb\u601d\u8003", "\u8ffd\u6c42\u771f\u7406"],
        "learning_style": "\u4f60\u9069\u5408\u6df1\u5ea6\u5b78\u7fd2\u3002\u8b80\u66f8\u3001\u7814\u7a76\u3001\u5206\u6790\u8cc7\u6599\u662f\u4f60\u7684\u5f37\u9805\u3002\u5efa\u8b70\u5728\u5b78\u7fd2\u6642\u591a\u554f\u300c\u70ba\u4ec0\u9ebc\u300d\uff0c\u4e26\u5617\u8a66\u81ea\u5df1\u63a8\u5c0e\u516c\u5f0f\u800c\u4e0d\u662f\u6b7b\u80cc\u3002",
        "interpersonal": "\u4f60\u53ef\u80fd\u504f\u597d\u7368\u8655\u6216\u5c0f\u7d44\u8a0e\u8ad6\uff0c\u800c\u975e\u5927\u578b\u793e\u4ea4\u5834\u5408\u3002\u4f60\u91cd\u8996\u6709\u6df1\u5ea6\u7684\u5c0d\u8a71\uff0c\u5c0d\u65bc\u80da\u6dfa\u7684\u9583\u804a\u53ef\u80fd\u6c92\u8010\u5fc3\u3002",
        "challenges": "\u53ef\u80fd\u904e\u5ea6\u5206\u6790\u800c\u7f3a\u4e4f\u884c\u52d5\u3002\u5efa\u8b70\u8a2d\u5b9a\u300c\u5148\u505a\u518d\u8aaa\u300d\u7684\u5c0f\u76ee\u6a19\uff0c\u5e73\u8861\u601d\u8003\u8207\u5be6\u8e10\u3002",
        "famous_examples": ["\u611b\u56e0\u65af\u5766 (Einstein)", "\u5f35\u5fe0\u8b00"],
        "fields": ["\u8cc7\u6599\u79d1\u5b78", "\u7269\u7406\u5b78", "\u751f\u7269\u79d1\u6280", "\u91ab\u5b78\u7814\u7a76", "AI \u8207\u6a5f\u5668\u5b78\u7fd2", "\u5929\u6587\u5b78"],
    },
    "A": {
        "name": "\u85dd\u8853\u578b", "en": "Artistic",
        "color": "#ec4899",
        "core_description": "\u4f60\u64c1\u6709\u8c50\u5bcc\u7684\u60f3\u50cf\u529b\u8207\u5275\u9020\u529b\u3002\u4f60\u4e0d\u6eff\u8db3\u65bc\u5e38\u898f\u7684\u89e3\u6c7a\u65b9\u6848\uff0c\u7e3d\u662f\u5728\u5c0b\u627e\u66f4\u7368\u7279\u3001\u66f4\u6709\u7f8e\u611f\u7684\u8868\u9054\u65b9\u5f0f\u3002\u4f60\u5c0d\u65bc\u898f\u5247\u548c\u9650\u5236\u53ef\u80fd\u611f\u5230\u7aca\u606f\uff0c\u66f4\u559c\u6b61\u81ea\u7531\u63a2\u7d22\u3002",
        "personality": ["\u5275\u610f\u8c50\u5bcc", "\u60f3\u50cf\u529b\u5f37", "\u8ffd\u6c42\u7f8e\u611f", "\u60c5\u611f\u8c50\u5bcc", "\u55dc\u8a66\u65b0\u4e8b\u7269"],
        "learning_style": "\u4f60\u9069\u5408\u958b\u653e\u5f0f\u3001\u5c08\u984c\u5f0f\u7684\u5b78\u7fd2\u3002\u5efa\u8b70\u900f\u904e\u8996\u89ba\u5316\u3001\u5fc3\u667a\u5716\u3001\u5275\u4f5c\u5c08\u984c\u4f86\u5b78\u7fd2\u6578\u5b78\u6982\u5ff5\u3002\u628a\u516c\u5f0f\u8996\u89ba\u5316\u6703\u8b93\u4f60\u8a18\u5f97\u66f4\u597d\u3002",
        "interpersonal": "\u4f60\u50be\u5411\u65bc\u8207\u5fd7\u540c\u9053\u5408\u7684\u4eba\u6df1\u5165\u4ea4\u6d41\uff0c\u91cd\u8996\u771f\u8aa0\u8207\u7368\u7279\u6027\u3002\u4f60\u53ef\u80fd\u4e0d\u559c\u6b61\u904e\u65bc\u523b\u677f\u7684\u793e\u4ea4\u74b0\u5883\u3002",
        "challenges": "\u53ef\u80fd\u6703\u89ba\u5f97\u7e41\u7463\u7684\u8a08\u7b97\u904e\u7a0b\u5f88\u7121\u804a\u3002\u5efa\u8b70\u5c07\u6578\u5b78\u8996\u70ba\u4e00\u7a2e\u300c\u89e3\u8b0e\u904a\u6232\u300d\uff0c\u627e\u5230\u7b54\u6848\u7684\u7f8e\u611f\u3002",
        "famous_examples": ["\u8cde\u4f2f\u65af (Steve Jobs)", "\u5e7e\u7c73 (Jimi Hendrix)"],
        "fields": ["UX/UI \u8a2d\u8a08", "\u904a\u6232\u8a2d\u8a08", "\u5f71\u50cf\u88fd\u4f5c", "\u5efa\u7bc9\u8a2d\u8a08", "\u6578\u4f4d\u85dd\u8853", "\u97f3\u6a02\u79d1\u6280"],
    },
    "S": {
        "name": "\u793e\u6703\u578b", "en": "Social",
        "color": "#10b981",
        "core_description": "\u4f60\u5929\u751f\u5c31\u6709\u5e6b\u52a9\u4ed6\u4eba\u7684\u71b1\u5ff1\u3002\u4f60\u80fd\u5920\u654f\u92b3\u5730\u5bdf\u89ba\u4ed6\u4eba\u7684\u9700\u8981\uff0c\u4e26\u4e14\u5f9e\u4e2d\u7372\u5f97\u6210\u5c31\u611f\u3002\u4f60\u76f8\u4fe1\u5408\u4f5c\u7684\u529b\u91cf\uff0c\u4e26\u4e14\u80fd\u5920\u5728\u5718\u968a\u4e2d\u71df\u9020\u548c\u8ae7\u7684\u6c1b\u570d\u3002",
        "personality": ["\u540c\u7406\u5fc3\u5f37", "\u5584\u65bc\u50be\u807d", "\u6a02\u65bc\u52a9\u4eba", "\u8010\u5fc3\u6559\u5c0e", "\u91cd\u8996\u548c\u8ae7"],
        "learning_style": "\u4f60\u9069\u5408\u5c0f\u7d44\u8a0e\u8ad6\u3001\u6559\u5b78\u76f8\u9577\u7684\u5b78\u7fd2\u65b9\u5f0f\u3002\u5617\u8a66\u628a\u5b78\u5230\u7684\u6982\u5ff5\u6559\u7d66\u5225\u4eba\uff0c\u9019\u6703\u8b93\u4f60\u7406\u89e3\u66f4\u6df1\u5165\u3002\u627e\u4e00\u500b\u5b78\u4f34\u4e00\u8d77\u89e3\u984c\u6703\u5f88\u6709\u6548\u3002",
        "interpersonal": "\u4f60\u662f\u5718\u968a\u4e2d\u7684\u9ecf\u8457\u5291\uff0c\u5584\u65bc\u5354\u8abf\u4e0d\u540c\u610f\u898b\u3002\u4f60\u8b93\u5225\u4eba\u611f\u5230\u88ab\u7406\u89e3\u548c\u652f\u6301\uff0c\u56e0\u6b64\u5f80\u5f80\u6210\u70ba\u5927\u5bb6\u4fe1\u4efb\u7684\u5c0d\u8c61\u3002",
        "challenges": "\u53ef\u80fd\u6703\u56e0\u70ba\u592a\u95dc\u6ce8\u5225\u4eba\u800c\u5ffd\u7565\u81ea\u5df1\u7684\u5b78\u7fd2\u9032\u5ea6\u3002\u5efa\u8b70\u5b9a\u671f\u70ba\u81ea\u5df1\u7559\u51fa\u5c08\u6ce8\u5b78\u7fd2\u7684\u6642\u9593\u3002",
        "famous_examples": ["\u5fb7\u96f7\u8a9e\u4fee\u5973 (Mother Teresa)", "\u8a31\u82b3\u5b9c"],
        "fields": ["\u6559\u80b2", "\u5fc3\u7406\u5b78", "\u793e\u6703\u5de5\u4f5c", "\u4eba\u529b\u8cc7\u6e90", "\u91ab\u7642\u7167\u8b77", "\u8aee\u5546\u8f14\u5c0e"],
    },
    "E": {
        "name": "\u4f01\u696d\u578b", "en": "Enterprising",
        "color": "#f59e0b",
        "core_description": "\u4f60\u6709\u5f37\u70c8\u7684\u9818\u5c0e\u6b32\u8207\u5f71\u97ff\u529b\u3002\u4f60\u559c\u6b61\u8a2d\u5b9a\u76ee\u6a19\u4e26\u5e36\u9818\u4ed6\u4eba\u9054\u6210\u3002\u4f60\u5c0d\u65bc\u7af6\u722d\u74b0\u5883\u611f\u5230\u8208\u596e\uff0c\u4e26\u4e14\u80fd\u5920\u5728\u58d3\u529b\u4e0b\u505a\u51fa\u6c7a\u7b56\u3002\u4f60\u662f\u5929\u751f\u7684\u7d44\u7e54\u8005\u8207\u63a8\u52d5\u8005\u3002",
        "personality": ["\u6709\u9b44\u529b", "\u679c\u65b7\u6c7a\u65b7", "\u76ee\u6a19\u5c0e\u5411", "\u5584\u65bc\u8aaa\u670d", "\u62b1\u6709\u91ce\u5fc3"],
        "learning_style": "\u4f60\u9069\u5408\u76ee\u6a19\u5c0e\u5411\u7684\u5b78\u7fd2\u3002\u8a2d\u5b9a\u660e\u78ba\u7684\u5b78\u7fd2\u76ee\u6a19\u548c\u6642\u9593\u8868\uff0c\u7af6\u8cfd\u578b\u7684\u7df4\u7fd2\uff08\u5982\u6578\u5b78\u7af6\u8cfd\uff09\u6703\u8b93\u4f60\u7279\u5225\u6709\u52d5\u529b\u3002",
        "interpersonal": "\u4f60\u5728\u5718\u968a\u4e2d\u81ea\u7136\u6210\u70ba\u9818\u5c0e\u8005\u3002\u4f60\u5584\u65bc\u5206\u914d\u4efb\u52d9\u3001\u6fc0\u52f5\u5718\u54e1\uff0c\u4f46\u8981\u6ce8\u610f\u50be\u807d\u4ed6\u4eba\u7684\u610f\u898b\u3002",
        "challenges": "\u53ef\u80fd\u6703\u56e0\u70ba\u592a\u6025\u65bc\u770b\u5230\u7d50\u679c\u800c\u8df3\u904e\u57fa\u790e\u7df4\u7fd2\u3002\u5efa\u8b70\u63d0\u9192\u81ea\u5df1\u300c\u57fa\u790e\u7a69\u56fa\u624d\u80fd\u8d70\u5f97\u66f4\u9060\u300d\u3002",
        "famous_examples": ["\u8a31\u6587\u9f8d", "\u6d77\u8ede\u738b (Jack Ma)"],
        "fields": ["\u4f01\u696d\u7ba1\u7406", "\u5275\u696d", "\u884c\u92b7\u7b56\u7565", "\u6cd5\u5f8b", "\u653f\u6cbb", "\u91d1\u878d"],
    },
    "C": {
        "name": "\u4e8b\u52d9\u578b", "en": "Conventional",
        "color": "#6b7280",
        "core_description": "\u4f60\u662f\u4e00\u500b\u7d30\u5fc3\u3001\u6709\u7d44\u7e54\u529b\u7684\u4eba\u3002\u4f60\u64c5\u9577\u5c07\u8907\u96dc\u7684\u8cc7\u8a0a\u6574\u7406\u5f97\u4e95\u4e95\u6709\u689d\uff0c\u4e26\u4e14\u5728\u7a69\u5b9a\u3001\u6709\u898f\u5247\u7684\u74b0\u5883\u4e2d\u8868\u73fe\u6700\u597d\u3002\u4f60\u91cd\u8996\u6e96\u78ba\u6027\u8207\u5b8c\u6574\u6027\u3002",
        "personality": ["\u7d30\u5fc3\u8b39\u614e", "\u6709\u689d\u7406", "\u8ca0\u8cac\u4efb", "\u559c\u6b61\u898f\u5247", "\u6ce8\u91cd\u7d30\u7bc0"],
        "learning_style": "\u4f60\u9069\u5408\u7d50\u69cb\u5316\u3001\u6b65\u9a5f\u5316\u7684\u5b78\u7fd2\u3002\u8a73\u7d30\u7684\u7b46\u8a18\u3001\u6574\u7406\u8868\u683c\u3001\u5b9a\u671f\u8907\u7fd2\u6392\u7a0b\u90fd\u662f\u4f60\u7684\u5f37\u9805\u3002\u5efa\u8b70\u7528\u660e\u78ba\u7684\u6b65\u9a5f\u89e3\u984c\u3002",
        "interpersonal": "\u4f60\u662f\u53ef\u9760\u7684\u5718\u968a\u6210\u54e1\uff0c\u5225\u4eba\u77e5\u9053\u4ea4\u7d66\u4f60\u7684\u4efb\u52d9\u4e00\u5b9a\u6703\u88ab\u5b8c\u6210\u3002\u4f60\u53ef\u80fd\u4e0d\u559c\u6b61\u7a81\u7136\u7684\u8b8a\u5316\uff0c\u4f46\u9019\u4e5f\u4ee3\u8868\u4f60\u5f88\u7a69\u5b9a\u3002",
        "challenges": "\u53ef\u80fd\u904e\u65bc\u62d8\u6ce5\u65bc\u516c\u5f0f\u548c\u6b65\u9a5f\uff0c\u9047\u5230\u975e\u5178\u578b\u984c\u6642\u6703\u7dca\u5f35\u3002\u5efa\u8b70\u7df4\u7fd2\u300c\u63a5\u53d7\u4e0d\u78ba\u5b9a\u6027\u300d\uff0c\u5617\u8a66\u591a\u7a2e\u89e3\u6cd5\u3002",
        "famous_examples": ["\u5df4\u83f2\u7279 (Warren Buffett)", "\u5f35\u5fe0\u8b00"],
        "fields": ["\u6703\u8a08", "\u7cbe\u7b97", "\u8cc7\u6599\u5eab\u7ba1\u7406", "\u54c1\u8cea\u7ba1\u7406", "\u884c\u653f\u7ba1\u7406", "\u8edf\u9ad4\u6e2c\u8a66"],
    },
}


def _analyze(record: AssessmentRecord) -> dict:
    """Generate deep personality analysis from RIASEC scores."""
    scores = {"R": record.score_r, "I": record.score_i, "A": record.score_a,
              "S": record.score_s, "E": record.score_e, "C": record.score_c}
    max_possible = 25.0
    normalized = {PROFILES[k]["name"]: round((v / max_possible) * 100, 1) for k, v in scores.items()}

    sorted_dims = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    top3 = sorted_dims[:3]
    bottom2 = sorted_dims[-2:]

    primary = PROFILES[top3[0][0]]
    secondary = PROFILES[top3[1][0]]
    tertiary = PROFILES[top3[2][0]]

    # Combination insights
    combo_key = top3[0][0] + top3[1][0]
    combo_desc = f"\u4f60\u7684 {primary['name']}+{secondary['name']} \u7d44\u5408\u8868\u793a\u4f60\u65e2\u6709{primary['personality'][0]}\u7684\u7279\u8cea\uff0c\u53c8\u5177\u5099{secondary['personality'][0]}\u7684\u50be\u5411\u3002\u9019\u7a2e\u7d44\u5408\u5728{primary['fields'][0]}\u8207{secondary['fields'][0]}\u7684\u4ea4\u53c9\u9818\u57df\u7279\u5225\u6709\u512a\u52e2\u3002"

    study_recs = [
        f"\u4e3b\u8981\u5b78\u7fd2\u98a8\u683c\uff1a{primary['learning_style']}",
        f"\u8f14\u52a9\u7b56\u7565\uff1a{secondary['learning_style']}",
        f"\u5efa\u8b70\u6bcf\u9031\u5b89\u6392\u56fa\u5b9a\u7684\u300c\u6df1\u5ea6\u5b78\u7fd2\u6642\u9593\u300d\u8207\u300c\u5be6\u4f5c\u7df4\u7fd2\u6642\u9593\u300d",
        f"\u5c07{primary['name']}\u7684\u512a\u52e2\u61c9\u7528\u5728\u5b78\u7fd2\u4e2d\uff1a{primary['personality'][2]}",
        f"\u5617\u8a66\u8de8\u9818\u57df\u63a2\u7d22\uff1a{primary['fields'][0]} \u00d7 {secondary['fields'][1]}",
    ]

    return {
        "holland_code": record.holland_code,
        "combination_insight": combo_desc,
        "primary_type": {"key": top3[0][0], "name": primary["name"], "en": primary["en"],
                         "description": primary["core_description"], "color": primary["color"]},
        "secondary_type": {"key": top3[1][0], "name": secondary["name"], "en": secondary["en"],
                           "description": secondary["core_description"], "color": secondary["color"]},
        "tertiary_type": {"key": top3[2][0], "name": tertiary["name"], "en": tertiary["en"],
                          "description": tertiary["core_description"], "color": tertiary["color"]},
        "scores_normalized": normalized,
        "personality_traits": primary["personality"],
        "learning_style": primary["learning_style"],
        "interpersonal_style": primary["interpersonal"],
        "challenges": primary["challenges"],
        "suitable_fields": primary["fields"],
        "study_recommendations": study_recs,
        "career_directions": primary["fields"][:3] + secondary["fields"][:2],
        "strengths": primary["personality"][:3],
        "growth_areas": [
            f"\u53ef\u52a0\u5f37{PROFILES[bottom2[0][0]]['name']}\u7684\u80fd\u529b\uff1a{PROFILES[bottom2[0][0]]['core_description'][:30]}...",
            f"\u5617\u8a66{PROFILES[bottom2[1][0]]['name']}\u7684\u6d3b\u52d5\uff1a{PROFILES[bottom2[1][0]]['personality'][0]}",
        ],
        "famous_examples": primary["famous_examples"],
    }


@router.post("/submit", response_model=AssessmentResult)
def submit_assessment(data: AssessmentSubmit, db: Session = Depends(get_db)):
    record = AssessmentRecord(owner=db.info["owner"], 
        score_r=data.scores.get("R", 0),
        score_i=data.scores.get("I", 0),
        score_a=data.scores.get("A", 0),
        score_s=data.scores.get("S", 0),
        score_e=data.scores.get("E", 0),
        score_c=data.scores.get("C", 0),
        holland_code=data.holland_code,
        raw_answers=None,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.get("/history", response_model=List[AssessmentResult])
def get_assessment_history(db: Session = Depends(get_db)):
    return db.query(AssessmentRecord).filter_by(owner=db.info["owner"]).order_by(AssessmentRecord.created_at.desc()).all()


@router.get("/latest/analysis")
def get_latest_analysis(db: Session = Depends(get_db)):
    record = db.query(AssessmentRecord).filter_by(owner=db.info["owner"]).order_by(AssessmentRecord.created_at.desc()).first()
    if not record:
        return {"error": "\u5c1a\u7121\u6e2c\u9a57\u7d00\u9304"}
    total = db.query(AssessmentRecord).filter_by(owner=db.info["owner"]).count()
    analysis = _analyze(record)
    analysis["total_assessments"] = total
    return analysis


@router.get("/{record_id}/analysis")
def get_record_analysis(record_id: int, db: Session = Depends(get_db)):
    record = db.query(AssessmentRecord).filter_by(owner=db.info["owner"]).filter(AssessmentRecord.id == record_id).first()
    if not record:
        return {"error": "\u627e\u4e0d\u5230\u8a72\u7b46\u6e2c\u9a57\u7d00\u9304"}
    total = db.query(AssessmentRecord).filter_by(owner=db.info["owner"]).count()
    analysis = _analyze(record)
    analysis["total_assessments"] = total
    analysis["record_id"] = record.id
    analysis["created_at"] = record.created_at.isoformat() if record.created_at else None
    return analysis
