from typing import TypedDict

from dotenv import load_dotenv
from langchain_core.globals import set_debug, set_verbose
from langchain_groq import ChatGroq
from langgraph.graph import END, StateGraph
from langgraph.prebuilt import create_react_agent

from Agents.prompts import architect_prompt, coder_system_prompt, planner_prompt
from Agents.states import CoderState, Plan, TaskPlan
from Agents.tools import get_current_directory, list_files, read_file, write_file

load_dotenv()

set_debug(False)
set_verbose(False)

llm = ChatGroq(model="llama-3.3-70b-versatile")
coder_llm = ChatGroq(model="openai/gpt-oss-120b")


class AgentState(TypedDict, total=False):
    user_prompt: str
    plan: Plan
    task_plan: TaskPlan
    coder_state: CoderState
    status: str


def planner_agent(state: AgentState) -> dict:
    """Convert the user prompt into a structured Plan."""
    resp = llm.with_structured_output(Plan).invoke(planner_prompt(state["user_prompt"]))
    if resp is None:
        raise ValueError("Planner did not return a valid response.")
    return {"plan": resp}


def architect_agent(state: AgentState) -> dict:
    """Convert the Plan into an ordered TaskPlan."""
    plan: Plan = state["plan"]
    resp = llm.with_structured_output(TaskPlan).invoke(
        architect_prompt(plan.model_dump_json())
    )
    if resp is None:
        raise ValueError("Architect did not return a valid response.")
    return {"task_plan": resp}


_coder_tools = [write_file, read_file, list_files, get_current_directory]
_react_agent = create_react_agent(coder_llm, _coder_tools)


def coder_agent(state: AgentState) -> dict:
    """Execute one implementation task per invocation via a ReAct sub-agent."""
    coder_state = state.get("coder_state") or CoderState(
        task_plan=state["task_plan"], current_step_idx=0
    )

    steps = coder_state.task_plan.implementation_steps
    if coder_state.current_step_idx >= len(steps):
        return {"coder_state": coder_state, "status": "DONE"}

    current_task = steps[coder_state.current_step_idx]
    existing_content = read_file.invoke({"path": current_task.filepath})

    user_prompt = (
        f"Task: {current_task.task_description}\n"
        f"File: {current_task.filepath}\n"
        f"Existing content:\n{existing_content}"
    )

    _react_agent.invoke(
        {
            "messages": [
                {"role": "system", "content": coder_system_prompt()},
                {"role": "user", "content": user_prompt},
            ]
        }
    )

    coder_state.current_step_idx += 1
    status = "DONE" if coder_state.current_step_idx >= len(steps) else "IN_PROGRESS"
    return {"coder_state": coder_state, "status": status}


def _coder_router(state: AgentState) -> str:
    return END if state.get("status") == "DONE" else "coder"


_graph = StateGraph(AgentState)
_graph.add_node("planner", planner_agent)
_graph.add_node("architect", architect_agent)
_graph.add_node("coder", coder_agent)
_graph.set_entry_point("planner")
_graph.add_edge("planner", "architect")
_graph.add_edge("architect", "coder")
_graph.add_conditional_edges("coder", _coder_router, {"coder": "coder", END: END})

agent = _graph.compile()
