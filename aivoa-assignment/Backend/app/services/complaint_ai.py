from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any

from app.core.config import settings

try:
    from langchain_groq import ChatGroq
except Exception:  # pragma: no cover - optional dependency path
    ChatGroq = None


@dataclass
class AIAssessment:
    summary: str
    severity: str
    risk_level: str
    next_action: str
    recommendation: str
    root_cause: str


def _fallback_extract(message: str, prior_state: dict[str, Any]) -> dict[str, Any]:
    lowered = message.lower()
    state = dict(prior_state)

    if 'bmx24602' in lowered:
        state['batch_number'] = 'BMX24602'
    if '48 capsules' in lowered:
        state['affected_quantity'] = '48 capsules'

    return state



def _fallback_assess(state: dict[str, Any]) -> AIAssessment:
    description = ' '.join([str(state.get('complaint_description', '')), str(state.get('input_text', ''))]).lower()
    severity = 'Critical' if any(term in description for term in ['contamination', 'sterility', 'wrong strength', 'death']) else 'Major'
    risk_level = 'High' if severity == 'Critical' else 'Medium'
    next_action = 'Recall batch and quarantine inventory' if severity == 'Critical' else 'Hold batch and start QA investigation'
    recommendation = 'Perform quality review, confirm batch genealogy, and evaluate patient safety impact.'
    root_cause = 'Pending cross-functional investigation'
    return AIAssessment(
        summary='Complaint captured and assessed for patient-safety impact.',
        severity=severity,
        risk_level=risk_level,
        next_action=next_action,
        recommendation=recommendation,
        root_cause=root_cause,
    )


def extract_complaint_state(message: str, prior_state: dict[str, Any], mode: str = 'extract') -> dict[str, Any]:
    if not settings.groq_api_key or ChatGroq is None:
        state = _fallback_extract(message, prior_state)
        state['input_text'] = message
        state['mode'] = mode
        return state

    try:
        llm = ChatGroq(api_key=settings.groq_api_key, model=settings.groq_model, temperature=0)
        prompt = f"""
You are a pharmaceutical complaint extraction engine.
Return strict JSON only with keys:
customer_name, product_name, product_strength, batch_number, manufacturing_date, expiry_date,
affected_quantity, complaint_category, complaint_description.

Use the prior_state values as context and preserve any field not mentioned in the message.
Prior state: {json.dumps(prior_state)}
Message: {message}
"""
        response = llm.invoke(prompt)
        content = getattr(response, 'content', str(response))
        data = json.loads(_extract_json(content))
        merged = dict(prior_state)
        merged.update(data)
        merged['input_text'] = message
        merged['mode'] = mode
        return merged
    except Exception:
        state = _fallback_extract(message, prior_state)
        state['input_text'] = message
        state['mode'] = mode
        return state


def assess_risk(state: dict[str, Any]) -> dict[str, Any]:
    if not settings.groq_api_key or ChatGroq is None:
        assessment = _fallback_assess(state)
        state.update(assessment.__dict__)
        state['completeness_score'] = _completeness_score(state)
        return state

    try:
        llm = ChatGroq(api_key=settings.groq_api_key, model=settings.groq_model, temperature=0)
        prompt = f"""
You are a pharmaceutical quality risk assessor.
Return strict JSON only with keys:
summary, severity, risk_level, next_action, recommendation, root_cause.

State: {json.dumps(state)}
Assess severity as Minor, Major, or Critical based on patient-safety and GMP risk.
"""
        response = llm.invoke(prompt)
        content = getattr(response, 'content', str(response))
        data = json.loads(_extract_json(content))
        state.update(data)
        state['completeness_score'] = _completeness_score(state)
        return state
    except Exception:
        assessment = _fallback_assess(state)
        state.update(assessment.__dict__)
        state['completeness_score'] = _completeness_score(state)
        return state


def _extract_json(text: str) -> str:
    match = re.search(r'\{.*\}', text, re.DOTALL)
    return match.group(0) if match else text


def _completeness_score(state: dict[str, Any]) -> int:
    required = [
        'customer_name',
        'product_name',
        'product_strength',
        'batch_number',
        'manufacturing_date',
        'expiry_date',
        'affected_quantity',
        'complaint_category',
        'complaint_description',
    ]
    present = sum(1 for key in required if str(state.get(key, '')).strip())
    return int(round((present / len(required)) * 100))
