from __future__ import annotations

from copy import deepcopy

from langgraph.graph import END, StateGraph

from app.services.complaint_ai import assess_risk, extract_complaint_state
from app.schemas.complaint import ComplaintState


class GraphState(ComplaintState):
    input_text: str = ''
    mode: str = 'chat'


def input_router(state: GraphState) -> GraphState:
    text = state.input_text.lower()
    if state.mode == 'upload' or text.endswith('.pdf') or text.endswith('.eml') or 'attach' in text:
        state.mode = 'upload'
    elif any(token in text for token in ['sorry', 'correction', 'update', 'change', 'batch number', 'quantity']):
        state.mode = 'update'
    else:
        state.mode = 'extract'
    return state


def complaint_extraction(state: GraphState) -> GraphState:
    merged = extract_complaint_state(state.input_text, state.model_dump(), mode='extract')
    return GraphState(**merged)


def document_extraction(state: GraphState) -> GraphState:
    merged = extract_complaint_state(state.input_text, state.model_dump(), mode='upload')
    return GraphState(**merged)


def complaint_update(state: GraphState) -> GraphState:
    merged = extract_complaint_state(state.input_text, state.model_dump(), mode='update')
    return GraphState(**merged)


def risk_assessment(state: GraphState) -> GraphState:
    assessed = assess_risk(state.model_dump())
    return GraphState(**assessed)


def response_formatter(state: GraphState) -> GraphState:
    return deepcopy(state)


def build_graph():
    workflow = StateGraph(GraphState)
    workflow.add_node('input_router', input_router)
    workflow.add_node('complaint_extraction', complaint_extraction)
    workflow.add_node('document_extraction', document_extraction)
    workflow.add_node('complaint_update', complaint_update)
    workflow.add_node('risk_assessment', risk_assessment)
    workflow.add_node('response_formatter', response_formatter)

    workflow.set_entry_point('input_router')
    workflow.add_conditional_edges(
        'input_router',
        lambda state: state.mode,
        {
            'extract': 'complaint_extraction',
            'upload': 'document_extraction',
            'update': 'complaint_update',
        },
    )
    workflow.add_edge('complaint_extraction', 'risk_assessment')
    workflow.add_edge('document_extraction', 'risk_assessment')
    workflow.add_edge('complaint_update', 'risk_assessment')
    workflow.add_edge('risk_assessment', 'response_formatter')
    workflow.add_edge('response_formatter', END)
    return workflow.compile()
