import asyncio
import operator
from typing import Annotated, TypedDict
from typing import AsyncGenerator

from langchain_core.messages import AnyMessage, HumanMessage, SystemMessage, ToolMessage , AIMessage
from langgraph.graph import END, StateGraph 
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver

from src.core.agent.tools.rag_tool import RagTool
from src.core.agent.tools.search_tool import SearchTool
from src.core.agent.prompts import Prompts
from src.core.config.models import Models
from src.core.rag.document_summariser import Summariser
from src.core.db.session_db import SessionDB


class AgentState(TypedDict):
    messages : Annotated[list[AnyMessage] , operator.add]


class Agent:

    def __init__(self , checkpointer):
        self.prompt_template = Prompts().SYSTEM_PROMPT
        self.summaryclass = Summariser()
        self.session_db = SessionDB()
        self.prompt = None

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
        self.graph = graph.compile(checkpointer=checkpointer)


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


    async def call_ai(self , state: AgentState):
        if self.prompt is None:
            summary = await self.summaryclass.get_summary()
            self.prompt = self.prompt_template.format(context=summary)

        messages = [SystemMessage(content=self.prompt)] + state["messages"]
        message = await self.model.ainvoke(messages)
        return {"messages": [message]}


    async def get_session_history(self , session_id: str) -> list[dict]:
        config = {"configurable": {"thread_id": session_id}}
        state = await self.graph.aget_state(config)
        raw_messages = state.values.get("messages", [])
        history = []
        for msg in raw_messages:
            if isinstance(msg, HumanMessage):
                history.append({"role": "user", "content": msg.text})
            elif isinstance(msg, AIMessage) and msg.text:
                history.append({"role": "assistant", "content": msg.text})
        return history


    async def ainvoke_query(self , session_id : str , context : str) -> AsyncGenerator[str, None]:
        config = {"configurable": {"thread_id": session_id}}
        try:
            async for event in self.graph.astream_events({"messages" : [HumanMessage(content=context)]} , config=config , version="v2"):
                if event["event"] == "on_chat_model_stream":
                    content = event["data"]["chunk"].content
                    if isinstance(content, str) and content:
                        yield content
                    elif isinstance(content, list):
                        for block in content:
                            if isinstance(block, dict) and block.get("text"):
                                yield block["text"]
                            elif isinstance(block, str) and block:
                                yield block
        except Exception as e:
            yield f"\n[Stream Error]: {str(e)}"
