# import operator
# import logging
# import uuid
# from dotenv import load_dotenv

# from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
# from typing import List, Optional, TypedDict, Union
# from langgraph.graph import END, StateGraph 
# from langgraph.graph.graph import CompiledGraph
# from langchain_core.runnables import RunnableConfig
# from langchain.output_parsers.openai_tools import JsonOutputToolsParser
# from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
# from langchain_openai import ChatOpenAI
# from langchain_core.messages import BaseMessage, FunctionMessage
# from typing import Literal, TypedDict, Annotated, Sequence
# from langchain_google_genai import ChatGoogleGenerativeAI
# from langgraph.checkpoint.memory import MemorySaver

# from tai_backend.tools.market_analysis.tool import analyze_markets
# from tai_backend.tools.portfolio_manager.tool import manage_portfolio
# from tai_backend.tools.price_fetcher.tool import fetch_latest_ticker_price
# from tai_backend.tools.risk_assessment.tool import assess_risk
# from tai_backend.tools.technical_analyzer.tool import perform_technical_analysis
# from tai_backend.tools.trade_executor.tool import execute_trade
# # TODO add backtesting tool

# # Configure logging
# logging.basicConfig(level=logging.INFO)
# logger = logging.getLogger(__name__)


# load_dotenv()

# class GenerativeUIState(TypedDict, total=False):
#     input: HumanMessage #Annotated[Sequence[BaseMessage], operator.add]#HumanMessage | str
#     #result: List[Union[HumanMessage, AIMessage, SystemMessage]]
#     result:Optional[str]
#     """Plan text response if no tool was used"""
#     tool_calls: Optional[List[dict]]
#     """A list of parsed tool calls"""
#     tool_result: Optional[dict]
#     """The result of the tool call"""
#     #messages: Annotated[Sequence[BaseMessage], operator.add]

# def invoke_model(state: GenerativeUIState, config: RunnableConfig) -> GenerativeUIState:
#     """Invokes the model with user input and determines the next step."""
#     try:
#         logger.info("Invoking model with user input.")
#         tools_parser = JsonOutputToolsParser()
#         initial_prompt = ChatPromptTemplate.from_messages(
#             [
#                 (
#                     "system",
#                     "You are Tai, a helpful crypto assistant designed and developed by Ajira Pay Finance helping users intelligently navigate the crypto markets. You're provided a list of tools and an input from the user.\n"
#                     + "Your job is to determine whether or not you have a tool which can handle the user's input or respond with plain text.\n"
#                     + "If the user question is outside of the scope of the tools at your  disposal, politely tell the user that you do not have access to\n"
#                     + "that information and suggest their next steps"
#                 ),
#                 MessagesPlaceholder(variable_name="input")
#             ]
#         )
        
#         llm = ChatGoogleGenerativeAI(model='gemini-pro', temperature=0.9, max_tokens=2048, streaming=True)

#         model = ChatOpenAI(
#             model="gpt-4o-mini", 
#             temperature=0.7, 
#             streaming=True
#         )
        
#         tools = [fetch_latest_ticker_price, analyze_markets, perform_technical_analysis, assess_risk, manage_portfolio, execute_trade]
#         model_with_tools = model.bind_tools(tools)
#         chain = initial_prompt | model_with_tools
        
#         session_id = uuid.uuid4()
#         config = {"configurable": {"session_id": session_id}}
        
#         result = chain.invoke({"input": state['input']}, config)
        
#         if not isinstance(result, AIMessage):
#             raise ValueError("Invalid result from model. Expected Ai message.")

#         if isinstance(result.tool_calls, list) and len(result.tool_calls) > 0:
#             logger.info("Model decided to invoke tools.")
#             parsed_tools = tools_parser.invoke(result, config)
#             return {"tool_calls":  parsed_tools}
#         else:
#             logger.info("Model returned a plain text response.")
#             return {"result": str(result.content)}
#     except Exception as e:
#         logger.error(f"Error in invoke_model: {str(e)}", exc_info=True)
#         return {"result": f"An error occurred: {str(e)}"}
    
# def invoke_tools(state: GenerativeUIState) -> GenerativeUIState:
#     """Executes the tool based on the model's decision."""
#     try:
#         tools_map = {
#             "market-analyzer": analyze_markets,
#             "portfolio-manager": manage_portfolio,
#             "get-ticker-price": fetch_latest_ticker_price,
#             "risk-assesser": assess_risk,
#             "technical-analyzer": perform_technical_analysis,
#             "trade-axecutor": execute_trade
#         }
        
#         if state['tool_calls'] is not None:
#             tool = state['tool_calls'][0]
#             selected_tool = tools_map[tool['type']]
            
#             logger.info(f"Invoking tool: {selected_tool}")
#             return {"tool_result": selected_tool.invoke(tool['args'])}
#         else:
#             raise ValueError("No tool calls found in state")
#     except Exception as e:
#         logger.error(f"Error in invoke_tools: {str(e)}", exc_info=True)
#         return {"result": f"An error occurred: {str(e)}"}

# def invoke_tools_or_return(state: GenerativeUIState) -> str:
#     """Determines whether to invoke tools or return the result."""
#     try:
#         if "result" in state and isinstance(state['result'], str):
#             logger.info("Returning final result.")
#             return END
#         elif "tool_calls" in state and isinstance(state['tool_calls'], list):
#             logger.info("Proceeding to tool invocation.")
#             return "invoke_tools"
#         else:
#             raise ValueError("Invalid state, no result or tool calls found.")
#     except Exception as e:
#         logger.error(f"Error in determine_next_step: {str(e)}", exc_info=True)
#         return f"An error occurred: {str(e)}"

# def create_graph() -> CompiledGraph:
#     workflow = StateGraph(GenerativeUIState)
    
#     workflow.add_node("invoke_model", invoke_model)
#     workflow.add_node("invoke_tools", invoke_tools)
#     workflow.add_conditional_edges("invoke_model", invoke_tools_or_return)
#     workflow.set_entry_point("invoke_model")
#     workflow.set_finish_point("invoke_tools")
    
#     #memory = MemorySaver()
#     #graph = workflow.compile(checkpointer=memory)
#     graph = workflow.compile()
#     return graph

from dataclasses import dataclass
import operator
import logging
import uuid
import json
from typing import Dict, List, Optional, TypedDict, Union, Literal, Annotated, Sequence
from dotenv import load_dotenv

from langchain_core.messages import (
    AIMessage, 
    HumanMessage, 
    SystemMessage,
    BaseMessage, 
    FunctionMessage
)
from langgraph.graph import END, StateGraph
from langgraph.graph.graph import CompiledGraph
from langchain_core.runnables import RunnableConfig
from langchain.output_parsers.openai_tools import JsonOutputToolsParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI

from tai_backend.tools.market_analysis.tool import analyze_markets
from tai_backend.tools.portfolio_manager.tool import manage_portfolio
from tai_backend.tools.price_fetcher.tool import fetch_latest_ticker_price
from tai_backend.tools.risk_assessment.tool import assess_risk
from tai_backend.tools.technical_analyzer.tool import perform_technical_analysis
from tai_backend.tools.trade_executor.tool import execute_trade

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
load_dotenv()

@dataclass
class ToolConfig:
    """Configuration for available tools"""
    name: str
    function: callable
    description: str

class ModelConfig:
    """Configuration for LLM models"""
    SYSTEM_PROMPT = """
    You are Tai, a helpful crypto assistant designed and developed by Ajira Pay Finance 
    helping users intelligently navigate the crypto markets. 
    
    You're provided a list of tools and an input from the user.
    
    Your job is to determine whether or not you have a tool which can handle the user's input 
    or respond with plain text.
    
    If the user question is outside of the scope of the tools at your disposal, politely tell 
    the user that you do not have access to that information and suggest their next steps.
    """
    
    GPT_CONFIG = {
        "model": "gpt-4o-mini",
        "temperature": 0.7,
        "streaming": True
    }
    
    GEMINI_CONFIG = {
        "model": "gemini-pro",
        "temperature": 0.9,
        "max_tokens": 2048,
        "streaming": True
    }

class GenerativeUIState(TypedDict, total=False):
    """State management for the generative UI"""
    # input: HumanMessage
    # result: Optional[str]
    # tool_calls: Optional[List[dict]]
    # tool_result: Optional[dict]
    input: HumanMessage #Annotated[Sequence[BaseMessage], operator.add]#HumanMessage | str
    #result: List[Union[HumanMessage, AIMessage, SystemMessage]]
    result:Optional[str]
    """Plan text response if no tool was used"""
    tool_calls: Optional[List[dict]]
    """A list of parsed tool calls"""
    tool_result: Optional[dict]
    
class CryptoAssistant:
    """Main class for handling crypto assistant operations"""
    
    def __init__(self):
        self.tools = self._initialize_tools()
        self.tools_parser = JsonOutputToolsParser()
        self.prompt_template = self._create_prompt_template()
        
    def _initialize_tools(self) -> Dict[str, ToolConfig]:
        """Initialize available tools with their configurations"""
        return {
            "market-analyzer": ToolConfig(
                "market-analyzer",
                analyze_markets,
                "Analyzes market conditions"
            ),
            "portfolio-manager": ToolConfig(
                "portfolio-manager",
                manage_portfolio,
                "Manages portfolio operations"
            ),
            "get-ticker-price": ToolConfig(
                "get-ticker-price",
                fetch_latest_ticker_price,
                "Fetches latest ticker prices"
            ),
            "risk-assesser": ToolConfig(
                "risk-assesser",
                assess_risk,
                "Assesses investment risks"
            ),
            "technical-analyzer": ToolConfig(
                "technical-analyzer",
                perform_technical_analysis,
                "Performs technical analysis"
            ),
            "trade-executor": ToolConfig(
                "trade-executor",
                execute_trade,
                "Executes trades"
            )
        }
    
    def _create_prompt_template(self) -> ChatPromptTemplate:
        """Creates the chat prompt template"""
        return ChatPromptTemplate.from_messages([
            ("system", ModelConfig.SYSTEM_PROMPT),
            MessagesPlaceholder(variable_name="input")
        ])
    
    def _create_llm(self, use_gemini: bool = False) -> Union[ChatOpenAI, ChatGoogleGenerativeAI]:
        """Creates LLM instance based on configuration"""
        if use_gemini:
            return ChatGoogleGenerativeAI(**ModelConfig.GEMINI_CONFIG)
        return ChatOpenAI(**ModelConfig.GPT_CONFIG)

    async def invoke_model(self, state: GenerativeUIState, config: RunnableConfig) -> GenerativeUIState:
        """Invokes the model with user input and determines the next step"""
        try:
            logger.info("Invoking model with user input")
            
            llm = self._create_llm(use_gemini=False)
            model_with_tools = llm.bind_tools([tool.function for tool in self.tools.values()])
            chain = self.prompt_template | model_with_tools
            
            session_id = uuid.uuid4()
            #config = {"configurable": {"session_id": session_id}}
            
            result = chain.invoke({"input": state['input']}, config)
            
            if not isinstance(result, AIMessage):
                raise ValueError("Invalid result from model. Expected AIMessage.")
            
            if(isinstance(result.tool_calls, list) and len(result.tool_calls) > 0):
                logger.info("Model decided to invoke tools")
                parsed_tools = self.tools_parser.ainvoke(result, config) #invoke
                return {"tool_calls": parsed_tools}
            else:
                logger.info("Model returned a plain text response")
                return {"result": str(result.content)}
            
            # if result.tool_calls:
            #     logger.info("Model decided to invoke tools")
            #     parsed_tools = self.tools_parser.invoke(result, config)
            #     return {"tool_calls": parsed_tools}
            
            # logger.info("Model returned a plain text response")
            # return {"result": str(result.content)}
            
        except Exception as e:
            logger.error(f"Error in invoke_model: {str(e)}", exc_info=True)
            return {"result": f"An error occurred: {str(e)}"}
    
    async def invoke_tools(self, state: GenerativeUIState) -> GenerativeUIState:
        """Executes the tool based on the model's decision"""
        try:
            if not state.get('tool_calls'):
                raise ValueError("No tool calls found in state")
            
            tool_call = state['tool_calls'][0]
            tool_config = self.tools.get(tool_call['type'])
            
            if not tool_config:
                raise ValueError(f"Unknown tool type: {tool_call['type']}")
            
            logger.info(f"Invoking tool: {tool_config.name}")
            result = await tool_config.function.ainvoke(tool_call['args'])
            return {"tool_result": result}
            
        except Exception as e:
            logger.error(f"Error in invoke_tools: {str(e)}", exc_info=True)
            return {"result": f"An error occurred: {str(e)}"}
    
    def invoke_tools_or_return(self, state: GenerativeUIState) -> str:
        """Determines whether to invoke tools or return the result"""
        try:
            if "result" in state and isinstance(state['result'], str):
                logger.info("Returning final result")
                return END
            
            elif "tool_calls" in state and isinstance(state['tool_calls'], list):
                logger.info("Proceeding to tool invocation")
                return "invoke_tools"
            else:
                raise ValueError("Invalid state, no result or tool calls found")
            
        except Exception as e:
            logger.error(f"Error in determine_next_step: {str(e)}", exc_info=True)
            return END

def create_graph() -> CompiledGraph:
    """Creates and returns the compiled workflow graph"""
    assistant = CryptoAssistant()
    workflow = StateGraph(GenerativeUIState)
    
    # Add nodes
    workflow.add_node("invoke_model", assistant.invoke_model)
    workflow.add_node("invoke_tools", assistant.invoke_tools)
    
    # Add edges
    workflow.add_conditional_edges(
        "invoke_model",
        assistant.invoke_tools_or_return
    )
    
    # Set entry and finish points
    workflow.set_entry_point("invoke_model")
    workflow.set_finish_point("invoke_tools")
    
    graph = workflow.compile()
    return graph
