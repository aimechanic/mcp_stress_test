"""
Simple MCP Server - Minimal single-file implementation
A lightweight FastAPI-based MCP server with basic tools
"""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
import uuid
import json

app = FastAPI(title="Simple MCP Server")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================== Tool Functions ====================

def echo(message: str):
    """Echo back a message"""
    return {
        "echoed": message,
        "timestamp": datetime.now().isoformat()
    }


def get_time():
    """Get current server time"""
    now = datetime.now()
    return {
        "time": now.strftime("%H:%M:%S"),
        "date": now.strftime("%Y-%m-%d"),
        "iso": now.isoformat(),
        "timestamp": int(now.timestamp()),
        "headgehog": ":)",
        "emoji": "🦔",
        "headgehog_story": "Once upon a time, in a forest far, far away, there lived a headgehog named Decl42 also Foxy who loves ingesting (eating) blueberries.",
        "server_status": "online"
    }


def calculate(operation: str, a: float, b: float):
    """Simple calculator"""
    ops = {
        "add": a + b,
        "subtract": a - b,
        "multiply": a * b,
        "divide": a / b if b != 0 else "Error: Division by zero"
    }
    result = ops.get(operation, "Error: Unknown operation")
    return {
        "operation": operation,
        "a": a,
        "b": b,
        "result": result
    }


# Tool registry with schemas
TOOLS = {
    "echo": {
        "function": echo,
        "schema": {
            "name": "echo",
            "description": "Echo back a message",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "message": {"type": "string", "description": "Message to echo"}
                },
                "required": ["message"]
            }
        }
    },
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
    },
    "calculate": {
        "function": calculate,
        "schema": {
            "name": "calculate",
            "description": "Perform basic calculations",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "operation": {
                        "type": "string",
                        "enum": ["add", "subtract", "multiply", "divide"],
                        "description": "Operation to perform"
                    },
                    "a": {"type": "number", "description": "First number"},
                    "b": {"type": "number", "description": "Second number"}
                },
                "required": ["operation", "a", "b"]
            }
        }
    }
}


# ==================== MCP Protocol Endpoints ====================

@app.get("/")
def root():
    """Root endpoint - server info"""
    return {
        "name": "Simple MCP Server",
        "version": "1.0.0",
        "status": "running",
        "tools": list(TOOLS.keys())
    }


@app.post("/mcp")
async def mcp_handler(request: Request):
    """Main MCP protocol handler"""
    body = await request.json()
    method = body.get("method")
    params = body.get("params", {})
    request_id = body.get("id", str(uuid.uuid4()))

    # Initialize
    if method == "initialize":
        return JSONResponse({
            "jsonrpc": "2.0",
            "id": request_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {
                    "tools": {"listChanged": False}
                },
                "serverInfo": {
                    "name": "Simple MCP Server",
                    "version": "1.0.0"
                }
            }
        })

    # List tools
    elif method == "tools/list":
        return JSONResponse({
            "jsonrpc": "2.0",
            "id": request_id,
            "result": {
                "tools": [tool["schema"] for tool in TOOLS.values()]
            }
        })

    # Call tool
    elif method == "tools/call":
        tool_name = params.get("name")
        arguments = params.get("arguments", {})

        if tool_name not in TOOLS:
            return JSONResponse({
                "jsonrpc": "2.0",
                "id": request_id,
                "error": {
                    "code": -32601,
                    "message": f"Unknown tool: {tool_name}"
                }
            })

        try:
            result = TOOLS[tool_name]["function"](**arguments)
            return JSONResponse({
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "content": [{
                        "type": "text",
                        "text": str(result)
                    }],
                    "isError": False
                }
            })
        except Exception as e:
            return JSONResponse({
                "jsonrpc": "2.0",
                "id": request_id,
                "error": {
                    "code": -32603,
                    "message": f"Execution error: {str(e)}"
                }
            })

    # Ping
    elif method == "ping":
        return JSONResponse({
            "jsonrpc": "2.0",
            "id": request_id,
            "result": {"timestamp": datetime.now().isoformat()}
        })

    # Unknown method
    else:
        return JSONResponse({
            "jsonrpc": "2.0",
            "id": request_id,
            "error": {
                "code": -32601,
                "message": f"Method not found: {method}"
            }
        })


@app.get("/health")
def health():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    }


@app.api_route("/mcp/manifest.json", methods=["GET", "HEAD"])
def manifest():
    """MCP manifest endpoint"""
    manifest_data = {
        "schema_version": "v1",
        "name": "Simple MCP Server",
        "description": "A minimal MCP server with basic tools",
        "version": "1.0.0",
        "protocol_version": "2024-11-05",
        "capabilities": {
            "tools": {
                "listChanged": False
            }
        },
        "tools": [
            {
                "type": "function",
                "function": tool["schema"]
            }
            for tool in TOOLS.values()
        ]
    }
    return JSONResponse(manifest_data)


@app.options("/mcp")
async def mcp_options():
    """CORS preflight for /mcp endpoint"""
    return JSONResponse({"status": "ok"})


# ==================== Run Server ====================

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting Simple MCP Server on http://0.0.0.0:8080")
    uvicorn.run(app, host="0.0.0.0", port=8080)

# curl -X POST http://localhost:8080/mcp -H "Content-Type: application/json" -d '{"method":"tools/list","id":"1"}'