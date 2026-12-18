#!/usr/bin/env pwsh
# test_ps1_seed_twin.ps1 — spec_gate_stophook.ps1 装机态行为腿夹具（2026-12-18·2.2.39→2.2.40 Loop K6 收口）
#
# 为什么不是直接跑随包件：随包 .ps1 的路径字面量用 `\` 分隔（Windows 专属正确形态），
#   在 macOS/Linux 的 PowerShell 上 `记忆蓝图\03_开发规范\...` 会变成一个含反斜杠的**单层目录名**，
#   于是所有存在性判定恒假——跑通了也证明不了 Windows 行为。
# 本夹具的姿势：把源件仅做「分隔符字面量」替换生成仿真件，替换前后差集由机械断言守住
#   （只许 `\`→`/` 出现在四条路径字面量上，⛔其他任何字节变化）；控制流与判定分支与源件一字不差。
# 边界如实声明：引擎由 -Engine 指定并回显版本——本机 macOS 默认 pwsh=PS7（PSCore，非 Windows 真机）；
#   Windows 真机对账在 CI 克隆仓 blt-win-ci-public 的 spec-gate-ps1 作业里跑（pwsh 7 + powershell 5.1 双引擎）。
#   仍未覆盖的边界：Stop 钩在端上真实会话结束时的触发时机不模拟（该件不在安装链执行面）。
# 用法：pwsh -File test_ps1_seed_twin.ps1 [-Source <随包/源侧 .ps1 路径>] [-Engine pwsh|powershell]
param([string]$Source = "", [string]$Engine = "pwsh")
$ErrorActionPreference = "Stop"
$EngineVer = ((& $Engine -NoProfile -Command '$PSVersionTable.PSVersion.ToString()' 2>&1) | Out-String).Trim()
Write-Output " 钩子执行引擎 $Engine · PowerShell $EngineVer"
if (-not $Source) {
    $Source = Join-Path (Split-Path -Parent $PSScriptRoot) "脚本中心\守卫\spec_gate_stophook.ps1"
    if (-not (Test-Path -LiteralPath $Source)) {
        $Source = "/Users/juventini10/个人AI档案/脚本中心/守卫/spec_gate_stophook.ps1"
    }
}
if (-not (Test-Path -LiteralPath $Source)) { Write-Output "FAIL 被测件不存在: $Source"; exit 2 }

$orig = Get-Content -LiteralPath $Source -Raw
# 语法解析腿（对**源件本体**，⛔仿真件替代——源件才是出货字节）
$errs = $null; $tokens = $null
[System.Management.Automation.Language.Parser]::ParseFile($Source, [ref]$tokens, [ref]$errs) | Out-Null
if ($errs -and $errs.Count -gt 0) { Write-Output "FAIL 源件语法解析: $($errs[0].Message)"; exit 1 }
Write-Output "  ✅ 语法解析 源件 0 错（token $($tokens.Count)）"

# 仿真件：仅替换三条路径字面量的分隔符
$sim = $orig.Replace('"记忆蓝图\03_开发规范\Skill架构规范"', '"记忆蓝图/03_开发规范/Skill架构规范"')
$sim = $sim.Replace('"脚本中心\守卫\spec_gate.py"', '"脚本中心/守卫/spec_gate.py"')
$sim = $sim.Replace('".cache\spec_gate\last_ok"', '".cache/spec_gate/last_ok"')
$sim = $sim.Replace('"pages\manifest.json"', '"pages/manifest.json"')
$diffCount = 0
for ($i = 0; $i -lt [Math]::Max($orig.Length, $sim.Length); $i++) { if ($orig[$i] -ne $sim[$i]) { $diffCount++ } }
$backslashLeft = ([regex]::Matches($sim, '\\')).Count - ([regex]::Matches($orig, '\\')).Count
if ($orig.Split("`n").Count -ne $sim.Split("`n").Count) { Write-Output "FAIL 仿真件行数与源件不等（改动越界）"; exit 1 }
if ($sim.Replace('\', '/') -ne $orig.Replace('\', '/')) {
    Write-Output "FAIL 仿真件除分隔符外与源件不同（夹具不忠实·本绿不可信）"; exit 1
}
Write-Output "  ✅ 仿真件忠实 仅分隔符差 $diffCount 字节·反斜杠净变化 $backslashLeft·行数一致"

$root = Join-Path ([IO.Path]::GetTempPath()) ("ps1twin_" + [Guid]::NewGuid().ToString("N").Substring(0, 8))
$homeS = Join-Path $root "home"; $mc = Join-Path $root "mc"
$spec = Join-Path $mc "记忆蓝图/03_开发规范/Skill架构规范"
$gdir = Join-Path $mc "脚本中心/守卫"
New-Item -ItemType Directory -Force -Path (Join-Path $spec "pages") | Out-Null
New-Item -ItemType Directory -Force -Path $gdir | Out-Null
$simPath = Join-Path $root "sim.ps1"
# 仿真件带 BOM 落盘：源件本体即 UTF-8 BOM，且 -Engine powershell（5.1）读无 BOM 的 UTF-8
# 会按 ANSI 解码——中文路径字面量变乱码 ⇒ 5.1 腿出假红（夹具病·非产品病）。
Set-Content -LiteralPath $simPath -Value $sim -Encoding utf8BOM
# 假闸解释器：Windows runner 上 python3 不一定存在，取本机实际可用的解释器绝对路径
$PyExe = (Get-Command python3 -ErrorAction SilentlyContinue).Source
if (-not $PyExe) { $PyExe = (Get-Command python -ErrorAction SilentlyContinue).Source }
if (-not $PyExe) { Write-Output "FAIL 夹具无 python 解释器（假闸无法落地）"; exit 2 }
# 假闸：留痕调用顺序（argv 追加到 called.log），退出码由夹具控制
$fakeGate = @'
import os, sys
d = os.environ["SPECGATE_FIX"]
with open(os.path.join(d, "called.log"), "a", encoding="utf-8") as f:
    f.write(" ".join(sys.argv[1:]) + "\n")
sys.exit(int(open(os.path.join(d, "exit_code"), encoding="utf-8").read().strip()))
'@
Set-Content -LiteralPath (Join-Path $gdir "spec_gate.py") -Value $fakeGate -Encoding UTF8
Set-Content -LiteralPath (Join-Path $spec "Skill架构规范.md") -Value "# Skill架构规范（夹具）`n" -Encoding UTF8
Set-Content -LiteralPath (Join-Path $spec "pages/01.md") -Value "## 一`n" -Encoding UTF8
$stamp = Join-Path $homeS ".cache/spec_gate/last_ok"
function Get-Called {
    $t = Get-Content -LiteralPath (Join-Path $mc "called.log") -Raw -ErrorAction SilentlyContinue
    if (-not $t) { return "" }
    return $t.Trim()
}
$pass = 0; $fail = 0

# 目标 OS 自适配：Windows 上 PowerShell 的 $HOME 优先取 USERPROFILE（不认自设 HOME），
# 两个变量必须同值，否则钩子把绿标写进真实用户目录、夹具在沙箱里判不存在＝假红。
function Invoke-Hook {
    $env:HOME = $homeS
    $env:USERPROFILE = $homeS
    $env:BULUOTUO_MEMORY_CENTER = $mc
    $env:MEMORY_CENTER = $mc
    $env:SPECGATE_FIX = $mc
    $env:PYTHON = $PyExe
    $out = (& $Engine -NoProfile -File $simPath 2>&1 | Out-String)
    return @{ out = $out.Trim(); rc = $LASTEXITCODE }
}
function Rec([bool]$ok, [string]$name, [string]$detail) {
    if ($ok) { Write-Output "  ✅ $name"; $script:pass++ }
    else { Write-Output "  ❌ $name ｜ $detail"; $script:fail++ }
}

# 正例：假闸绿 → 落绿标
Set-Content -LiteralPath (Join-Path $mc "exit_code") -Value "0" -NoNewline
Set-Content -LiteralPath (Join-Path $mc "called.log") -Value "" -NoNewline
if (Test-Path -LiteralPath $stamp) { Remove-Item -LiteralPath $stamp -Force }
$r = Invoke-Hook
Rec ($r.rc -eq 0 -and (Test-Path -LiteralPath $stamp)) "正例 假闸绿→落绿标 rc=$($r.rc)" "out=$($r.out.Substring(0,[Math]::Min(90,$r.out.Length)))"

# 负例：假闸红 → ⛔不落绿标
Set-Content -LiteralPath (Join-Path $mc "exit_code") -Value "1" -NoNewline
if (Test-Path -LiteralPath $stamp) { Remove-Item -LiteralPath $stamp -Force }
$r = Invoke-Hook
Rec ($r.out -match "FAILED" -and -not (Test-Path -LiteralPath $stamp)) "负例 假闸红→打 FAILED·不落绿标" "rc=$($r.rc) 绿标=$(Test-Path -LiteralPath $stamp)"

# 对照：绿标比规范新 → 不调闸不出声
Set-Content -LiteralPath (Join-Path $mc "exit_code") -Value "0" -NoNewline
Set-Content -LiteralPath (Join-Path $mc "called.log") -Value "" -NoNewline
New-Item -ItemType Directory -Force -Path (Split-Path -Parent $stamp) | Out-Null
New-Item -ItemType File -Force -Path $stamp | Out-Null
(Get-Item -LiteralPath $spec).LastWriteTime = (Get-Date).AddHours(-2)
(Get-Item -LiteralPath (Join-Path $spec "Skill架构规范.md")).LastWriteTime = (Get-Date).AddHours(-2)
(Get-Item -LiteralPath $stamp).LastWriteTime = Get-Date
$r = Invoke-Hook
$called = Get-Called
Rec ($r.rc -eq 0 -and $r.out -eq "" -and $called -eq "") "对照 零变更→不调闸不出声" "out=[$($r.out)] 调闸=[$called]"

# 对照②：规范目录缺失 → 静默（exit_code=1 造分辨力：无守卫时必打 FAILED）
Set-Content -LiteralPath (Join-Path $mc "exit_code") -Value "1" -NoNewline
Set-Content -LiteralPath (Join-Path $mc "called.log") -Value "" -NoNewline
if (Test-Path -LiteralPath $stamp) { Remove-Item -LiteralPath $stamp -Force }
$bak = Join-Path $root "spec_bak"
Move-Item -LiteralPath $spec -Destination $bak
$r = Invoke-Hook
$noStamp = -not (Test-Path -LiteralPath $stamp)
$called2 = Get-Called
Move-Item -LiteralPath $bak -Destination $spec
Rec ($r.rc -eq 0 -and $r.out -eq "" -and $called2 -eq "" -and $noStamp) "对照② 规范目录缺失→静默不调闸" "rc=$($r.rc) out=[$($r.out)] 调闸=[$called2] 绿标=$(-not $noStamp)"

# 自愈：manifest 缺失 → 先 --write-manifest 再 --check
Set-Content -LiteralPath (Join-Path $mc "exit_code") -Value "0" -NoNewline
Set-Content -LiteralPath (Join-Path $mc "called.log") -Value "" -NoNewline
if (Test-Path -LiteralPath $stamp) { Remove-Item -LiteralPath $stamp -Force }
$mfg = Join-Path $spec "pages/manifest.json"
if (Test-Path -LiteralPath $mfg) { Remove-Item -LiteralPath $mfg -Force }
(Get-Item -LiteralPath $spec).LastWriteTime = Get-Date
(Get-Item -LiteralPath (Join-Path $spec "Skill架构规范.md")).LastWriteTime = Get-Date
$r = Invoke-Hook
$lines = @((Get-Called) -split "`n" | Where-Object { $_ -ne "" })
Rec ($lines.Count -ge 2 -and $lines[0] -match "--write-manifest" -and $lines[1] -match "--check") "自愈 manifest 缺失→先重算再判闸" "痕=$(($lines -join '|'))"

# 对照③：manifest 在位 → ⛔不重算
Set-Content -LiteralPath (Join-Path $mc "called.log") -Value "" -NoNewline
Set-Content -LiteralPath $mfg -Value "{}" -NoNewline
(Get-Item -LiteralPath $spec).LastWriteTime = Get-Date
(Get-Item -LiteralPath (Join-Path $spec "Skill架构规范.md")).LastWriteTime = Get-Date
if (Test-Path -LiteralPath $stamp) { Remove-Item -LiteralPath $stamp -Force }
$r = Invoke-Hook
$notRecalc = -not ((Get-Called) -match "--write-manifest")
Rec ($notRecalc -and $r.rc -eq 0) "对照③ manifest 在位→只判闸不重算（自愈幂等）" "痕=$(Get-Called)"

Write-Output "===== spec_gate_stophook.ps1 行为腿: $pass 通过 / $fail 失败（分母 $($pass + $fail) 派生自实跑计数·引擎 $Engine / PowerShell $EngineVer） ====="
Remove-Item -LiteralPath $root -Recurse -Force -ErrorAction SilentlyContinue
if ($fail -eq 0) { exit 0 } else { exit 1 }
