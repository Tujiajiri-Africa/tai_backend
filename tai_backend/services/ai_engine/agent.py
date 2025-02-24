from langchain.agents import Tool, AgentExecutor
from langchain.chains import LLMChain
from langchain.chat_models import ChatOpenAI
from langchain.prompts import ChatPromptTemplate

class TradingAgent:
    def __init__(self):
        self.llm = ChatOpenAI(
            model_name="gpt-4-turbo-preview",
            temperature=0.1
        )
        
    def create_strategy_analyzer(self):
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are an expert crypto trading strategy analyzer."),
            ("user", "{market_data}\n{strategy_params}\nAnalyze this trading scenario.")
        ])
        
        return LLMChain(llm=self.llm, prompt=prompt)
    
    def create_risk_manager(self):
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are an expert in trading risk management."),
            ("user", "{position_data}\n{market_conditions}\nAssess risk and provide recommendations.")
        ])
        
        return LLMChain(llm=self.llm, prompt=prompt)