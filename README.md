# Simple MCP Server Examples

Minimal, single-file MCP (Model Context Protocol) server implementations for ChatGPT and other AI assistants.

## Files

- **`simple_mcp_server.py`** - Basic working MCP server with 3 tools (echo, get_time, calculate)
- **`mcp_stress_test.py`** - Comprehensive stress testing server with 12 tools to test MCP limits
- **`mcp_server_with_redis_sse.py`** - Example with SSE (Server-Sent Events) and Redis stream integration
- **`simple_mcp_sse_test.py`** - Simple SSE implementation for real-time updates

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run the basic server
python3 simple_mcp_server.py

# Or run the stress test server
python3 mcp_stress_test.py
```

## Connecting to ChatGPT

1. Expose your local server (using ngrok or similar):
   ```bash
   ngrok http 8080
   ```

2. In ChatGPT:
   - Go to Settings → Connectors
   - Click "New Connector"
   - Enter your ngrok URL + `/mcp`: `https://your-url.ngrok-free.app/mcp`
   - Select "No authentication"
   - Click "Create"

3. Use the connector in chat:
   - Click "+" in the message box
   - Select "Use Connectors"
   - Choose your connector
   - Ask ChatGPT to use the tools

## Testing Manually

```bash
# Test the /mcp endpoint
curl -X POST http://localhost:8080/mcp \
  -H "Content-Type: application/json" \
  -d '{"method":"tools/list","id":"1"}'

# Call a tool
curl -X POST http://localhost:8080/mcp \
  -H "Content-Type: application/json" \
  -d '{"method":"tools/call","params":{"name":"get_time","arguments":{}},"id":"2"}'
```

## Stress Test Tools

The `mcp_stress_test.py` includes tests for:

- **Response sizes**: tiny → huge (up to 500KB+)
- **Data structures**: deep nesting, wide objects, complex types
- **Processing**: arrays, strings, metadata
- **Edge cases**: unicode, special characters, errors

### Recommended test progression:

1. `test_small_response` - baseline
2. `test_complex_types` - unicode, special chars
3. `test_medium_response` (paragraphs=20) - moderate size
4. `test_wide_structure` (items=200) - many keys
5. `test_deep_nested_structure` (depth=20) - nesting limits
6. `test_array_processing` (size=5000) - array handling
7. `test_context_window` (context_size="large") - context limits
8. `test_large_response` (size_kb=200) - large payload

## MCP Protocol Endpoints

All servers implement:

- `POST /mcp` - Main JSON-RPC 2.0 endpoint
- `GET /mcp/manifest.json` - Tool discovery
- `GET /health` - Health check
- `GET /` - Server info

Supported methods:
- `initialize` - Protocol handshake
- `tools/list` - List available tools
- `tools/call` - Execute a tool
- `ping` - Keep-alive

## Features

✅ Single-file implementations - easy to understand and modify
✅ No external dependencies except FastAPI/uvicorn
✅ Full CORS support
✅ Detailed logging
✅ MCP protocol 2024-11-05
✅ Works with ChatGPT connectors

## License

MIT

## Credits

Built with 🦔 for the MCP community
