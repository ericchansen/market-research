"""Market research agent definition with tools and configuration."""

from __future__ import annotations

import os
from typing import Annotated

from agent_framework import Agent, tool
from agent_framework.foundry import FoundryChatClient
from azure.identity import DefaultAzureCredential
from pydantic import Field

from src.prompts import SYSTEM_PROMPT
from src.tools.financial_data import get_financial_data as _get_financial_data


@tool(
    name="get_financial_data",
    description="Get historical annual revenue and market cap for a stock ticker from Yahoo Finance.",
)
def get_financial_data_tool(
    ticker_symbol: Annotated[str, Field(description="Stock ticker symbol, e.g. 'WMT' for Walmart, 'TGT' for Target")],
    years: Annotated[int, Field(description="Number of historical years to retrieve (default 5)")] = 5,
) -> str:
    """Retrieve historical revenue and market cap from Yahoo Finance."""
    import json

    try:
        data = _get_financial_data(ticker_symbol, years)
        return json.dumps(data, indent=2)
    except ValueError as e:
        return json.dumps({"error": str(e)})
    except Exception as e:
        return json.dumps({"error": f"Failed to retrieve data: {e}"})


def create_agent() -> Agent:
    """Create and configure the market research agent."""
    endpoint = os.environ["FOUNDRY_PROJECT_ENDPOINT"]
    model = os.environ.get("AZURE_AI_MODEL_DEPLOYMENT_NAME", "gpt-4o")

    client = FoundryChatClient(
        project_endpoint=endpoint,
        model=model,
        credential=DefaultAzureCredential(),
    )

    tools: list[object] = [get_financial_data_tool]

    bing_connection_id = os.environ.get("BING_CONNECTION_ID")
    if bing_connection_id:
        tools.append(
            FoundryChatClient.get_bing_grounding_tool(
                connection_id=bing_connection_id,
                market="en-US",
                count=10,
            )
        )
    else:
        tools.append(
            FoundryChatClient.get_web_search_tool(
                search_context_size="high",
            )
        )

    agent = Agent(
        client=client,
        name="MarketResearchAgent",
        instructions=SYSTEM_PROMPT,
        tools=tools,
        default_options={"store": False},
    )

    return agent
