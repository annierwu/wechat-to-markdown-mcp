@echo off
chcp 936 >nul
title Push to GitHub

echo ==========================================
echo    Push MCP Package to GitHub
echo ==========================================
echo.

REM Check if git is installed
echo [1/5] Checking Git installation...
git --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Git not found. Please install Git first.
    echo Download: https://git-scm.com/download/win
    pause
    exit /b 1
)
echo     Git OK
echo.

REM Initialize git repository if not exists
if not exist .git (
    echo [2/5] Initializing Git repository...
    git init
    if errorlevel 1 (
        echo [ERROR] Failed to initialize Git repository
        pause
        exit /b 1
    )
    echo     Repository initialized
) else (
    echo [2/5] Git repository already exists
)
echo.

REM Configure git user if not set
git config user.name >nul 2>&1
if errorlevel 1 (
    echo [3/5] Configuring Git user...
    set /p git_name="Enter your GitHub username: "
    git config user.name "%git_name%"
    set /p git_email="Enter your GitHub email: "
    git config user.email "%git_email%"
    echo     Git user configured
) else (
    echo [3/5] Git user already configured
)
echo.

REM Add all files
echo [4/5] Adding files to Git...
git add .
if errorlevel 1 (
    echo [ERROR] Failed to add files
    pause
    exit /b 1
)
echo     Files added
echo.

REM Commit
echo [5/5] Committing changes...
git commit -m "Initial commit: WeChat to Markdown MCP Server"
if errorlevel 1 (
    echo [WARNING] Nothing to commit or commit failed
) else (
    echo     Changes committed
)
echo.

REM Check remote
git remote -v >nul 2>&1
if errorlevel 1 (
    echo.
    echo ==========================================
    echo    Configure GitHub Repository
echo ==========================================
    echo.
    echo Please create a new repository on GitHub:
    echo 1. Go to https://github.com/new
    echo 2. Enter repository name: wechat-to-markdown-mcp
    echo 3. Choose Public or Private
    echo 4. Click "Create repository"
    echo.
    set /p repo_url="Enter your repository URL: "
    
    git remote add origin %repo_url%
    if errorlevel 1 (
        echo [ERROR] Failed to add remote
        pause
        exit /b 1
    )
    echo     Remote added
) else (
    echo     Remote already configured
)
echo.

REM Push to GitHub
echo Pushing to GitHub...
git branch -M main
git push -u origin main
if errorlevel 1 (
    echo.
    echo [ERROR] Push failed. Common reasons:
    echo 1. You need to authenticate with GitHub
    echo 2. Repository URL is incorrect
    echo 3. Network issues
    echo.
    echo You can try pushing manually:
    echo   git push -u origin main
    pause
    exit /b 1
)

echo.
echo ==========================================
echo    Successfully pushed to GitHub!
echo ==========================================
echo.
echo Next steps for Bailian deployment:
echo.
echo 1. Go to https://bailian.console.aliyun.com/
echo 2. Create MCP Service with uvx
echo 3. Use this JSON config:
echo.
echo {
echo   "mcpServers": {
echo     "wechat-to-markdown": {
echo       "command": "uvx",
echo       "args": [
echo         "--from",
echo         "git+https://github.com/YOUR_USERNAME/wechat-to-markdown-mcp.git",
echo         "wechat-to-markdown-mcp"
echo       ]
echo     }
echo   }
echo }
echo.
echo Replace YOUR_USERNAME with your GitHub username
echo.
pause
