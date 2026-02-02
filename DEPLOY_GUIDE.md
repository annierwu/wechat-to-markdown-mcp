# 百炼平台 MCP 服务部署指南

## 目录结构

```
mcp_package/
├── wechat_to_markdown_mcp/
│   ├── __init__.py
│   └── server.py          # MCP 服务主代码
├── pyproject.toml         # Python 包配置
├── bailian_mcp_config.json # 百炼平台 JSON 配置
├── README.md
└── DEPLOY_GUIDE.md        # 本文件
```

## 部署方式

### 方式一：发布到 PyPI（推荐，公开使用）

#### 1. 准备环境

```bash
cd mcp_package
pip install build twine
```

#### 2. 构建包

```bash
python -m build
```

这会生成 `dist/` 目录，包含：
- `wechat_to_markdown_mcp-1.0.0-py3-none-any.whl`
- `wechat-to-markdown-mcp-1.0.0.tar.gz`

#### 3. 上传到 PyPI

```bash
twine upload dist/*
```

需要 PyPI 账号，上传后任何人都可以通过 `pip install wechat-to-markdown-mcp` 安装。

#### 4. 在百炼平台部署

1. 登录 [百炼控制台](https://bailian.console.aliyun.com/)
2. 进入 **MCP管理** → **创建MCP服务**
3. 选择 **uvx** 安装方式
4. 在 JSON 配置框中粘贴 `bailian_mcp_config.json` 的内容：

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

5. 填写服务信息：
   - **服务名称**: wechat-to-markdown-mcp
   - **描述**: Convert WeChat articles and webpages to Markdown
6. 点击 **提交部署**

---

### 方式二：本地安装（私有使用，不发布到 PyPI）

如果你不想公开这个包，可以本地安装后使用。

#### 1. 本地安装

```bash
cd mcp_package
pip install -e .
```

#### 2. 测试安装

```bash
wechat-to-markdown-mcp
```

按 `Ctrl+C` 退出。

#### 3. 在百炼平台部署

百炼平台需要能够访问你的包。有几种方式：

**方式 A：使用 Git 仓库**

将代码推送到 GitHub/GitLab，然后在百炼配置中引用：

```json
{
  "mcpServers": {
    "wechat-to-markdown": {
      "command": "uvx",
      "args": [
        "--from",
        "git+https://github.com/yourusername/wechat-to-markdown-mcp.git",
        "wechat-to-markdown-mcp"
      ]
    }
  }
}
```

**方式 B：使用私有 PyPI**

搭建私有 PyPI 服务器（如 pypiserver、Nexus 等），上传包后配置：

```json
{
  "mcpServers": {
    "wechat-to-markdown": {
      "command": "uvx",
      "args": [
        "--index-url",
        "https://your-private-pypi.com/simple",
        "wechat-to-markdown-mcp"
      ]
    }
  }
}
```

---

## 百炼平台配置说明

### JSON 配置格式

```json
{
  "mcpServers": {
    "<服务名称>": {
      "command": "uvx",           // 使用 uvx 运行
      "args": [
        "<包名>"                   // PyPI 包名或本地路径
      ],
      "env": {                     // 可选：环境变量
        "KEY": "value"
      }
    }
  }
}
```

### uvx 常用参数

- `uvx <package>` - 从 PyPI 安装并运行
- `uvx --from <path> <package>` - 从本地路径安装
- `uvx --index-url <url> <package>` - 使用指定 PyPI 源

---

## 测试部署

部署完成后，可以在百炼平台的 **MCP管理** → **服务列表** 中找到你的服务，点击 **测试** 按钮验证功能是否正常。

### 测试用例

**测试初始化：**
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "initialize",
  "params": {}
}
```

**测试工具列表：**
```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "method": "tools/list",
  "params": {}
}
```

**测试微信文章转换：**
```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "method": "tools/call",
  "params": {
    "name": "convert_wechat_article",
    "arguments": {
      "url": "https://mp.weixin.qq.com/s/example",
      "include_images": true
    }
  }
}
```

---

## 常见问题

### Q: 部署后提示 "Package not found"
A: 检查包名是否正确，如果是私有包，确保百炼平台能够访问你的包源。

### Q: 如何更新已部署的服务？
A: 
1. 更新代码版本号（`pyproject.toml` 中的 `version`）
2. 重新构建并上传
3. 在百炼平台重新部署

### Q: 可以设置访问权限吗？
A: 百炼平台支持设置 MCP 服务的访问权限，可以在服务详情页配置。

### Q: 如何查看调用日志？
A: 在百炼平台的 **MCP管理** → **服务详情** → **日志** 中查看。

---

## 参考文档

- [阿里云百炼 MCP 文档](https://help.aliyun.com/zh/model-studio/mcp-introduction)
- [MCP 协议规范](https://modelcontextprotocol.io/)
- [Python Packaging Guide](https://packaging.python.org/)
