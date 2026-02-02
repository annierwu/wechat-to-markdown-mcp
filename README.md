# WeChat to Markdown MCP Server

MCP server for converting WeChat articles and webpages to Markdown format.

## Features

- Convert WeChat articles to Markdown with metadata extraction
- Convert any webpage to Markdown
- Extract article information (title, author, publish time)
- MCP protocol compliant for Alibaba Cloud Bailian platform

## Installation

```bash
pip install wechat-to-markdown-mcp
```

## Usage

### Command Line

```bash
wechat-to-markdown-mcp
```

### As a library

```python
from wechat_to_markdown_mcp.server import MCPServer

server = MCPServer()
server.run()
```

## Deploy to Alibaba Cloud Bailian

### Step 1: Publish to PyPI (Optional)

If you want to make it publicly available:

```bash
# Build package
python -m build

# Upload to PyPI
twine upload dist/*
```

### Step 2: Deploy to Bailian

1. Go to [Alibaba Cloud Bailian Console](https://bailian.console.aliyun.com/)
2. Navigate to **MCP Management** → **Create MCP Service**
3. Select **uvx** installation method
4. Paste the following JSON configuration:

```json
{
  "mcpServers": {
    "wechat-to-markdown": {
      "command": "uvx",
      "args": [
        "wechat-to-markdown-mcp"
      ]
    }
  }
}
```

5. Fill in service information:
   - **Name**: wechat-to-markdown-mcp
   - **Description**: Convert WeChat articles and webpages to Markdown
6. Click **Deploy**

### Alternative: Local/Private Deployment

If you don't want to publish to PyPI, you can:

1. Install locally:
```bash
cd mcp_package
pip install -e .
```

2. Use local package in Bailian:
```json
{
  "mcpServers": {
    "wechat-to-markdown": {
      "command": "uvx",
      "args": [
        "--from",
        "/path/to/your/package",
        "wechat-to-markdown-mcp"
      ]
    }
  }
}
```

## Available Tools

### 1. convert_wechat_article

Convert WeChat article to Markdown.

**Parameters:**
- `url` (string, required): WeChat article URL
- `include_images` (boolean, optional): Include image links, default: true

### 2. convert_webpage

Convert any webpage to Markdown.

**Parameters:**
- `url` (string, required): Webpage URL
- `extract_content_only` (boolean, optional): Extract only main content, default: true

### 3. extract_article_info

Extract article metadata.

**Parameters:**
- `url` (string, required): Article URL

## Development

```bash
# Install dependencies
pip install -r requirements.txt

# Run tests
echo '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' | python -m wechat_to_markdown_mcp.server
```

## License

MIT License
