# GitHub 部署指南

## 快速开始

### 方法一：使用推送脚本（推荐）

1. **双击运行 `push_to_github.bat`**
   - 自动检查 Git 安装
   - 初始化 Git 仓库
   - 配置用户信息
   - 提交代码
   - 推送到 GitHub

2. **按提示操作**
   - 输入 GitHub 用户名和邮箱
   - 在 GitHub 创建新仓库
   - 输入仓库 URL
   - 完成推送

### 方法二：手动操作

#### 1. 安装 Git

下载地址：https://git-scm.com/download/win

#### 2. 初始化仓库

```bash
cd mcp_package
git init
```

#### 3. 配置 Git 用户

```bash
git config user.name "Your Name"
git config user.email "your.email@example.com"
```

#### 4. 添加文件并提交

```bash
git add .
git commit -m "Initial commit: WeChat to Markdown MCP Server"
```

#### 5. 创建 GitHub 仓库

1. 访问 https://github.com/new
2. 输入仓库名：`wechat-to-markdown-mcp`
3. 选择 Public（公开）或 Private（私有）
4. 点击 **Create repository**

#### 6. 关联远程仓库

```bash
git remote add origin https://github.com/YOUR_USERNAME/wechat-to-markdown-mcp.git
```

#### 7. 推送代码

```bash
git branch -M main
git push -u origin main
```

## 百炼平台配置

推送成功后，在百炼平台使用以下 JSON 配置：

```json
{
  "mcpServers": {
    "wechat-to-markdown": {
      "command": "uvx",
      "args": [
        "--from",
        "git+https://github.com/YOUR_USERNAME/wechat-to-markdown-mcp.git",
        "wechat-to-markdown-mcp"
      ]
    }
  }
}
```

**注意**：将 `YOUR_USERNAME` 替换为你的 GitHub 用户名。

## 私有仓库配置

如果仓库是私有的，需要添加 GitHub Token：

```json
{
  "mcpServers": {
    "wechat-to-markdown": {
      "command": "uvx",
      "args": [
        "--from",
        "git+https://YOUR_TOKEN@github.com/YOUR_USERNAME/wechat-to-markdown-mcp.git",
        "wechat-to-markdown-mcp"
      ]
    }
  }
}
```

获取 Token：
1. 访问 https://github.com/settings/tokens
2. 点击 **Generate new token**
3. 选择 `repo` 权限
4. 生成并复制 token

## 更新代码

修改代码后，重新推送：

```bash
git add .
git commit -m "Update: description of changes"
git push
```

百炼平台会自动拉取最新代码（可能需要重新部署）。

## 常见问题

### Q: 提示 "fatal: not a git repository"
A: 先运行 `git init` 初始化仓库

### Q: 提示 "Permission denied"
A: 需要配置 GitHub 认证，可以使用 HTTPS + Token 或 SSH 密钥

### Q: 推送后百炼平台无法访问
A: 
- 检查仓库是否为 Public
- 检查 URL 是否正确
- 检查代码是否有语法错误

### Q: 如何更新已部署的服务？
A: 推送新代码到 GitHub，然后在百炼平台重新部署

## 参考

- [GitHub Docs](https://docs.github.com/)
- [Git 教程](https://www.liaoxuefeng.com/wiki/896043488029600)
- [阿里云百炼 MCP 文档](https://help.aliyun.com/zh/model-studio/mcp-introduction)
