"""MCP server (Streamable HTTP) on http://127.0.0.1:8001/mcp. Run: python mcp_server/server.py"""
import os
import secrets

import httpx
import uvicorn
from mcp.server.fastmcp import FastMCP
from starlette.responses import JSONResponse

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")
API_KEY = os.getenv("MCP_API_KEY")
mcp = FastMCP("student-dropout", stateless_http=True)


async def call_api(method: str, path: str, **kwargs) -> dict:
    try:
        async with httpx.AsyncClient(base_url=API_URL, timeout=15) as client:
            r = await client.request(method, path, **kwargs)
    except httpx.HTTPError as e:
        raise RuntimeError(f"Prediction API unreachable: {type(e).__name__}")
    if r.status_code == 422:
        raise ValueError("Invalid input: " + "; ".join(
            f"{'.'.join(map(str, d['loc'][1:]))} {d['msg']}" for d in r.json()["detail"]))
    if r.is_error:
        raise RuntimeError(f"API error {r.status_code}")
    return r.json()


@mcp.tool()
async def check_api_health() -> dict:
    """Check that the prediction API is running."""
    return await call_api("GET", "/health")


@mcp.tool()
async def predict_dropout(
    course: int, daytime_attendance: int, previous_grade: float,
    admission_grade: float, age: int, scholarship_holder: int,
    fees_up_to_date: int, debtor: int, units_enrolled: int,
    units_evaluations: int, units_approved: int, sem1_grade: float,
) -> dict:
    """Estimate a student's dropout risk after semester 1. Yes/no fields are 1/0;
    admission and previous grades are 0-200; sem1_grade is 0-20."""
    return await call_api("POST", "/predict", json=dict(locals()))


class RequireKey:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            sent = dict(scope["headers"]).get(b"x-api-key", b"")
            if not secrets.compare_digest(sent, API_KEY.encode()):
                return await JSONResponse({"error": "unauthorized"}, 401)(scope, receive, send)
        await self.app(scope, receive, send)


if __name__ == "__main__":
    if not API_KEY:
        raise SystemExit("Set the MCP_API_KEY environment variable first.")
    uvicorn.run(RequireKey(mcp.streamable_http_app()), host="127.0.0.1", port=8001)
