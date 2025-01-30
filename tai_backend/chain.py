import operator
import logging

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from typing import List, Optional, TypedDict, Union
from langgraph.graph import END, StateGraph 
from langgraph.graph.graph import CompiledGraph
from langchain_core.runnables import RunnableConfig
from langchain.output_parsers.openai_tools import JsonOutputToolsParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_openai import ChatOpenAI
from langchain_core.messages import BaseMessage, FunctionMessage
from typing import Literal, TypedDict, Annotated, Sequence
from langchain_google_genai import ChatGoogleGenerativeAI

from tai_backend.tools.market_analysis.tool import analyze_markets
from tai_backend.tools.portfolio_manager.tool import manage_portfolio
from tai_backend.tools.price_fetcher.tool import fetch_latest_ticker_price
from tai_backend.tools.risk_assessment.tool import assess_risk
from tai_backend.tools.technical_analyzer.tool import perform_technical_analysis
from tai_backend.tools.trade_executor.tool import execute_trade
# TODO add backtesting tool

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class GenerativeUIState(TypedDict, total=False):
    input: Annotated[Sequence[BaseMessage], operator.add]#HumanMessage | str
    #result: List[Union[HumanMessage, AIMessage, SystemMessage]]
    result:Optional[str]
    """Plan text response if no tool was used"""
    tool_calls: Optional[List[dict]]
    """A list of parsed tool calls"""
    tool_result: Optional[dict]
    """The result of the tool call"""
    #messages: Annotated[Sequence[BaseMessage], operator.add]

def invoke_model(state: GenerativeUIState, config: RunnableConfig) -> GenerativeUIState:
    """Invokes the model with user input and determines the next step."""
    try:
        logger.info("Invoking model with user input.")
        tools_parser = JsonOutputToolsParser()
        initial_prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "You are a helpful assistant. You're provided a list of tools and an nput from the user.\n"
                    + "Your job is to determine whether or not you have a tool which can handle the user's input or respond with plain text.\n"
                    + "If the user question is outside of the scope of the tools at your  disposal, politely tell the user that you do not have access to\n"
                    + "that information and suggest their next steps"
                ),
                MessagesPlaceholder(variable_name="input")
            ]
        )
        
        llm = ChatGoogleGenerativeAI(model='gemini-pro', temperature=0.9, max_tokens=2048, streaming=True)

        model = ChatOpenAI(
            model="gpt-4o-mini", 
            temperature=0.7, 
            streaming=True
        )
        
        tools = [fetch_latest_ticker_price, analyze_markets, perform_technical_analysis, assess_risk, manage_portfolio, execute_trade]
        model_with_tools = model.bind_tools(tools)
        chain = initial_prompt | model_with_tools
        
        result = chain.invoke({"input": state['input']}, config)
        
        if not isinstance(result, AIMessage):
            raise ValueError("Invalid result from model. Expected Ai message.")

        if isinstance(result.tool_calls, list) and len(result.tool_calls) > 0:
            logger.info("Model decided to invoke tools.")
            parsed_tools = tools_parser.invoke(result, config)
            return {"tool_calls":  parsed_tools}
        else:
            logger.info("Model returned a plain text response.")
            return {"result": str(result.content)}
    except Exception as e:
        logger.error(f"Error in invoke_model: {str(e)}", exc_info=True)
        return {"result": f"An error occurred: {str(e)}"}
    
def invoke_tools(state: GenerativeUIState) -> GenerativeUIState:
    """Executes the tool based on the model's decision."""
    try:
        tools_map = {
            "market-analyzer": analyze_markets,
            "portfolio-manager": manage_portfolio,
            "get-ticker-price": fetch_latest_ticker_price,
            "risk-assesser": assess_risk,
            "technical-analyzer": perform_technical_analysis,
            "trade-axecutor": execute_trade
        }
        
        if state['tool_calls'] is not None:
            tool = state['tool_calls'][0]
            selected_tool = tools_map[tool['type']]
            
            logger.info(f"Invoking tool: {selected_tool}")
            return {"tool_result": selected_tool.invoke(tool['args'])}
        else:
            raise ValueError("No tool calls found in state")
    except Exception as e:
        logger.error(f"Error in invoke_tools: {str(e)}", exc_info=True)
        return {"result": f"An error occurred: {str(e)}"}

def invoke_tools_or_return(state: GenerativeUIState) -> str:
    """Determines whether to invoke tools or return the result."""
    try:
        if "result" in state and isinstance(state['result'], str):
            logger.info("Returning final result.")
            return END
        elif "tool_calls" in state and isinstance(state['tool_calls'], list):
            logger.info("Proceeding to tool invocation.")
            return "invoke_tools"
        else:
            raise ValueError("Invalid state, no result or tool calls found.")
    except Exception as e:
        logger.error(f"Error in determine_next_step: {str(e)}", exc_info=True)
        return f"An error occurred: {str(e)}"

def create_graph() -> CompiledGraph:
    workflow = StateGraph(GenerativeUIState)
    
    workflow.add_node("invoke_model", invoke_model)
    workflow.add_node("invoke_tools", invoke_tools)
    workflow.add_conditional_edges("invoke_model", invoke_tools_or_return)
    workflow.set_entry_point("invoke_model")
    workflow.set_finish_point("invoke_tools")
    
    graph = workflow.compile()
    return graph

