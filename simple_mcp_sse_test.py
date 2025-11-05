"""
Simple MCP Server with SSE - Testing Version
Step 1: Verify SSE works with ChatGPT
"""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
import uuid
import json
import asyncio

app = FastAPI(title="Simple MCP SSE Test")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================== Tool Functions ====================

def get_time():
    """Get current server time"""
    now = datetime.now()
    return {
        "time": now.strftime("%H:%M:%S"),
        "date": now.strftime("%Y-%m-%d"),
        "timestamp": int(now.timestamp()),
        "hedgehog": "🦔"
    }


TOOLS = {
    "get_time": {
        "function": get_time,
        "schema": {
            "name": "get_time",
            "description": "Get current server time",
            "inputSchema": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    }
}


# ==================== SSE Endpoint ====================

async def sse_generator():
    """Simple SSE generator - sends updates every 10 seconds"""

    # 1. Send endpoint discovery (tells ChatGPT where MCP is)
    endpoint_msg = {
        "jsonrpc": "2.0",
        "method": "endpoint",
        "params": {"endpoint": "/mcp"}
    }
    yield f"event: endpoint\ndata: {json.dumps(endpoint_msg)}\n\n"

    # 2. Send periodic updates
    counter = 0
    while True:
        await asyncio.sleep(10)  # Update every 10 seconds
        counter += 1

        update = {
            "type": "test_update",
            "counter": counter,
            "message": f"SSE update #{counter}",
            "timestamp": datetime.now().isoformat()
        }

        print(f"📡 Sending SSE update #{counter}")
        yield f"event: update\ndata: {json.dumps(update)}\n\n"

        # Send keepalive every 30 seconds
        if counter % 3 == 0:
            yield f": keepalive\n\n"


@app.get("/sse")
async def sse_endpoint():
    """SSE endpoint - use this URL in ChatGPT"""
    print("🔌 SSE connection established")
    return StreamingResponse(
        sse_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache, no-store, must-revalidate",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )


# ==================== MCP Protocol ====================

@app.get("/")
def root():
    return {
        "name": "Simple MCP SSE Test",
        "version": "1.0.0",
        "endpoints": {
            "sse": "/sse",
            "mcp": "/mcp"
        }
    }


@app.post("/mcp")
async def mcp_handler(request: Request):
    """Main MCP handler"""
    body = await request.json()
    method = body.get("method")
    params = body.get("params", {})
    request_id = body.get("id", str(uuid.uuid4()))

    print(f"📥 MCP request: {method}")

    if method == "initialize":
        return JSONResponse({
            "jsonrpc": "2.0",
            "id": request_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {
                    "name": "Simple MCP SSE Test",
                    "version": "1.0.0"
                }
            }
        })

    elif method == "tools/list":
        return JSONResponse({
            "jsonrpc": "2.0",
            "id": request_id,
            "result": {
                "tools": [tool["schema"] for tool in TOOLS.values()]
            }
        })

    elif method == "tools/call":
        tool_name = params.get("name")
        arguments = params.get("arguments", {})

        if tool_name not in TOOLS:
            return JSONResponse({
                "jsonrpc": "2.0",
                "id": request_id,
                "error": {"code": -32601, "message": f"Unknown tool: {tool_name}"}
            })

        try:
            result = TOOLS[tool_name]["function"](**arguments)
            return JSONResponse({
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(result, indent=2)}],
                    "isError": False
                }
            })
        except Exception as e:
            return JSONResponse({
                "jsonrpc": "2.0",
                "id": request_id,
                "error": {"code": -32603, "message": f"Error: {str(e)}"}
            })

    elif method == "ping":
        return JSONResponse({
            "jsonrpc": "2.0",
            "id": request_id,
            "result": {"timestamp": datetime.now().isoformat()}
        })

    else:
        return JSONResponse({
            "jsonrpc": "2.0",
            "id": request_id,
            "error": {"code": -32601, "message": f"Method not found: {method}"}
        })


@app.options("/mcp")
@app.options("/sse")
async def options_handler():
    return JSONResponse({"status": "ok"})


# ==================== OAuth Discovery (Required by ChatGPT) ====================

@app.get("/.well-known/oauth-authorization-server")
def oauth_authorization_server():
    """OAuth discovery endpoint - tells ChatGPT no auth needed"""
    return JSONResponse({
        "issuer": "https://9bba518a11a7.ngrok-free.app",
        "authorization_endpoint": "https://9bba518a11a7.ngrok-free.app/oauth/authorize",
        "token_endpoint": "https://9bba518a11a7.ngrok-free.app/oauth/token",
        "response_types_supported": ["code"],
        "grant_types_supported": ["authorization_code"],
    })


@app.get("/.well-known/openid-configuration")
def openid_configuration():
    """OpenID discovery endpoint"""
    return JSONResponse({
        "issuer": "https://9bba518a11a7.ngrok-free.app",
        "authorization_endpoint": "https://9bba518a11a7.ngrok-free.app/oauth/authorize",
        "token_endpoint": "https://9bba518a11a7.ngrok-free.app/oauth/token",
    })


# ==================== Run ====================

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting Simple MCP SSE Test Server")
    print("📡 SSE URL for ChatGPT: http://localhost:8080/sse")
    print("   (or use your ngrok URL/sse)")
    uvicorn.run(app, host="0.0.0.0", port=8080)
