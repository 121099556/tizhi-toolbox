<#
.SYNOPSIS
    体制技能工具箱 - GitHub 一键发布脚本
.DESCRIPTION
    自动创建 GitHub 远程仓库并推送本地代码
    使用前请确保已安装 gh CLI 或配置了 GitHub Personal Access Token
.PARAMETER GitHubUsername
    GitHub 用户名
.PARAMETER RepoName
    仓库名称（默认：tizhi-toolbox）
.PARAMETER Token
    GitHub Personal Access Token（如未配置环境变量则需提供）
.PARAMETER Private
    创建私有仓库（默认：公开仓库）
.EXAMPLE
    .\publish-to-github.ps1 -GitHubUsername yourname
    使用默认配置发布
.EXAMPLE
    $env:GITHUB_TOKEN="ghp_xxxx"; .\publish-to-github.ps1 -GitHubUsername yourname -Private
    使用 Token 创建私有仓库
#>

param(
    [Parameter(Mandatory=$true)]
    [string]$GitHubUsername,

    [string]$RepoName = "tizhi-toolbox",

    [string]$Token = "",

    [switch]$Private
)

$ErrorActionPreference = "Stop"
$gitPath = "C:\Program Files\Git\bin\git.exe"
if (-not (Test-Path $gitPath)) {
    $gitPath = "git"
}

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  体制技能工具箱 - GitHub 发布工具" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 检查当前目录
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $scriptDir
Write-Host "工作目录: $scriptDir" -ForegroundColor Gray

# 检查 git 仓库
if (-not (Test-Path ".git")) {
    Write-Host "错误：当前目录不是 Git 仓库" -ForegroundColor Red
    exit 1
}

# 获取 Token
if (-not $Token) {
    $Token = $env:GITHUB_TOKEN
}
if (-not $Token) {
    $Token = $env:GH_TOKEN
}

# 方法1：使用 gh CLI
$ghPath = Get-Command gh -ErrorAction SilentlyContinue
if ($ghPath) {
    Write-Host "检测到 gh CLI，使用 gh 创建仓库..." -ForegroundColor Green
    $visibility = if ($Private) { "--private" } else { "--public" }
    $repoFull = "$GitHubUsername/$RepoName"

    # 检查仓库是否已存在
    $repoCheck = gh repo view $repoFull 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "仓库 $repoFull 已存在，直接推送..." -ForegroundColor Yellow
    } else {
        Write-Host "创建仓库 $repoFull ..." -ForegroundColor Green
        gh repo create $repoFull $visibility --source=. --remote=origin --push
        if ($LASTEXITCODE -eq 0) {
            Write-Host ""
            Write-Host "✅ 发布成功！" -ForegroundColor Green
            Write-Host "仓库地址: https://github.com/$repoFull" -ForegroundColor Cyan
            exit 0
        } else {
            Write-Host "gh CLI 创建失败，尝试使用 API 方式..." -ForegroundColor Yellow
        }
    }
}

# 方法2：使用 GitHub API 创建仓库
if ($Token) {
    Write-Host "使用 GitHub API 创建仓库..." -ForegroundColor Green

    $visibility = if ($Private) { $true } else { $false }
    $body = @{
        name = $RepoName
        description = "体制技能工具箱 - 公文格式化、撰写、转换、检查、去AI味全流程统一技能包，基于GB/T 9704-2012"
        private = $visibility
        auto_init = $false
    } | ConvertTo-Json

    $headers = @{
        Authorization = "token $Token"
        Accept = "application/vnd.github.v3+json"
    }

    try {
        $response = Invoke-RestMethod -Uri "https://api.github.com/user/repos" -Method Post -Headers $headers -Body $body
        $repoUrl = $response.html_url
        $cloneUrl = $response.clone_url
        Write-Host "仓库创建成功: $repoUrl" -ForegroundColor Green
    } catch {
        if ($_.Exception.Response.StatusCode -eq 422) {
            Write-Host "仓库已存在，继续推送..." -ForegroundColor Yellow
            $repoUrl = "https://github.com/$GitHubUsername/$RepoName"
            $cloneUrl = "https://github.com/$GitHubUsername/$RepoName.git"
        } else {
            Write-Host "API 创建失败: $($_.Exception.Message)" -ForegroundColor Red
            Write-Host ""
            Write-Host "请手动创建仓库后运行以下命令：" -ForegroundColor Yellow
            Write-Host "  git remote add origin https://github.com/$GitHubUsername/$RepoName.git"
            Write-Host "  git branch -M main"
            Write-Host "  git push -u origin main"
            exit 1
        }
    }

    # 添加远程并推送
    $remoteCheck = & $gitPath remote 2>&1
    if ($remoteCheck -contains "origin") {
        & $gitPath remote set-url origin $cloneUrl
    } else {
        & $gitPath remote add origin $cloneUrl
    }

    & $gitPath branch -M main
    Write-Host "推送到远程仓库..." -ForegroundColor Green

    # 使用 Token 进行认证推送
    $pushUrl = $cloneUrl -replace "https://", "https://$GitHubUsername`:$Token@"
    & $gitPath push -u $pushUrl main

    if ($LASTEXITCODE -eq 0) {
        Write-Host ""
        Write-Host "✅ 发布成功！" -ForegroundColor Green
        Write-Host "仓库地址: $repoUrl" -ForegroundColor Cyan
        Write-Host ""
        Write-Host "后续更新只需运行: git push" -ForegroundColor Gray
        exit 0
    } else {
        Write-Host "推送失败，请检查网络和权限" -ForegroundColor Red
        exit 1
    }
}

# 方法3：手动模式（无 Token，无 gh CLI）
Write-Host ""
Write-Host "⚠️  未检测到 gh CLI 或 GitHub Token" -ForegroundColor Yellow
Write-Host ""
Write-Host "请按以下步骤手动发布：" -ForegroundColor Cyan
Write-Host ""
Write-Host "1. 在 GitHub 创建新仓库:" -ForegroundColor White
Write-Host "   访问: https://github.com/new" -ForegroundColor Gray
Write-Host "   仓库名: $RepoName" -ForegroundColor Gray
Write-Host "   描述: 体制技能工具箱 - 公文全流程处理技能包" -ForegroundColor Gray
Write-Host "   不要勾选 'Initialize this repository with a README'" -ForegroundColor Gray
Write-Host ""
Write-Host "2. 推送本地代码:" -ForegroundColor White
Write-Host "   git remote add origin https://github.com/$GitHubUsername/$RepoName.git" -ForegroundColor Gray
Write-Host "   git branch -M main" -ForegroundColor Gray
Write-Host "   git push -u origin main" -ForegroundColor Gray
Write-Host ""
Write-Host "3. 或者安装 gh CLI 后重新运行本脚本:" -ForegroundColor White
Write-Host "   下载: https://cli.github.com/" -ForegroundColor Gray
Write-Host "   认证: gh auth login" -ForegroundColor Gray
Write-Host ""

# 生成推送命令脚本
$pushScript = @"
`$env:Path = "C:\Program Files\Git\bin;" + `$env:Path
git remote add origin https://github.com/$GitHubUsername/$RepoName.git 2>`$null
git remote set-url origin https://github.com/$GitHubUsername/$RepoName.git
git branch -M main
git push -u origin main
"@
$pushScript | Out-File -FilePath ".\push-to-github.ps1" -Encoding utf8
Write-Host "已生成推送脚本: push-to-github.ps1" -ForegroundColor Green
Write-Host "创建仓库后运行该脚本即可推送" -ForegroundColor Gray
