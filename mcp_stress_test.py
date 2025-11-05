"""
MCP Stress Test Server
Testing limits: context size, tool count, response size, complex schemas
"""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
import uuid
import json
import random
import string

app = FastAPI(title="MCP Stress Test Server")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    print(f"🔍 {request.method} {request.url.path}")
    response = await call_next(request)
    print(f"   → {response.status_code}")
    return response


# ==================== Test Tools ====================

def test_small_response():
    """Minimal response test"""
    return {"result": "ok", "size": "tiny"}


def test_medium_response(paragraphs: int = 5):
    """Medium-sized response (configurable paragraphs)"""
    lorem = "Lorem ipsum dolor sit amet, consectetur adipiscing elit. " * 20
    return {
        "paragraphs": [f"Paragraph {i+1}: {lorem}" for i in range(paragraphs)],
        "word_count": len(lorem.split()) * paragraphs,
        "timestamp": datetime.now().isoformat()
    }


def test_large_response(size_kb: int = 100):
    """Large response test - generate specified KB of data"""
    # Generate ~1KB chunks
    chunk = "A" * 1024
    chunks = [f"Chunk_{i}: {chunk}" for i in range(size_kb)]

    return {
        "size_kb": size_kb,
        "chunks_count": len(chunks),
        "data": chunks,
        "timestamp": datetime.now().isoformat()
    }


def test_deep_nested_structure(depth: int = 10):
    """Test deeply nested JSON structures"""
    def create_nested(current_depth):
        if current_depth >= depth:
            return {"leaf": True, "depth": current_depth, "value": "🦔"}
        return {
            "level": current_depth,
            "data": f"Level {current_depth} data",
            "nested": create_nested(current_depth + 1)
        }

    return create_nested(0)


def test_wide_structure(items: int = 100):
    """Test wide structures with many keys"""
    return {
        f"item_{i}": {
            "id": i,
            "name": f"Item {i}",
            "value": random.randint(1, 1000),
            "timestamp": datetime.now().isoformat()
        }
        for i in range(items)
    }


def test_complex_types():
    """Test various data types and edge cases"""
    return {
        "string": "Hello 世界 🦔",
        "number": 42,
        "float": 3.14159265359,
        "boolean": True,
        "null": None,
        "array": [1, 2, 3, "mixed", True, None],
        "nested_array": [[1, 2], [3, 4], [5, 6]],
        "unicode": "Ñoño émojis: 🦔🦊🌟💙",
        "special_chars": "Quotes: \" ' ` | Slashes: / \\ | Symbols: @#$%^&*()",
        "large_number": 999999999999999,
        "scientific": 1.23e-10,
        "timestamp": datetime.now().isoformat()
    }


def test_array_processing(size: int = 1000):
    """Test processing large arrays"""
    data = [random.randint(1, 1000) for _ in range(size)]
    return {
        "array_size": size,
        "sum": sum(data),
        "avg": sum(data) / len(data),
        "min": min(data),
        "max": max(data),
        "sample": data[:10],  # First 10 items as sample
    }


def test_string_operations(length: int = 1000):
    """Test long string handling"""
    long_string = ''.join(random.choices(string.ascii_letters + string.digits, k=length))

    return {
        "original_length": length,
        "actual_length": len(long_string),
        "preview": long_string[:100],
        "reversed_preview": long_string[:100][::-1],
        "uppercase_preview": long_string[:100].upper(),
        "char_counts": {
            "letters": sum(c.isalpha() for c in long_string),
            "digits": sum(c.isdigit() for c in long_string)
        }
    }


def test_metadata_heavy():
    """Test response with extensive metadata"""
    return {
        "data": {"value": "actual data"},
        "metadata": {
            "timestamp": datetime.now().isoformat(),
            "server_info": {
                "name": "MCP Stress Test",
                "version": "1.0.0",
                "capabilities": ["large_responses", "nested_data", "arrays"]
            },
            "request_info": {
                "id": str(uuid.uuid4()),
                "processing_time_ms": 42,
                "cache_status": "miss"
            },
            "statistics": {
                "total_requests": 12345,
                "avg_response_time": 150,
                "success_rate": 0.995
            },
            "tags": ["test", "stress", "metadata", "heavy", "comprehensive"],
            "related_resources": [
                {"id": i, "type": "resource", "url": f"https://example.com/resource/{i}"}
                for i in range(20)
            ]
        }
    }


def test_error_simulation(error_type: str = "none"):
    """Test different error scenarios"""
    if error_type == "none":
        return {"status": "success", "message": "No error"}
    elif error_type == "validation":
        raise ValueError("Simulated validation error")
    elif error_type == "timeout":
        raise TimeoutError("Simulated timeout")
    elif error_type == "custom":
        return {
            "status": "error",
            "error": {
                "code": "CUSTOM_ERROR",
                "message": "This is a custom error in the response",
                "details": {"field": "test", "reason": "simulated"}
            }
        }
    else:
        return {"status": "unknown_error_type"}


def test_multimodal_references():
    """Test references to various content types"""
    return {
        "text": "This is text content",
        "references": {
            "images": [
                {"url": "https://example.com/image1.jpg", "alt": "Test image 1"},
                {"url": "https://example.com/image2.png", "alt": "Test image 2"}
            ],
            "documents": [
                {"url": "https://example.com/doc1.pdf", "title": "Document 1"},
                {"url": "https://example.com/doc2.docx", "title": "Document 2"}
            ],
            "videos": [
                {"url": "https://example.com/video1.mp4", "title": "Video 1"}
            ],
            "links": [
                {"url": "https://example.com/link1", "title": "External Link 1"},
                {"url": "https://example.com/link2", "title": "External Link 2"}
            ]
        },
        "attachments_count": 7
    }


def test_context_window(context_size: str = "small"):
    """Test different context window sizes"""
    sizes = {
        "tiny": 100,
        "small": 1000,
        "medium": 5000,
        "large": 20000,
        "huge": 50000,
        "maximum": 100000
    }

    char_count = sizes.get(context_size, 1000)
    content = "Context test. " * (char_count // 14)

    return {
        "requested_size": context_size,
        "target_chars": char_count,
        "actual_chars": len(content),
        "content": content,
        "metadata": {
            "test_type": "context_window",
            "timestamp": datetime.now().isoformat()
        }
    }


# ==================== Tool Registry ====================

TOOLS = {
    "test_small_response": {
        "function": test_small_response,
        "schema": {
            "name": "test_small_response",
            "description": "Test minimal response size",
            "inputSchema": {"type": "object", "properties": {}, "required": []}
        }
    },
    "test_medium_response": {
        "function": test_medium_response,
        "schema": {
            "name": "test_medium_response",
            "description": "Test medium-sized response with configurable paragraphs",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "paragraphs": {"type": "integer", "description": "Number of paragraphs (default: 5)", "default": 5}
                },
                "required": []
            }
        }
    },
    "test_large_response": {
        "function": test_large_response,
        "schema": {
            "name": "test_large_response",
            "description": "Test large response - generates specified KB of data (WARNING: may exceed limits)",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "size_kb": {"type": "integer", "description": "Size in KB (default: 100, max recommended: 500)", "default": 100}
                },
                "required": []
            }
        }
    },
    "test_deep_nested_structure": {
        "function": test_deep_nested_structure,
        "schema": {
            "name": "test_deep_nested_structure",
            "description": "Test deeply nested JSON structures",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "depth": {"type": "integer", "description": "Nesting depth (default: 10)", "default": 10}
                },
                "required": []
            }
        }
    },
    "test_wide_structure": {
        "function": test_wide_structure,
        "schema": {
            "name": "test_wide_structure",
            "description": "Test wide structures with many keys",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "items": {"type": "integer", "description": "Number of items (default: 100)", "default": 100}
                },
                "required": []
            }
        }
    },
    "test_complex_types": {
        "function": test_complex_types,
        "schema": {
            "name": "test_complex_types",
            "description": "Test various data types and edge cases (unicode, special chars, etc.)",
            "inputSchema": {"type": "object", "properties": {}, "required": []}
        }
    },
    "test_array_processing": {
        "function": test_array_processing,
        "schema": {
            "name": "test_array_processing",
            "description": "Test processing large arrays with statistics",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "size": {"type": "integer", "description": "Array size (default: 1000)", "default": 1000}
                },
                "required": []
            }
        }
    },
    "test_string_operations": {
        "function": test_string_operations,
        "schema": {
            "name": "test_string_operations",
            "description": "Test long string handling and operations",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "length": {"type": "integer", "description": "String length (default: 1000)", "default": 1000}
                },
                "required": []
            }
        }
    },
    "test_metadata_heavy": {
        "function": test_metadata_heavy,
        "schema": {
            "name": "test_metadata_heavy",
            "description": "Test response with extensive metadata",
            "inputSchema": {"type": "object", "properties": {}, "required": []}
        }
    },
    "test_error_simulation": {
        "function": test_error_simulation,
        "schema": {
            "name": "test_error_simulation",
            "description": "Test different error scenarios",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "error_type": {
                        "type": "string",
                        "enum": ["none", "validation", "timeout", "custom"],
                        "description": "Type of error to simulate",
                        "default": "none"
                    }
                },
                "required": []
            }
        }
    },
    "test_multimodal_references": {
        "function": test_multimodal_references,
        "schema": {
            "name": "test_multimodal_references",
            "description": "Test references to various content types (images, docs, videos)",
            "inputSchema": {"type": "object", "properties": {}, "required": []}
        }
    },
    "test_context_window": {
        "function": test_context_window,
        "schema": {
            "name": "test_context_window",
            "description": "Test different context window sizes",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "context_size": {
                        "type": "string",
                        "enum": ["tiny", "small", "medium", "large", "huge", "maximum"],
                        "description": "Context size to test",
                        "default": "small"
                    }
                },
                "required": []
            }
        }
    }
}


# ==================== MCP Protocol ====================

@app.get("/")
def root():
    return {
        "name": "MCP Stress Test Server",
        "version": "1.0.0",
        "tools_count": len(TOOLS),
        "tools": list(TOOLS.keys()),
        "test_categories": {
            "response_sizes": ["small", "medium", "large", "context_window"],
            "structures": ["nested", "wide", "complex_types"],
            "processing": ["arrays", "strings"],
            "metadata": ["metadata_heavy"],
            "errors": ["error_simulation"],
            "references": ["multimodal_references"]
        }
    }


@app.post("/mcp")
async def mcp_handler(request: Request):
    body = await request.json()
    method = body.get("method")
    params = body.get("params", {})
    request_id = body.get("id", str(uuid.uuid4()))

    print(f"📥 MCP {method}")
    print(f"   Full request: {json.dumps(body, indent=2)}")

    if method == "initialize":
        return JSONResponse({
            "jsonrpc": "2.0",
            "id": request_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {
                    "name": "MCP Stress Test Server",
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
            response_size = len(json.dumps(result))
            print(f"✅ {tool_name} -> {response_size} bytes")

            return JSONResponse({
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "content": [{
                        "type": "text",
                        "text": json.dumps(result, indent=2)
                    }],
                    "isError": False
                }
            })
        except Exception as e:
            print(f"❌ {tool_name} -> Error: {e}")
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


@app.api_route("/mcp/manifest.json", methods=["GET", "HEAD"])
def manifest():
    manifest_data = {
        "schema_version": "v1",
        "name": "MCP Stress Test Server",
        "description": "Comprehensive MCP testing: limits, context, response sizes, data structures",
        "version": "1.0.0",
        "protocol_version": "2024-11-05",
        "capabilities": {"tools": {"listChanged": False}},
        "tools": [
            {"type": "function", "function": tool["schema"]}
            for tool in TOOLS.values()
        ]
    }
    return JSONResponse(manifest_data)


@app.options("/mcp")
async def mcp_options():
    return JSONResponse({"status": "ok"})


# ==================== Run ====================

if __name__ == "__main__":
    import uvicorn
    print("🚀 MCP Stress Test Server")
    print(f"📊 {len(TOOLS)} test tools loaded")
    print("🔧 Tests: response sizes, nesting, arrays, context, errors, etc.")
    uvicorn.run(app, host="0.0.0.0", port=8080)

# Test progression:
# 1. test_small_response - baseline
# 2. test_complex_types - data type handling
# 3. test_medium_response (paragraphs=10) - moderate size
# 4. test_wide_structure (items=50) - many keys
# 5. test_deep_nested_structure (depth=15) - nesting limits
# 6. test_array_processing (size=5000) - array handling
# 7. test_context_window (context_size="large") - context limits
# 8. test_large_response (size_kb=200) - large payload
# 9. test_metadata_heavy - complex metadata
# 10. test_error_simulation - error handling
