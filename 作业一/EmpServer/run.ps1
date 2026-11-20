# ============================================================
# 一键启动 EMP 后端（Windows PowerShell）
# 1) 若未设置 MYSQL_PASSWORD 环境变量，会提示输入 MySQL 口令；
# 2) 若 target 下没有 jar，会自动执行 mvn package；
# 3) 前台启动 Spring Boot，Ctrl+C 停止。
# 用法：powershell -ExecutionPolicy Bypass -File EmpServer\run.ps1
# ============================================================

$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

if (-not $env:MYSQL_PASSWORD) {
    $secure = Read-Host -AsSecureString '请输入 MySQL root 口令'
    $bstr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secure)
    try {
        $env:MYSQL_PASSWORD = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($bstr)
    } finally {
        [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bstr)
    }
}

$jar = Get-ChildItem -Path 'target' -Filter 'emp-server-*.jar' -ErrorAction SilentlyContinue |
        Where-Object { $_.Name -notlike '*.original' } |
        Select-Object -First 1

if (-not $jar) {
    Write-Host '未找到 jar，正在执行 mvn -DskipTests package …' -ForegroundColor Yellow
    & mvn -DskipTests package
    if ($LASTEXITCODE -ne 0) { throw 'Maven 构建失败' }
    $jar = Get-ChildItem -Path 'target' -Filter 'emp-server-*.jar' |
            Where-Object { $_.Name -notlike '*.original' } |
            Select-Object -First 1
}

Write-Host "启动 $($jar.Name) … 接口根地址 http://localhost:8080/api" -ForegroundColor Green
& java -jar $jar.FullName
