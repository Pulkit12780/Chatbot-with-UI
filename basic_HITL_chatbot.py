from typing import Annotated

from langchain_openai import ChatOpenAI
from langchain_core.messages import AnyMessage, AIMessage, HumanMessage

from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import interrupt, Command
from dotenv import load_dotenv
from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage

load_dotenv()

class ChatState(TypedDict):
    messages:  Annotated[list[BaseMessage], add_messages]

graph = StateGraph(ChatState)
model = ChatOpenAI()

def chat_node(state: ChatState):
    decision = interrupt({
        "type": "approval",
        "reason": "Model is about to answer a user question.",
        "question": state["messages"][-1].content,
        "instruction": "Approve this question? yes/no"
    }
    )

    if decision['approved'] == 'no':
        return {'messages': [AIMessage(content="Not approved.")]}
    else:
        response = model.invoke(state["messages"])
        return {"messages": [response]}
    
graph.add_node("chat", chat_node)

graph.add_edge(START, "chat")
graph.add_edge("chat", END)

# Checkpointer is required for interrupts
checkpointer = MemorySaver()

# Compile the app
app = graph.compile(checkpointer=checkpointer)

config = {'configurable': {'thread_id': 'thread-1234'}}

initial_state = {'messages': HumanMessage(content = 'What is Agentic AI?')}

response = app.invoke(initial_state, config = config)

# print(response)

message = response['__interrupt__'][0].value

user_input = input(f"\nBackend message - {message} \n Approve this question? (y/n): ")

# Resume the graph with the approval decision
final_result = app.invoke(
    Command(resume={"approved": user_input}),
    config=config,
)

print(final_result["messages"][-1].content)