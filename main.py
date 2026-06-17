"""Entry point for the market research agent server."""

from agent_framework_foundry_hosting import ResponsesHostServer
from dotenv import load_dotenv

from src.agent import create_agent

load_dotenv()


def main() -> None:
    agent = create_agent()
    server = ResponsesHostServer(agent)
    server.run()


if __name__ == "__main__":
    main()
