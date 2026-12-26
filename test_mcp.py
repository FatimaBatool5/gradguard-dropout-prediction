"""Test the MCP server like a real client. Run: python test_mcp.py"""
import asyncio
import os

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

STUDENT = dict(course=9500, daytime_attendance=1, previous_grade=130, admission_grade=125,
               age=20, scholarship_holder=0, fees_up_to_date=0, debtor=1,
               units_enrolled=7, units_evaluations=8, units_approved=2, sem1_grade=10.5)


async def main():
    headers = {"x-api-key": os.environ["MCP_API_KEY"]}
    async with streamablehttp_client("http://127.0.0.1:8001/mcp", headers=headers) as (r, w, _):
        async with ClientSession(r, w) as session:
            await session.initialize()
            print("Tools:", [t.name for t in (await session.list_tools()).tools])
            for args in (STUDENT, {**STUDENT, "age": 5}):
                result = await session.call_tool("predict_dropout", args)
                print("isError:", result.isError, "|", result.content[0].text[:250])


asyncio.run(main())
