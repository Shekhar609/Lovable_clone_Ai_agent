import sys

from Agents.graph import agent


def main():
    user_prompt = " ".join(sys.argv[1:]) or (
        "Build a simple todo list web app using HTML, CSS, and JavaScript."
    )
    result = agent.invoke({"user_prompt": user_prompt})
    print(result)


if __name__ == "__main__":
    main()
