from typing import Iterable
from .models import Answer, Question
from django.db.models import Avg

def score_from_answer_value(answer_value):
    """
    Map an answer_value to a numeric score on 1-5.
    - If numeric string, convert and cap to 1-5
    - If yes/no: yes=5, no=1
    - else: neutral=3
    """
    try:
        v = float(answer_value)
        if v < 1: v = 1
        if v > 5: v = 5
        return v
    except Exception:
        s = str(answer_value).strip().lower()
        if s in ("yes","y","true","t"):
            return 5.0
        if s in ("no","n","false","f"):
            return 1.0
        return 3.0


def calculate_inherent_risk(submission):
    answers = Answer.objects.select_related("question_id").filter(submission_id=submission.id)

    total_weight = 0
    total_score = 0

    for ans in answers:
        weight = ans.question_id.risk_weight
        score = score_from_answer_value(ans.answer_value)
        total_weight += weight
        total_score += (score * weight)

    if total_weight == 0:
        return 0

    return round(total_score / total_weight, 2)


def apply_conditional_adjustments(inherent_score, submission):
    for a in submission.answers.select_related("question_id").all():
        if a.question_id.risk_weight >= 4:
            if score_from_answer_value(a.answer_value) >= 4.5:
                inherent_score += 0.5
                break
    return round(inherent_score, 2)


def trend_for_vendor(vendor):
    """
    Return time-ordered inherent_risk_score list for a vendor's submissions.
    """
    subs = vendor.submissions.order_by("submitted_at").values("submitted_at","inherent_risk_score","final_risk_score")
    return list(subs)
