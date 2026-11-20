# ============================================================
# EMP 接口回归脚本（PowerShell）
# 用法：先启动后端，然后在 Windows PowerShell 中执行
#   powershell -ExecutionPolicy Bypass -File EmpServer\test-api.ps1
# 依次验证：查询 → 新增 → 查单个 → 修改 → 删除 → 删除后应 404
# ============================================================

$ErrorActionPreference = 'Stop'
$base = 'http://localhost:8080/api'
$testEmpno = 9001

function Invoke-Json {
    param(
        [string]$Method,
        [string]$Path,
        [string]$Body
    )
    $params = @{
        Uri         = "$base$Path"
        Method      = $Method
        TimeoutSec  = 10
        ContentType = 'application/json; charset=utf-8'
    }
    if ($Body) {
        $params['Body'] = [System.Text.Encoding]::UTF8.GetBytes($Body)
    }
    return Invoke-RestMethod @params
}

function Show-Step {
    param([string]$Title, $Data)
    Write-Host "`n=== $Title ===" -ForegroundColor Cyan
    $Data | ConvertTo-Json -Depth 5
}

Write-Host '检查后端连通性…' -ForegroundColor Yellow
$ping = Invoke-Json -Method GET -Path '/ping'
if ($ping.code -ne 0) { throw '后端未启动或返回异常' }
Write-Host "后端正常，当前 EMP 记录数：$($ping.total)"

# 清理上次可能残留的测试数据
try { Invoke-Json -Method DELETE -Path "/emps/$testEmpno" | Out-Null } catch { }

$list = Invoke-Json -Method GET -Path '/emps'
Write-Host "`n=== 1. 查询列表（total=$($list.total)）===" -ForegroundColor Cyan
$list.data | Select-Object -First 3 | Format-Table empno, ename, job, hiredate, sal, comm, deptno -AutoSize

$body = @{
    empno    = $testEmpno
    ename    = '甘雄升'
    job      = 'Android开发'
    hiredate = '2026-11-13'
    sal      = 8888.00
    comm     = $null
    deptno   = 20
} | ConvertTo-Json -Compress

Show-Step '2. 新增员工（POST）' (Invoke-Json -Method POST -Path '/emps' -Body $body)
Show-Step '3. 按编号查询（GET）' (Invoke-Json -Method GET -Path "/emps/$testEmpno")

$update = @{
    ename    = '甘雄升'
    job      = 'Android开发工程师'
    hiredate = '2026-11-13'
    sal      = 9999.50
    comm     = 500.00
    deptno   = 30
} | ConvertTo-Json -Compress

Show-Step '4. 修改员工（PUT）' (Invoke-Json -Method PUT -Path "/emps/$testEmpno" -Body $update)
Show-Step '5. 删除员工（DELETE）' (Invoke-Json -Method DELETE -Path "/emps/$testEmpno")

Write-Host "`n=== 6. 删除后应返回 404 ===" -ForegroundColor Cyan
try {
    Invoke-Json -Method GET -Path "/emps/$testEmpno" | Out-Null
    Write-Host '异常：删除后仍能查询到该员工！' -ForegroundColor Red
    exit 1
} catch {
    Write-Host "符合预期：HTTP $($_.Exception.Response.StatusCode.value__)" -ForegroundColor Green
}

$final = Invoke-Json -Method GET -Path '/emps'
Write-Host "最终记录数：$($final.total)（应为 14）" -ForegroundColor Green
Write-Host "`n全部接口验证通过。" -ForegroundColor Green
