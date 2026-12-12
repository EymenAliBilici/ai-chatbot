import asyncio
import operator
from typing import Annotated, TypedDict

from langchain_core.messages import AnyMessage, HumanMessage, SystemMessage, ToolMessage
from langgraph.graph import END, StateGraph 

from src.core.agent.tools.rag_tool import RagTool
from src.core.agent.tools.search_tool import SearchTool
from src.core.agent.prompts import Prompts
from src.core.config.models import Models
from src.core.rag.document_summariser import Summariser


class AgentState(TypedDict):
    messages : Annotated[list[AnyMessage] , operator.add]


class Agent:

    def __init__(self):
        promptclass = Prompts()
        summaryclass = Summariser()

        self.summary = summaryclass.get_summary()
        self.prompt = promptclass.SYSTEM_PROMPT.format(context=self.summary)


        model = Models.LLM()
        self.search_tool = SearchTool.tavily_search_tool()
        self.retriever_tool = RagTool.get_rag_tool()

        tools = [self.retriever_tool , self.search_tool]
        self.tools = {f.name : f for f in tools}
        self.model = model.bind_tools(tools)

        graph = StateGraph(AgentState)
        graph.add_node("llm" , self.call_ai)
        graph.add_node("action" , self.take_an_action)
        graph.add_conditional_edges(
            "llm",
            self.exists_action,
            {True : "action" , False : END}
        )
        graph.add_edge("action" , "llm")
        graph.set_entry_point("llm")
        self.graph = graph.compile()


    def exists_action(self , state : AgentState):
        result = state['messages'][-1]
        return len(result.tool_calls) > 0


    async def take_an_action(self , state : AgentState):
        last_message = state['messages'][-1]
        tool_calls = last_message.tool_calls

        async def _run_tool(t):
            tool_id = t["id"]
            tool_name = t["name"]
            tool_args = t["args"]

            print(f"Calling Tool : {tool_name}")
            selected_tool = self.tools[tool_name]
            tool_result = await selected_tool.ainvoke(tool_args)

            return ToolMessage(
                name=tool_name,
                tool_call_id=tool_id,
                content=str(tool_result)
            )

        results = await asyncio.gather(*[_run_tool(t) for t in tool_calls])
        return {"messages" : list(results)}


    async def call_ai(self , state : AgentState): 
        messages = [SystemMessage(content=self.prompt)] + state['messages']
        message = await self.model.ainvoke(messages)
        return {"messages" : [message]}



async def main():
    agent = Agent()
    message = [HumanMessage(content="Suppose a non-EEA tech company wants to establish a private limited-liability company (privat aktiebolag) in Sweden by purchasing an 'off-the-shelf' company, and plans to hire 30 local employees while transferring a key software engineer from outside the EEA to Stockholm. Based on the document, what are the upfront capital and purchase costs, what specific board composition and residency rules apply once the company scales to 30 employees, and what special tax regime could reduce the transferred engineer's income tax?")]
    result = await agent.graph.ainvoke({"messages" : message})
    print(result['messages'][-1].text)

if __name__ == "__main__":
    asyncio.run(main())
