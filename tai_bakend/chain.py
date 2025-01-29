from langchain_core.messages import AIMessage, HumanMessage
from typing import List, Optional, TypedDict
from langgraph.graph import END, StateGraph, CompiledGraph # type: ignore
from langchain_core.runnables import RunnableConfig
from langchain.output_parsers.openai_tools import JsonOutputToolsParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_openai import ChatOpenAI

from tai_bakend.tools.market_analysis import analyze_markets
from tai_bakend.tools.portfolio_manager import manage_portfolio
from tai_bakend.tools.price_fetcher import fetch_latest_ticker_price
from tai_bakend.tools.risk_assessment import assess_risk
from tai_bakend.tools.technical_analyzer import perform_technical_analysis
from tai_bakend.tools.trade_executor import execute_trade
# TODO add backtesting tool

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

    model = ChatOpenAI(
        model="gpt-4o", 
        temperature=0, 
        streaming=True
    )
    
    tools = [fetch_latest_ticker_price, analyze_markets, perform_technical_analysis, assess_risk, manage_portfolio, execute_trade]
    model_with_tools = model.bind_tools(tools)
    chain = initial_prompt | model_with_tools
    
    result = chain.invoke({"input": state['input']}, config)
    
    if not isinstance(result, AIMessage):
        raise ValueError("Invalid result from model. Expected Ai message.")

    if isinstance(result.tool_calls, list) and len(result.tool_calls) > 0:
        parsed_tools = tools_parser.invoke(result, config)
        return {"tool_calls":  parsed_tools}
    else:
        return {"result": str(result.content)}
    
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

