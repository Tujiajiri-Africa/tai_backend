from langchain_core.messages import AIMessage, HumanMessage
from typing import List, Optional, TypedDict
from langgraph.graph import END, StateGraph, CompiledGraph # type: ignore
from langchain_core.runnables import RunnableConfig
from langchain.output_parsers.openai_tools import JsonOutputToolsParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

class GenerativeUIState(TypedDict, total=False):
    input: HumanMessage
    result: Optional[str] 
    """Plan text response if no tool was used"""
    tool_calls: Optional[List[dict]]
    """A list of parsed tool calls"""
    tool_result: Optional[dict]
    """The result of the tool call"""

def invoke_model(state: GenerativeUIState, config: RunnableConfig) -> GenerativeUIState:
    tools_parser = JsonOutputToolsParser()
    initial_prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You are a helpful assistant. You're provided a list of tools and an nput from the user.\n"
                + "Your job is to determine whether or not you have a tool which can handle the user's input or respond with plain text."
            ),
            MessagesPlaceholder("input")
        ]
    )

def invoke_tools():
    pass

def invoke_tools_or_return():
    pass

def create_graph() ->CompiledGraph:
    workflow = StateGraph(GenerativeUIState)
    
    workflow.add_node("invoke_model", invoke_model)
    workflow.add_node("invoke_tools", invoke_tools)
    workflow.add_conditional_edges("invoke_model", invoke_tools_or_return)
    workflow.set_entry_point("invoke_model")
    workflow.set_finish_point("invoke_tools")
    
    graph = workflow.compile()
    return graph

