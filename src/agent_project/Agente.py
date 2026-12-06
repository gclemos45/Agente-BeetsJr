from typing import TypedDict

from langgraph.graph import END, START, StateGraph, MessagesState
from langgraph.messages import HumanMessage

class AgentState(MessagesState):
    pass