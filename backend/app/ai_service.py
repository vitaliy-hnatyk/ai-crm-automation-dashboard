from __future__ import annotations

from textwrap import shorten

from app.models import Activity, Deal, Lead

HIGH_INTENT_WORDS = ["demo", "pricing", "price", "budget", "urgent", "buy", "contract", "proposal", "automation"]
POSITIVE_WORDS = ["interested", "excited", "ready", "positive", "approved", "like", "love"]
NEGATIVE_WORDS = ["not interested", "expensive", "delay", "blocked", "angry", "cancel", "problem"]


def score_lead(lead: Lead) -> dict:
    text = f"{lead.source} {lead.status} {lead.priority} {lead.notes}".lower()
    score = 45
    reasons: list[str] = []

    if lead.source.lower() in {"website", "referral", "linkedin"}:
        score += 10
        reasons.append("High-intent source")

    matched_words = [word for word in HIGH_INTENT_WORDS if word in text]
    if matched_words:
        score += min(35, 8 * len(matched_words))
        reasons.append(f"Strong interest keywords detected: {', '.join(matched_words[:4])}")

    if lead.status in {"new", "contacted", "qualified"}:
        score += 8
        reasons.append("Lead is active in the sales process")

    if lead.priority == "high":
        score += 8
        reasons.append("Marked as high priority")

    score = max(0, min(100, score))
    priority = "high" if score >= 75 else "medium" if score >= 45 else "low"

    if not reasons:
        reasons.append("Basic lead profile available")

    return {
        "lead_id": lead.id,
        "score": score,
        "priority": priority,
        "confidence": 0.82 if score >= 75 else 0.68,
        "reasons": reasons,
    }


def summarize_activity(activity: Activity) -> dict:
    body = activity.body or activity.subject
    lower = body.lower()
    if any(word in lower for word in NEGATIVE_WORDS):
        sentiment = "negative"
    elif any(word in lower for word in POSITIVE_WORDS):
        sentiment = "positive"
    else:
        sentiment = "neutral"

    summary = shorten(body.replace("\n", " "), width=180, placeholder="...")
    if not summary:
        summary = f"{activity.type.title()} activity logged: {activity.subject}."

    next_actions = ["Review customer context", "Create a follow-up task"]
    if "pricing" in lower or "price" in lower:
        next_actions.insert(0, "Send pricing details")
    if "demo" in lower:
        next_actions.insert(0, "Schedule or confirm product demo")
    if sentiment == "negative":
        next_actions.insert(0, "Escalate customer concern")

    return {
        "activity_id": activity.id,
        "summary": summary,
        "sentiment": sentiment,
        "intent": "purchase_evaluation" if any(w in lower for w in ["pricing", "demo", "proposal"]) else "general_follow_up",
        "next_actions": next_actions[:4],
    }


def draft_email(lead: Lead | None, purpose: str, tone: str, extra_context: str) -> dict:
    lead_context = "your CRM automation goals"
    if lead and lead.notes:
        lead_context = shorten(lead.notes, width=90, placeholder="...")

    subject_map = {
        "follow_up_after_demo": "Following up on your CRM automation demo",
        "pricing": "CRM automation pricing details",
        "proposal": "Next steps for your CRM automation proposal",
    }
    subject = subject_map.get(purpose, "Following up on CRM automation")

    greeting = "Hi there,"
    tone_line = "I wanted to follow up professionally and share the next best step."
    if tone.lower() == "friendly":
        tone_line = "I wanted to quickly follow up and keep things moving."
    elif tone.lower() == "concise":
        tone_line = "Here is a quick follow-up with the next step."

    body = f"""{greeting}

{tone_line}

Based on our notes around {lead_context}, I think the best next step is to review the automation workflow, confirm your priorities, and decide whether a short demo or pricing review would be helpful.

{extra_context.strip() if extra_context else "Let me know what time works best for you."}

Best,
Sales Team"""

    return {"subject": subject, "body": body}


def recommend_next_action(deal: Deal) -> dict:
    stage_actions = {
        "discovery": "Schedule a needs assessment call",
        "demo": "Send demo recap and answer technical questions",
        "proposal": "Send proposal follow-up and confirm decision timeline",
        "negotiation": "Review pricing concerns and confirm final terms",
        "won": "Start onboarding handoff",
        "lost": "Log lost reason and schedule nurture follow-up",
    }
    action = stage_actions.get(deal.stage, "Create a follow-up task")
    reason = f"Deal is currently in the {deal.stage} stage with {deal.probability}% probability."
    priority = "high" if deal.value >= 10000 or deal.probability >= 60 else "medium"

    return {
        "deal_id": deal.id,
        "recommended_action": action,
        "reason": reason,
        "suggested_task": {
            "title": action,
            "priority": priority,
            "deal_id": deal.id,
        },
    }
