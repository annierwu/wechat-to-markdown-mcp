#!/usr/bin/env python3
"""
WeChat Article to Markdown MCP Server
For Alibaba Cloud Bailian Platform
"""

import json
import sys
import requests
from bs4 import BeautifulSoup
import re
import html2text
from urllib.parse import urlparse
from datetime import datetime


class MCPServer:
    def __init__(self):
        self.tools = {
            "convert_wechat_article": self.convert_wechat_article,
            "convert_webpage": self.convert_webpage,
            "extract_article_info": self.extract_article_info
        }

    def send_message(self, message):
        """Send MCP message"""
        print(json.dumps(message, ensure_ascii=False), flush=True)

    def read_message(self):
        """Read MCP message"""
        try:
            line = sys.stdin.readline()
            if not line:
                return None
            return json.loads(line.strip())
        except json.JSONDecodeError:
            return None

    def run(self):
        """Run MCP server main loop"""
        while True:
            message = self.read_message()
            if message is None:
                break
            self.handle_message(message)

    def handle_message(self, message):
        """Handle MCP message"""
        method = message.get("method")
        params = message.get("params", {})
        request_id = message.get("id")

        if method == "initialize":
            self.handle_initialize(request_id)
        elif method == "tools/list":
            self.handle_tools_list(request_id)
        elif method == "tools/call":
            self.handle_tool_call(request_id, params)
        else:
            self.send_error(request_id, -32601, "Method not found")

    def handle_initialize(self, request_id):
        """Handle initialize request"""
        response = {
            "jsonrpc": "2.0",
            "id": request_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {
                    "name": "wechat-to-markdown-mcp",
                    "version": "1.0.0"
                }
            }
        }
        self.send_message(response)

    def handle_tools_list(self, request_id):
        """Return available tools list"""
        tools = [
            {
                "name": "convert_wechat_article",
                "description": "Convert WeChat article to Markdown format",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "url": {
                            "type": "string",
                            "description": "WeChat article URL"
                        },
                        "include_images": {
                            "type": "boolean",
                            "description": "Whether to include image links",
                            "default": True
                        }
                    },
                    "required": ["url"]
                }
            },
            {
                "name": "convert_webpage",
                "description": "Convert any webpage to Markdown format",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "url": {
                            "type": "string",
                            "description": "Webpage URL"
                        },
                        "extract_content_only": {
                            "type": "boolean",
                            "description": "Whether to extract only main content",
                            "default": True
                        }
                    },
                    "required": ["url"]
                }
            },
            {
                "name": "extract_article_info",
                "description": "Extract article metadata (title, author, publish time)",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "url": {
                            "type": "string",
                            "description": "Article URL"
                        }
                    },
                    "required": ["url"]
                }
            }
        ]

        response = {
            "jsonrpc": "2.0",
            "id": request_id,
            "result": {"tools": tools}
        }
        self.send_message(response)

    def handle_tool_call(self, request_id, params):
        """Handle tool call"""
        tool_name = params.get("name")
        arguments = params.get("arguments", {})

        if tool_name not in self.tools:
            self.send_error(request_id, -32602, f"Tool '{tool_name}' not found")
            return

        try:
            result = self.tools[tool_name](**arguments)
            response = {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "content": [
                        {
                            "type": "text",
                            "text": json.dumps(result, ensure_ascii=False, indent=2)
                        }
                    ]
                }
            }
            self.send_message(response)
        except Exception as e:
            self.send_error(request_id, -32603, str(e))

    def send_error(self, request_id, code, message):
        """Send error response"""
        response = {
            "jsonrpc": "2.0",
            "id": request_id,
            "error": {"code": code, "message": message}
        }
        self.send_message(response)

    def convert_wechat_article(self, url, include_images=True):
        """Convert WeChat article to Markdown"""
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }

        response = requests.get(url, headers=headers, timeout=30)
        response.encoding = 'utf-8'
        soup = BeautifulSoup(response.text, 'html.parser')

        # Extract title
        title = ''
        title_elem = soup.find('h1', class_='rich_media_title') or soup.find('h2', class_='rich_media_title')
        if title_elem:
            title = title_elem.get_text(strip=True)
        if not title:
            title_elem = soup.find('title')
            if title_elem:
                title = title_elem.get_text(strip=True)

        # Extract author
        author = ''
        author_elem = soup.find('span', class_='profile_nickname') or soup.find('a', id='js_name')
        if author_elem:
            author = author_elem.get_text(strip=True)

        # Extract publish time
        publish_time = ''
        time_elem = soup.find('em', id='publish_time') or soup.find('span', class_='publish_time')
        if time_elem:
            publish_time = time_elem.get_text(strip=True)

        # Extract content
        content = ''
        content_elem = soup.find('div', id='js_content') or soup.find('div', class_='rich_media_content')

        if content_elem:
            if include_images:
                for img in content_elem.find_all('img'):
                    src = img.get('data-src') or img.get('src', '')
                    if src:
                        img['src'] = src
            content = str(content_elem)

        # Convert to Markdown
        h = html2text.HTML2Text()
        h.ignore_links = False
        h.ignore_images = not include_images
        h.body_width = 0
        h.unicode_snob = True

        markdown_content = h.handle(content)
        markdown_content = re.sub(r'\n{3,}', '\n\n', markdown_content)

        frontmatter = f"""---
title: {title}
author: {author}
date: {publish_time}
source: {url}
converted: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
---

"""

        return {
            "success": True,
            "title": title or "Untitled",
            "author": author or "Unknown",
            "publish_time": publish_time,
            "markdown": frontmatter + markdown_content,
            "url": url
        }

    def convert_webpage(self, url, extract_content_only=True):
        """Convert webpage to Markdown"""
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }

        response = requests.get(url, headers=headers, timeout=30)
        response.encoding = 'utf-8'
        soup = BeautifulSoup(response.text, 'html.parser')

        title = ''
        title_elem = soup.find('title')
        if title_elem:
            title = title_elem.get_text(strip=True)

        content = ''
        if extract_content_only:
            selectors = [
                'article', '.article-content', '.post-content',
                '.entry-content', '.content', 'main',
                '.main-content', '#content', '.post', '.article'
            ]
            for selector in selectors:
                elem = soup.select_one(selector)
                if elem:
                    content = str(elem)
                    break

        if not content:
            content = str(soup.find('body') or soup)

        h = html2text.HTML2Text()
        h.ignore_links = False
        h.ignore_images = False
        h.body_width = 0
        h.unicode_snob = True

        markdown_content = h.handle(content)
        markdown_content = re.sub(r'\n{3,}', '\n\n', markdown_content)

        frontmatter = f"""---
title: {title}
source: {url}
converted: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
---

"""

        return {
            "success": True,
            "title": title or "Untitled",
            "markdown": frontmatter + markdown_content,
            "url": url
        }

    def extract_article_info(self, url):
        """Extract article metadata"""
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }

        response = requests.get(url, headers=headers, timeout=30)
        response.encoding = 'utf-8'
        soup = BeautifulSoup(response.text, 'html.parser')

        title = ''
        title_elem = soup.find('h1', class_='rich_media_title') or soup.find('h2', class_='rich_media_title')
        if title_elem:
            title = title_elem.get_text(strip=True)
        if not title:
            title_elem = soup.find('title')
            if title_elem:
                title = title_elem.get_text(strip=True)

        author = ''
        author_elem = soup.find('span', class_='profile_nickname') or soup.find('a', id='js_name')
        if author_elem:
            author = author_elem.get_text(strip=True)

        publish_time = ''
        time_elem = soup.find('em', id='publish_time') or soup.find('span', class_='publish_time')
        if time_elem:
            publish_time = time_elem.get_text(strip=True)

        description = ''
        desc_elem = soup.find('meta', attrs={'name': 'description'})
        if desc_elem:
            description = desc_elem.get('content', '')

        return {
            "success": True,
            "title": title or "Untitled",
            "author": author or "Unknown",
            "publish_time": publish_time,
            "description": description,
            "url": url,
            "is_wechat": 'mp.weixin.qq.com' in url
        }


def main():
    """Entry point for the MCP server"""
    server = MCPServer()
    server.run()


if __name__ == "__main__":
    main()
