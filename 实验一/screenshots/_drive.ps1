$ErrorActionPreference = "Continue"
$ADB = "D:\Android\Sdk\platform-tools\adb.exe"
$DIR = "D:\HOMEWORK\HomeWork\安卓\实验一\screenshots"
$DEV = "emulator-5554"

function Shot([string]$name) {
  & $ADB -s $DEV shell screencap -p /sdcard/_s.png 2>&1 | Out-Null
  & $ADB -s $DEV pull /sdcard/_s.png "$DIR\$name" 2>&1 | Out-Null
  $f = Get-Item "$DIR\$name" -ErrorAction SilentlyContinue
  if ($f) { "[shot] $name  $([math]::Round($f.Length/1KB,1)) KB" } else { "[shot] FAIL $name" }
}

function Tap([int]$x, [int]$y) {
  & $ADB -s $DEV shell input tap $x $y 2>&1 | Out-Null
  Start-Sleep -Milliseconds 900
}

function UiXml() {
  & $ADB -s $DEV shell uiautomator dump /sdcard/ui.xml 2>&1 | Out-Null
  & $ADB -s $DEV pull /sdcard/ui.xml "$DIR\_ui.xml" 2>&1 | Out-Null
  return "$DIR\_ui.xml"
}

function FindCenter([string]$text) {
  $p = UiXml
  if (-not (Test-Path $p)) { return $null }
  try { [xml]$x = Get-Content $p -Encoding UTF8 } catch { return $null }
  $n = $x.SelectNodes("//node") | Where-Object { $_.text -and ($_.text -like "*$text*") } | Select-Object -First 1
  if (-not $n) { return $null }
  $b = $n.bounds -replace '\[|\]', ' '
  $parts = $b.Trim() -split '\s+'
  if ($parts.Count -lt 2) { return $null }
  $p1 = $parts[0] -split ','; $p2 = $parts[1] -split ','
  return @([int](([int]$p1[0] + [int]$p2[0]) / 2), [int](([int]$p1[1] + [int]$p2[1]) / 2))
}

function TapText([string]$text) {
  $c = FindCenter $text
  if ($null -eq $c) { "[tap] NOTFOUND: $text"; return $false }
  Tap $c[0] $c[1]
  "[tap] $text -> ($($c[0]),$($c[1]))"
  return $true
}

function TypeText([string]$s) {
  $enc = $s -replace ' ', '%s'
  & $ADB -s $DEV shell "input text '$enc'" 2>&1 | Out-Null
  Start-Sleep -Milliseconds 500
}

function Back() {
  & $ADB -s $DEV shell input keyevent 4 2>&1 | Out-Null
  Start-Sleep -Milliseconds 900
}

function Home() {
  & $ADB -s $DEV shell am force-stop com.example.helloandroid 2>&1 | Out-Null
  Start-Sleep -Milliseconds 400
  & $ADB -s $DEV shell am start -n com.example.helloandroid/.MainActivity 2>&1 | Out-Null
  Start-Sleep -Milliseconds 1500
}

function ClearLog() { & $ADB -s $DEV logcat -c 2>&1 | Out-Null }

function SaveLog([string]$tag, [string]$file) {
  $t = & $ADB -s $DEV logcat -d -s $tag 2>&1
  $t | Out-File -FilePath "$DIR\$file" -Encoding utf8
  "[log] $file lines=$($t.Count)"
}

function FindButton([string]$text) {
  # 只找可点击控件，避免匹配到说明文字里的同名短语
  $p = UiXml
  if (-not (Test-Path $p)) { return $null }
  try { [xml]$x = Get-Content $p -Encoding UTF8 } catch { return $null }
  $n = $x.SelectNodes("//node") | Where-Object {
        $_.text -and ($_.text -like "*$text*") -and ($_.clickable -eq "true")
      } | Select-Object -First 1
  if (-not $n) { return $null }
  $b = $n.bounds -replace '\[|\]', ' '
  $pr = $b.Trim() -split '\s+'
  $p1 = $pr[0] -split ','; $p2 = $pr[1] -split ','
  return @([int](([int]$p1[0] + [int]$p2[0]) / 2), [int](([int]$p1[1] + [int]$p2[1]) / 2))
}

function TapButton([string]$text) {
  $c = FindButton $text
  if ($null -eq $c) { "[btn] NOTFOUND: $text"; return $false }
  Tap $c[0] $c[1]
  "[btn] $text -> ($($c[0]),$($c[1]))"
  return $true
}