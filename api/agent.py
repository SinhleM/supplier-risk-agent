import json
import os
import asyncio
from contextlib import AsyncExitStack

from groq import Groq
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from dotenv import load_dotenv

load_dotenv(override=True)

if os.name == "nt":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

SYSTEM_PROMPT = """You are a B2B supplier risk analyst for South African companies.
When given a supplier assessment request, call tools in this order:
1. search_company_news
2. get_company_registration
3. get_financial_signals
4. calculate_risk_score (pass in scores from the above results)

Return a structured risk brief with company overview, key findings, risk score, and recommendation."""

async def _run_assessment(query: str) -> str:
    client = Groq(api_key=os.getenv("GROQ_API_KEY"))

    server_params = StdioServerParameters(
        command="python",
        args=[os.path.join(os.path.dirname(__file__), "..", "mcp_server", "server.py")],
        env={**os.environ, "NEWS_API_KEY": os.getenv("NEWS_API_KEY", "")},
    )

    async with AsyncExitStack() as stack:
        transport = await stack.enter_async_context(stdio_client(server_params))
        read, write = transport
        session = await stack.enter_async_context(ClientSession(read, write))
        await session.initialize()

        mcp_tools = await session.list_tools()
        tools = [
            {
                "type": "function",
                "function": {
                    "name": t.name,
                    "description": t.description,
                    "parameters": t.inputSchema,
                },
            }
            for t in mcp_tools.tools
        ]

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": query},
        ]

        while True:
            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=messages,
                tools=tools,
                tool_choice="auto",
                max_tokens=4096,
            )

            msg = response.choices[0].message

            messages.append({
                "role": "assistant",
                "content": msg.content,
                "tool_calls": [
                    {
                        "id": tc.id,
                        "type": "function",
                        "function": {"name": tc.function.name, "arguments": tc.function.arguments},
                    }
                    for tc in (msg.tool_calls or [])
                ] or None,
            })

            if not msg.tool_calls:
                return msg.content

            for tool_call in msg.tool_calls:
                arguments = json.loads(tool_call.function.arguments)
                result = await session.call_tool(tool_call.function.name, arguments)
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": result.content[0].text,
                })