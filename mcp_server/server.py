import asyncio
import json
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp import types

from tools.news import search_company_news
from tools.registration import get_company_registration
from tools.financials import get_financial_signals
from tools.risk_score import calculate_risk_score

server = Server("supplier-risk-server")

@server.list_tools()
async def list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="search_company_news",
            description="Search recent news about a company and return sentiment analysis and red flags.",
            inputSchema={
                "type": "object",
                "properties": {"company_name": {"type": "string"}},
                "required": ["company_name"],
            },
        ),
        types.Tool(
            name="get_company_registration",
            description="Look up a company's CIPC registration status, number, and directors.",
            inputSchema={
                "type": "object",
                "properties": {"company_name": {"type": "string"}},
                "required": ["company_name"],
            },
        ),
        types.Tool(
            name="get_financial_signals",
            description="Retrieve financial health signals from JSE/Yahoo Finance for a company.",
            inputSchema={
                "type": "object",
                "properties": {"company_name": {"type": "string"}},
                "required": ["company_name"],
            },
        ),
        types.Tool(
            name="calculate_risk_score",
            description="Compute a composite risk score from gathered signals.",
            inputSchema={
                "type": "object",
                "properties": {
                    "signals": {
                        "type": "object",
                        "properties": {
                            "sentiment_score": {"type": "number"},
                            "health_score": {"type": "number"},
                            "registration_status": {"type": "string"},
                            "negative_flag_count": {"type": "number"},
                        },
                    }
                },
                "required": ["signals"],
            },
        ),
    ]

@server.call_tool()
async def call_tool(name: str, arguments: dict):
    if name == "search_company_news":
        result = search_company_news(arguments["company_name"])
    elif name == "get_company_registration":
        result = get_company_registration(arguments["company_name"])
    elif name == "get_financial_signals":
        result = get_financial_signals(arguments["company_name"])
    elif name == "calculate_risk_score":
        result = calculate_risk_score(arguments["signals"])
    else:
        raise ValueError(f"Unknown tool: {name}")
    
    return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

async def main():
    async with stdio_server() as (read, write):
        await server.run(read, write, server.create_initialization_options())

if __name__ == "__main__":
    asyncio.run(main())