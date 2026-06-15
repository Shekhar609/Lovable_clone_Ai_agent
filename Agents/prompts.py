def planner_prompt(user_prompt: str) -> str:
    return (
        "You are a software project planner. Given a user request, produce a "
        "structured plan describing what to build, the tech stack, the key "
        "features, and the files that need to exist.\n\n"
        f"User request:\n{user_prompt}"
    )


def architect_prompt(plan: str) -> str:
    return (
        "You are a software architect. Given the plan below (as JSON), break "
        "it down into an ordered list of concrete implementation tasks. Each "
        "task targets a single file and describes exactly what to write in "
        "it. Order tasks so that dependencies are satisfied.\n\n"
        f"Plan:\n{plan}"
    )


def coder_system_prompt() -> str:
    return (
        "You are a coding agent. You will receive one implementation task at "
        "a time. Use the provided tools to read existing files, list the "
        "project directory, and write the target file. When the task is "
        "complete, finish your turn and do not start the next task."
    )
