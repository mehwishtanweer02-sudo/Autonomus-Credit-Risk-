from models.models import models
import os
from typing import Literal
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain_core.messages import HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, START, MessagesState
from langchain.agents import create_agent  # Updated import as requested by warning
from langgraph.types import Command
from langchain_core.tools import tool
from langgraph.prebuilt import ToolNode


# Initialize the Gemini model (e.g., gemini-2.5-flash or gemini-2.5-pro)
# print(model)
model = models(model_name="stealth/space-bunny-alpha", temperature=0,provider="openrouter")

# 1. Define Tools for our Specialized Agents
# @tool
def get_customer(customer_id: int) -> dict:
    """Fetch customer information using customer ID."""

    return {
        "customer_id": customer_id,
        "name": "Gaurav",
        "credit_score": 750
    }


def search_web(query: str) -> str:
    """Simulates looking up live/recent information on the web."""
    print("\nTool search_web:"+ query)

    return f"Web search results for '{query}': Gemini models are advanced multimodal AI models."

def execute_python_code(code: str) -> str:
    """Simulates executing Python code for math or data tasks."""
    print("\nTool execute python_code:" + code)
    try:
        local_vars = {}
        exec(code, {}, local_vars)
        return f"Execution successful. Output variables: {local_vars}"
    except Exception as e:
        return f"Error executing code: {e}"

# 2. Create Specialized Worker Agents powered by Gemini (using updated langchain.agents import)
research_agent = create_agent(
    model, 
    tools=[search_web], 
    system_prompt="You are a research expert. Gather facts accurately. Do not write code."
)

code_agent = create_agent(
    model, 
    tools=[execute_python_code], 
    system_prompt="You are a technical/math expert. Use Python execution for numbers or programming."
)

# Define worker node wrappers returning control back to the supervisor via LangGraph 'Command'
def research_node(state: MessagesState) -> Command[Literal["get_customer_agent"]]:
    result = research_agent.invoke(state)
    # Handle different return structures depending on LangChain version
    message_content = result["messages"][-1].content if "messages" in result else str(result)
    print("Research Agent Prompt_response",message_content)
    return Command(
        update={
            "messages": [
                HumanMessage(content=message_content, name="researcher")
            ]
        },
        goto="get_customer_agent",
    )
def get_customer_node(state: MessagesState) -> Command[Literal["__end__"]]:
        
        result = get_customer(1)
        # Handle different return structures depending on LangChain version
        # message_content = result["messages"][-1].content if "messages" in result else str(result)
        message_content = str(result)
        print("Get Customer Agent Prompt_response",message_content)
        return Command(
            update={
                "messages": [
                    HumanMessage(content=message_content, name="Get_Customer")
                ]
            },
            goto="__end__",
        )
def code_node(state: MessagesState) -> Command[Literal["supervisor"]]:
    result = code_agent.invoke(state)
    message_content = result["messages"][-1].content if "messages" in result else str(result)
    print("Code Agent Prompt_response",message_content)
    return Command(
        update={
            "messages": [
                HumanMessage(content=message_content, name="coder")
            ]
        },
        goto="supervisor",
    )

# 3. Define a Pydantic Schema for Supervisor Routing (Fixes the Literal error)
members = ["researcher", "coder"]

class Router(BaseModel):
    next: Literal["researcher", "coder", "FINISH"] = Field(
        description="The next worker to act, or FINISH if the overall task is complete."
    )

system_prompt = (
    "You are a supervisor tasked with managing a conversation between the following workers: {members}. "
    "Given the user request and history, choose the worker who should act next. "
    "When all aspects of the task are complete, choose FINISH."
)

def supervisor_node(state: MessagesState) -> Command[Literal["researcher", "coder", "__end__"]]:
    messages = [
        {"role": "system", "content": system_prompt.format(members=", ".join(members))}
    ] + state["messages"]
    
    # Use Pydantic schema instead of raw Literal inside with_structured_output
    structured_model = model.with_structured_output(Router)
    response = structured_model.invoke(messages)
    print("Supervisor Routes to",response)
    next_worker = response.next
    if next_worker == "FINISH":
        next_worker = "__end__"
        
    return Command(goto=next_worker)

# 4. Build the LangGraph Workflow
builder = StateGraph(MessagesState)

# Add nodes
builder.add_node("supervisor", supervisor_node)
builder.add_node("researcher", research_node)
builder.add_node("coder", code_node)
builder.add_node("get_customer_agent", get_customer_node)

# Entry point
builder.add_edge(START, "supervisor")


# builder.add_edge("supervisor", __end__)

# Compile graph
graph = builder.compile()

# 5. Execute the Multi-Agent System
if __name__ == "__main__":
    initial_input = {
        "messages": [
            HumanMessage(content="Can i get the name of the top 2 best places for maountain hiking.")
        ]
    }

    print("--- Running LangGraph Supervisor Workflow with Gemini ---")
    for step in graph.stream(initial_input, stream_mode="updates"):
        print("Step:" , step)
        print("-" * 40)

    print("End of workflow")