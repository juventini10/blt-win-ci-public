#!/bin/bash
# version: v1.10 -- frontmatter version truth gate (pre-commit slot 5)
# v1.10 (2026-12-14·Qoder Desktop·嵌入模板 version 误判根治): 版本提取改走 fm_block 结构边界，与 :192 豁免判据同源。
#   病灶实证：unknown-unknown-headers.md ×3（clock-loop/daily-buddy/shall-we-talk）真 frontmatter 只有
#   normative_vocab 无 version，全文 `grep -m1 '^version:'` 命中正文内嵌「悬置区.md 模板」的 v0.2
#   ⇒ 措辞还原（归属/记录者 你口径对齐真源 未知未知/悬置区.md:75,77 与 append_claim.py:69,71）即被 R1 拦；
#   升号会污染模板语义（真源悬置区.md 是 v0.1.5，早已与模板示例值 v0.2 不同步）。
#   v1.7 只把豁免判据换成结构边界、版本提取仍是全文＝同一病灶半成品，本次补齐
#   （与 :44「Files without frontmatter are outside the version system (exempt)」意图同源）。
#   夹具补 P6（嵌入模板不当本件身份·放行）＋N5（真FM未抬仍拦·证⛔放松真拦面）＋MUT-FM（退回全文必翻红）。
#   ⚠️ MUT-FM 首版踩自指件：整串 replace 的锚点 old=/new= 自身含同形执行串行，replace 命中**锚点定义**
#   而放过真执行行＝变异空转、P6 照样绿、变异钉假过（本端 2026-12-14 亲踩）；改行级定位＋唯一性 assert
#   （检测器自指件同族·#C0318 三治法之「拼接构造/动态派生」不适用，此处用行首形态区分）。
# v1.9 (2026-12-14·Qoder Desktop·R3 历史唯一性判据词边界根治): 本端提交交接单 v1.3 时亲踩——
#   旧判据 `git log -S"version: $new_ver"` 是子串计数，正文里引用他件的 `version: v1.3.211`
#   让前缀 v1.3 被当成「已被占用」⇒ 合法抬号每次假红（真撞号反而只能靠运气撞出）。
#   改 -G ERE＋转义点号＋尾边界 ([^0-9.]|$)；夹具补 P5（前缀碰撞不误拦）＋MUT-PREFIX（退回 -S 必翻红）。
#   同源：changelog_guard v1.13 绑定律 occfirst「词边界拒子串冒充」（§3.4 绑定律）。
# v1.8 (2026-12-13·Qoder Desktop·TTL 正门 × R1 结构互锁根治): 新增「戳复审豁免」＋--self-test 夹具面。
#   病灶实证：`ttl_expiry_guard.py --renew` 正门按设计只重写 `[TTL: …]` 戳不抬 frontmatter 版本，而 R1 判
#   「内容变而版本未变＝身份说谎」⇒ 任何经正门复审的件都提交不进去（本端 2026-12-13 23:0x 两件亲踩，
#   一件靠自抬版本＋补沿革绕过手工通道、另一件因 version 是全集共用集指针无法自抬而只能落盘不入库）。
#   根治＝承认 TTL 戳复审不是内容修订：判据「把 HEAD 与暂存 blob 的全部 [TTL:…] 括号抹掉后字节面全等」
#   ＋「改写后的每条戳含正门签名 复审」，两条同时成立才豁免 R1，并显形计数行——依 §十四 写侧闸边界态
#   出口三律（让行可以，静默不行·真源=守卫编写规范 v1.2.358）。⛔不是 env 开关、⛔不是白名单、⛔不 --no-verify。
#   同轮附带修 R5 域错（潜在误归因）：R5 判据域是 archive_root 的 技能配置/，当当前仓 ≠ archive_root 时
#   显形跳过而非拿他仓 staged 去评作者机 SKILL.md（夹具态与此同判据·非测试专用后门）。
#   --self-test 9 例＝放行 4＋拦截 4＋变异钉 1（MUT-STAMP-ACK 证拦截腿有牙），§3.9 登记自证＋#C067 双关验证。
# v1.7 (2026-12-13·Qoder Desktop·读窗普查 A/B): 快照豁免判据从「头15行」改「frontmatter 块」——见 fm_block 注。
#   ⚠️ 号账更正：本件头注原停在 v1.5，而 变更日志 2026-11-29 MiniMax Code 行已占用 v1.6
#   （声明驱动根定位，代码在件内、头注未同步＝他端账实漂移，本端不代改其账）→ 本回合改动改记 v1.7。
# v1.5 (2026-10-21): 快照类豁免（V2.2.8 clock-loop 快照死结根治·你令落地）——
#   固化引用件（frontmatter 带 source_skill / 非URL source + ^version:）的 version 是「源版本指针」
#   而非「本文件内容地址」：sync_guard + check_cured_snapshot 强制 version≡源，而本守卫 R1 又要求
#   「内容变→bump version」，两把尺在同一字段互斥（单字段双语义）——bump 即破 version≡源，不 bump 即破本守卫，
#   级联手工对齐每轮重演。根治=承认固化件 version 唯一语义是源指针，其内容变由 mirror-sync/_deident 字节面守，
#   本守卫对它免 R1/R2/R3/R4（与 CHANGELOG 台账豁免同理·双记账）。判据与 sync_guard.extract_references_versions 同口径。
# v1.4 (2026-08-30): R4 severity fixed -- from "any duplicate in the staged blob" to
#   "duplicate count increased by this commit". Reason: 4 files already carry duplicate
#   entry versions in HEAD, so the absolute test pinned those files for everyone (a gate
#   that blocks unrelated commits gets worked around, which is worse than no gate).
#   Pre-existing collisions now print as 预存 info and are queued to the owning end.
# R3/R4 (v1.3, 2026-08-29): cross-end concurrent version-collision root cure.
#   Live proof 2026-08-29: 06-跨端适配规范.md ended up with TWO v1.20 changelog entries
#   and 01-脚本架构设计通用规范.md double-claimed v1.3.33 -- WorkBuddy and ZCode bumped
#   independently the same day; R1/R2 are blind to "new version already used by someone else"
#   and to "duplicate entry in same file". Anchor: 愿景① detection must not rely on human
#   discipline; 立场卡 S014 机械是药.
# Principle: frontmatter version = addressable identity of content state.
#   Content changed while version unchanged = lying identity; every downstream
#   consumer (changelog_guard ver-diff / recall verify / rollback) builds on a fake address.
# Anchor: S257 "detection must not rely on human discipline". Live proof 2026-08-23:
#   2 files bumped their INTERNAL changelog section but left frontmatter stale.
# Scope: staged .md files differing from HEAD where either side declares 'version:'.
#   Files without frontmatter are outside the version system (exempt);
#   brand-new files exempt (first declaration); deletions exempt.
# Rules:
#   R1 content changed + new version == HEAD version  -> block (bump patch)
#   R2 HEAD had version + new content drops the line -> block (no silent identity erasure)
set -uo pipefail
fail=0
# norm：剥 `version:` 前缀 + 两侧引号 + 尾空白
#   2026-11-29 修：原式 s/["']?[[:space:]]*$/ 只匹配末尾可选引号 ⇒ 带引号的
#   `version: "1.2.15"` 剥成 `"1.2.15`（开引号残留）⇒ 与 CHANGELOG 顶条
#   `1.2.15` 永不相等 ⇒ R1 恒不触发（牙被静默磨平）。R5 复用本函数，一并根治。
norm() { sed -E 's/^version:[[:space:]]*//; s/^["'"'"']//; s/["'"'"'][[:space:]]*$//; s/[[:space:]]+$//'; }

# frontmatter 块提取（v1.6）：首行 --- 起、次个 --- 止；无 frontmatter → 空输出
#   ⛔用「头 N 行」代替结构边界：N 是排版代理，YAML 折行一多就把判据挤出窗外
fm_block() {
  awk 'NR==1 && $0 ~ /^[[:space:]]*---[[:space:]]*$/ {inf=1; next}
       inf && $0 ~ /^[[:space:]]*---[[:space:]]*$/ {exit}
       inf {print}
       !inf {exit}'
}
# duplist <rev-spec> -- changelog entry versions occurring >1 in that blob, as "v=count"
#   形态覆盖（2026-11-29 扩）：`^- v1.2.3`（规范类顶格形态）｜`^### v1.2.3`（Skill 类标题形态）
#   原正则只认顶格 `- v` ⇒ Skill 的 `### v` 形态完全未进检测面（good-good-study 撞号实证）
duplist() {
  git show "$1" 2>/dev/null | grep -E '^(### |#### |- )v[0-9]+([.][0-9]+)+[（( ]' \
    | sed -E 's/^(### |#### |- )(v[0-9]+([.][0-9]+)+).*/\2/' | sort | uniq -c | awk '$1>1{print $2"="$1}'
}
# v1.8 戳复审豁免判据（⛔另写第二套：本函数是「TTL 括号」形态的唯一解析位，与 ttl_expiry_guard.py
#   的 STAMP_RE 同形态——该件写戳时保证 [TTL: … ] 内无裸 ']'，含 ']' 的畸形串归一后两侧残文不等⇒不豁免＝fail-closed）
strip_ttl() { sed -E 's/\[TTL:[^]]*\]//g'; }
stamps() { grep -oE '\[TTL:[^]]*\]' | sort; }
# ttl_ack <path>：暂存 blob 与 HEAD 仅在 [TTL:…] 括号内不同，且改写后的戳带正门签名「复审」
ttl_ack() {
  local f="$1" added
  [ "$(git show "HEAD:$f" 2>/dev/null | strip_ttl)" = "$(git show ":$f" 2>/dev/null | strip_ttl)" ] || return 1
  added=$(comm -13 <(git show "HEAD:$f" 2>/dev/null | stamps) <(git show ":$f" 2>/dev/null | stamps))
  [ -n "$added" ] || return 1
  ! printf '%s\n' "$added" | grep -qv '复审'
}
STAMP_ACKS=""

# ── --self-test（v1.8 新增·9 例＝放行4＋拦截4＋变异钉1）──
#   纪律来源：§3.9 登记自证律（写了入口≠能被体检）＋立场卡 #C067「门禁必须真机双关验证」
#   （放行侧与拦截侧都要在真 git 仓里跑过）＋§十五 律四延伸「夹具输入面必须含生产入口」
#   ⇒ 本夹具走真 `git init`／真 `git add`／真跑本件，⛔不在函数层自证（ttl_expiry v0.6 接线反例同族）。
self_test() {
  ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
  GUARD_SELF="$ROOT/version_truth_guard.sh"
  [ -f "$GUARD_SELF" ] || { echo "❌ 夹具：找不到守卫本体 $GUARD_SELF"; return 2; }
  WORK="$ROOT/../logs/vt-selftest-$(date +%Y%m%d-%H%M%S)"
  mkdir -p "$WORK/repo" || { echo "❌ 夹具目录创建失败：$WORK"; return 2; }
  cd "$WORK/repo" || return 2
  git init -q . >/dev/null 2>&1
  git config user.email vt@fixture.local >/dev/null 2>&1
  git config user.name vt-fixture >/dev/null 2>&1
  pass=0; fail=0; failed=""
  HEAD_A=$'---\nversion: v1.0\n---\n- 条款甲 [TTL: 90d | 过期: 2027-01-01]\n- 条款乙 正文行\n'
  NEW_A_ACK=$'---\nversion: v1.0\n---\n- 条款甲 [TTL: 90d | 过期: 2027-03-13（复审 2026-12-13·依据=条文仍有效）]\n- 条款乙 正文行\n'
  NEW_A_NACK=$'---\nversion: v1.0\n---\n- 条款甲 [TTL: 90d | 过期: 2099-01-01]\n- 条款乙 正文行\n'
  NEW_A_SMUG=$'---\nversion: v1.0\n---\n- 条款甲 [TTL: 90d | 过期: 2027-03-13（复审 2026-12-13）]\n- 条款乙 正文行（本轮顺手改了条款文字）\n'
  NEW_A_DROP=$'---\nversion: v1.0\n---\n- 条款甲 [TTL: 90d | 过期: 2027-03-13（复审 2026-12-13）]\n'
  NEW_B_BUMP=$'---\nversion: v1.1\n---\n- 条款甲 [TTL: 90d | 过期: 2027-01-01]\n- 条款乙 正文行改了\n'
  NEW_B_EDIT=$'---\nversion: v1.0\n---\n- 条款甲 [TTL: 90d | 过期: 2027-01-01]\n- 条款乙 正文行改了\n'
  NEW_CL=$'---\nversion: v1.0\n---\n- v1.0 追加一条台账内容\n'
  NEW_SNAP=$'---\nversion: v1.0\nsource_skill: some-skill\n---\n- 快照正文改了\n'
  HEAD_P=$'---\nversion: v1.0\n---\n- 正文引用他件 `version: v1.1.7` 的账面说明\n'
  NEW_P=$'---\nversion: v1.1\n---\n- 正文引用他件 `version: v1.1.7` 的账面说明（本轮补一句）\n'
  # v1.10 嵌入模板夹具（实证源=unknown-unknown-headers.md ×3）：真 frontmatter 无 version，
  #   正文内嵌「悬置区.md 模板」自带 version: v0.2 —— 措辞改动不得被当本件身份变更。
  HEAD_TMPL=$'---\nnormative_vocab: "RFC2119-equivalent"\n---\n\n## 悬置区.md 模板\n\n---\nversion: v0.2\n- 归属: 用户盲区|AI盲区\n'
  NEW_TMPL=$'---\nnormative_vocab: "RFC2119-equivalent"\n---\n\n## 悬置区.md 模板\n\n---\nversion: v0.2\n- 归属: 你盲区|AI盲区\n'
  # v1.10 反向夹具：真 frontmatter 有 version 且正文另有嵌入 version —— 真身份版本未抬仍须拦
  HEAD_MIX=$'---\nversion: v1.0\n---\n- 条款甲\n\n---\nversion: v0.2\n- 嵌入模板\n'
  NEW_MIX=$'---\nversion: v1.0\n---\n- 条款甲改了\n\n---\nversion: v0.2\n- 嵌入模板\n'
  init_case() { rm -f ./*.md; printf '%s' "$HEAD_A" > a.md; printf '%s' "$HEAD_A" > b.md; printf '%s' "$HEAD_P" > c.md; printf '%s' "$HEAD_A" > CHANGELOG.md; printf '%s' "$HEAD_A" > snap.md; printf '%s' "$HEAD_TMPL" > tmpl.md; printf '%s' "$HEAD_MIX" > mix.md; git add -A >/dev/null 2>&1; git commit -qm base >/dev/null 2>&1; }
  # run_case <标签> <文件> <新内容> <期望rc> <期望子串> [守卫路径覆盖]
  run_case() {
    tag="$1"; file="$2"; body="$3"; want_rc="$4"; want="$5"; gd="${6:-$GUARD_SELF}"
    init_case
    printf '%s' "$body" > "$file"
    git add -A >/dev/null 2>&1
    out=$(bash "$gd" 2>&1); rc=$?
    ok=1
    [ "$rc" = "$want_rc" ] || ok=0
    [ -z "$want" ] || printf '%s' "$out" | grep -qF -- "$want" || ok=0
    if [ "$ok" = "1" ]; then pass=$((pass+1)); echo "✅ $tag (rc=$rc)"
    else fail=$((fail+1)); failed="$failed $tag"; echo "❌ $tag 期望rc=$want_rc 实=$rc 期望含=[$want]"; printf '%s\n' "$out" | sed 's/^/     /' | tail -4; fi
    git reset -q >/dev/null 2>&1; git checkout -q -- . >/dev/null 2>&1
  }
  run_case "P1 戳复审豁免放行" a.md "$NEW_A_ACK" 0 "戳复审豁免"
  run_case "N1 无正门签名不放行" a.md "$NEW_A_NACK" 1 "BLOCK"
  run_case "N2 夹带正文改动不放行" a.md "$NEW_A_SMUG" 1 "BLOCK"
  run_case "N3 版本行消失仍拦R2" a.md "$NEW_A_DROP" 1 "BLOCK"
  run_case "P2 抬版本＋正文改动放行" b.md "$NEW_B_BUMP" 0 ""
  run_case "N4 正文改动不抬版本仍拦" b.md "$NEW_B_EDIT" 1 "BLOCK"
  run_case "P3 台账类CHANGELOG仍豁免" CHANGELOG.md "$NEW_CL" 0 ""
  run_case "P4 快照类source_skill仍豁免" snap.md "$NEW_SNAP" 0 ""
  # P5（v1.9）：c.md 在 base 提交里就带 `version: v1.1.7`（新号 v1.1 的**前缀**陷阱），
  #   R3 须不误拦；旧 -S 子串判据在此必假红——由 MUT-PREFIX 反向钉住（期望翻红）。
  run_case "P5 前缀碰撞不误拦（v1.1 vs 正文 v1.1.7）" c.md "$NEW_P" 0 ""
  # P6（v1.10）：真 frontmatter 无 version、正文内嵌模板带 version —— 措辞改动须放行。
  #   旧全文判据在此必假红（把模板 v0.2 当本件身份）——由 MUT-FM 反向钉住，证明绿来自结构边界而非侥幸。
  run_case "P6 嵌入模板version不当本件身份" tmpl.md "$NEW_TMPL" 0 ""
  # N5（v1.10）：真 frontmatter 有 version 且正文另有嵌入 version —— 真身份未抬仍须拦
  #   ＝证明 v1.10 只解误判、⛔放松真拦面
  run_case "N5 真FM版本未抬仍拦（正文嵌入version不顶替）" mix.md "$NEW_MIX" 1 "BLOCK"
  # MUT-STAMP-ACK 变异钉：摘掉「戳内须含 复审」这条签名判据后，N1 必须翻绿（＝证明 N1 真有牙）
  # ⚠️变异副本必须落在守卫自身目录：R5 用 `$_r5_dir/../runtime_paths.py` 相对定位
  #   （L240 形态域互覆注释）——拷到别处即读不到声明，夹具会因路径形态而非判据失败。
  MUT="$ROOT/.vt-selftest-mut.$$.sh"
  sed 's|  ! printf .%s. "$added" | grep -qv '"'"'复审'"'"'|  :|' "$GUARD_SELF" > "$MUT" 2>/dev/null
  python3 - "$GUARD_SELF" "$MUT" <<'PYMUT'
import io,sys
src,dst=sys.argv[1],sys.argv[2]
s=io.open(src,encoding="utf-8").read()
old="  ! printf '%s\\n' \"$added\" | grep -qv '复审'"
assert old in s, "变异锚点未命中（ttl_ack 签名判据行被改写→MUT 腿需同步）"
io.open(dst,"w",encoding="utf-8").write(s.replace(old,"  true",1))
PYMUT
  chmod +x "$MUT"
  run_case "MUT-STAMP-ACK 变异必翻绿" a.md "$NEW_A_NACK" 0 "" "$MUT"
  rm -f "$MUT"
  # MUT-PREFIX 变异钉（反向）：把 R3 的词边界判据退回旧的 -S 子串判据，P5 必须翻红
  #   ＝证明 P5 真在测 R3，而不是恰好被别的豁免放行
  MUT2="$ROOT/.vt-selftest-mut2.$$.sh"
  python3 - "$GUARD_SELF" "$MUT2" <<'PYMUT2'
import io,sys
src,dst=sys.argv[1],sys.argv[2]
ls=io.open(src,encoding="utf-8").read().split(chr(10))
idx=[i for i,l in enumerate(ls) if l.strip().startswith('if git log -G"version:')]
assert len(idx)==1, "R3 词边界判据行未命中或被复制成多行（夹具 MUT-PREFIX 需同步）"
ls[idx[0]]='    if git log -S"version: $new_ver" --format=%H -- "$f" 2>/dev/null | head -1 | grep -q .; then'
io.open(dst,"w",encoding="utf-8").write(chr(10).join(ls))
PYMUT2
  chmod +x "$MUT2"
  run_case "MUT-PREFIX 变异必翻红（退回 -S 后 P5 被假红拦）" c.md "$NEW_P" 1 "BLOCK" "$MUT2"
  rm -f "$MUT2"
  # MUT-FM 变异钉（反向·v1.10）：把版本提取退回全文 `grep -m1 '^version:'`，P6 必须翻红
  #   ＝证明 P6 的绿来自 fm_block 结构边界，而不是恰好被别的豁免放行
  MUT3="$ROOT/.vt-selftest-mut3.$$.sh"
  python3 - "$GUARD_SELF" "$MUT3" <<'PYMUT3'
import io,sys
src,dst=sys.argv[1],sys.argv[2]
ls=io.open(src,encoding="utf-8").read().split(chr(10))
# ⚠️行级定位而非整串 replace：本变异钉的 old=/new= 锚点定义自身就含同形执行串行，
#   整串 replace(old,new,1) 会命中**锚点定义**（第一处同形串）而放过真执行行＝变异空转、
#   P6 照样绿、变异钉假过（2026-12-14 本端亲踩·检测器自指件同族）。
idx_h=[i for i,l in enumerate(ls) if l.startswith('  head_ver=$(git show')]
idx_n=[i for i,l in enumerate(ls) if l.startswith('  new_ver=$(printf')]
assert len(idx_h)==1 and len(idx_n)==1, "v1.10 执行行未唯一命中（MUT-FM 腿需同步）"
ls[idx_h[0]]="""  head_ver=$(git show "HEAD:$f" 2>/dev/null | grep -m1 -E '^version:' | norm || true)"""
ls[idx_n[0]]="""  new_ver=$(git show ":$f" 2>/dev/null | grep -m1 -E '^version:' | norm || true)"""
io.open(dst,"w",encoding="utf-8").write(chr(10).join(ls))
PYMUT3
  chmod +x "$MUT3"
  run_case "MUT-FM 变异必翻红（退回全文grep后P6被假红拦）" tmpl.md "$NEW_TMPL" 1 "BLOCK" "$MUT3"
  rm -f "$MUT3"
  [ -n "$failed" ] && echo "失败例:${failed}（夹具保留待查 ${WORK}）"
  if [ "$fail" -eq 0 ]; then rm -rf "$WORK"; echo "自测 $pass/$((pass+fail)) 通过｜夹具目录（已回收）"; return 0; fi
  echo "自测 $pass/$((pass+fail)) 通过｜夹具目录 $WORK"
  return 1
}

if [ "${1:-}" = "--self-test" ]; then self_test; exit $?; fi

while IFS= read -r f; do
  case "$f" in *.md) ;; *) continue ;; esac
  # v1.2 ledger-class exemption: append-only ledgers' content IS the log itself;
  #   requiring version bumps per append = double-bookkeeping (TE-20260716 ruling).
  b=$(basename "$f")
  case "$b" in CHANGELOG.md) continue ;; esac
  printf '%s' "$b" | grep -qE '^(变更日志\.md|TTL注册表\.md|免疫复发记录\.md)$' && continue
  # v1.5 快照类豁免：固化件 version=源指针(非内容地址)，交 sync_guard/check_cured 管 version≡源，本守卫不绑
  #   判据与 sync_guard 纳管集合同口径：staged blob 的 **frontmatter 块**含 ^version: 且 (source_skill: 或 非URL source:)
  #   v1.7（2026-12-13 读窗普查 A/B 根治）：原实现取「头 15 行」当代理——本守卫注释写的就是
  #     frontmatter，15 行只是排版巧合。实测在册 md 中 257 件真快照件的 version:/source_skill:
  #     落在 16 行之后（发布库镜像 frontmatter 普遍 16-30 行，description 折行越长越靠后），
  #     旧窗取不到豁免 → 内容变更即被 R1 误拦＝假红（提交门咬人，且咬的是合法快照件）。
  #     改结构边界（首个 --- 到次个 ---）后判据与意图同源，且不再随排版行数漂移（§十五 律一②）。
  fm=$(git show ":$f" 2>/dev/null | fm_block)
  if printf '%s' "$fm" | grep -qE '^version:'; then
    if printf '%s' "$fm" | grep -qE '^source_skill:'; then continue; fi
    if printf '%s' "$fm" | grep -qE '^source:' && ! printf '%s' "$fm" | grep -qE '^source:[[:space:]]*"?(https?:)?//'; then continue; fi
  fi
  git cat-file -e "HEAD:$f" 2>/dev/null || continue
  # v1.10 (2026-12-14·Qoder Desktop·嵌入模板 version 误判根治): 版本提取改走 fm_block 结构边界，
  #   与 :192 豁免判据同源。原实现全文 `grep -m1 '^version:'` 会把**正文内嵌模板**的 version
  #   当本件身份——实证 unknown-unknown-headers.md ×3（clock-loop/daily-buddy/shall-we-talk）：
  #   真 frontmatter 只有 normative_vocab 无 version，全文扫命中 :18「悬置区.md 模板」的 v0.2，
  #   措辞还原即被 R1 拦（升它会污染模板语义：真源 未知未知/悬置区.md 是 v0.1.5，早已不同步）。
  #   v1.7 只把豁免判据换成结构边界，版本提取仍是全文——同一病灶的半成品，本次补齐。
  head_ver=$(git show "HEAD:$f" 2>/dev/null | fm_block | grep -m1 -E '^version:' | norm || true)
  new_ver=$(printf '%s' "$fm" | grep -m1 -E '^version:' | norm || true)
  if [ -z "$head_ver" ] && [ -z "$new_ver" ]; then continue; fi
  # v1.8 戳复审豁免：只在 R1 位点让行（R2/R3/R4 不受影响——括号外全等即版本行未动，天然不可绕）
  if [ -n "$head_ver" ] && [ -n "$new_ver" ] && [ "$head_ver" = "$new_ver" ] && ttl_ack "$f"; then
    echo "[version_truth] ℹ️ 戳复审豁免（TTL 括号外字节面全等＋戳内带正门签名·§十四 让行不静默）: $f"
    STAMP_ACKS="$STAMP_ACKS $f"
    continue
  fi
  if [ -n "$head_ver" ] && [ -n "$new_ver" ] && [ "$head_ver" = "$new_ver" ]; then
    echo "[version_truth] BLOCK: $f content changed but frontmatter version still $head_ver -- bump patch and re-commit"
    fail=1
  fi
  if [ -n "$head_ver" ] && [ -z "$new_ver" ]; then
    echo "[version_truth] BLOCK: $f dropped its frontmatter version line (was $head_ver) -- identity must not be silently erased"
    fail=1
  fi
  # R3: history uniqueness -- new version must never reuse a version another write already used
  if [ -n "$new_ver" ] && [ "$new_ver" != "$head_ver" ]; then
    # v1.9 修（2026-12-14 活体实证·本端亲踩）：原判据用 `git log -S"version: $new_ver"`，
    #   而 -S 是「子串出现次数变化」不是「整词命中」——交接单 frontmatter 抬到 v1.3 时，
    #   同文件正文里引用他件的 `version: v1.3.211` 让 "version: v1.3" 这个**前缀**在历史提交
    #   c63ab3f26 计数变过 ⇒ 合法新版本被判「已被占用」＝假红拦提交（真撞号永远撞不出来，
    #   合法抬号每次被咬，与 changelog_guard v1.13 绑定律 occfirst「词边界拒子串冒充」同源）。
    #   改 -G（ERE）＋转义点号＋尾边界 `([^0-9.]|$)`：v1.3 不再误命中 v1.3.211，
    #   而真正用过的 v1.2 仍命中（夹具 P5/MUT-PREFIX 双向钉住）。
    ver_re=$(printf '%s' "$new_ver" | sed 's/[.[\*^$]/\\&/g')
    if git log -G"version:[[:space:]]*${ver_re}([^0-9.]|\$)" --format=%H -- "$f" 2>/dev/null | head -1 | grep -q .; then
      echo "[version_truth] BLOCK: $f new version $new_ver already occupied in git history (cross-end concurrent bump?) -- read current head-of-file, bump to next FREE sequential version"
      fail=1
    fi
  fi
  # R4 (v1.4 corrected): file-internal collision -- block only what THIS commit adds.
  #   Live proof 2026-08-30: HEAD already carries duplicate entry versions in 4 files
  #   (01-脚本架构设计通用规范 x5 / 03-进度看板 x4 / INDEX x1 / 素然启镜-风格讨论 x1),
  #   so "any dup in the staged blob" pinned those files forever — the committer was
  #   blocked by a defect they did not create (mis-attribution; contradicts 预存态透明 G4).
  #   Test = per-version count delta staged vs HEAD, not staged absolute.
  head_dups=$(duplist "HEAD:$f")
  new_dups=$(duplist ":$f")
  added=""; pre=""
  while IFS= read -r line; do
    [ -z "$line" ] && continue
    v=${line%%=*}; c=${line##*=}
    hc=$(printf '%s\n' "$head_dups" | awk -F= -v v="$v" '$1==v{print $2}')
    case "$hc" in ''|*[!0-9]*) hc=1 ;; esac
    if [ "$c" -gt "$hc" ]; then
      added="$added $v(+$(($c - $hc)))"
    elif [ "$hc" -gt 1 ]; then
      pre="$pre $v"
    fi
  done <<EOF
$new_dups
EOF
  if [ -n "$added" ]; then
    echo "[version_truth] BLOCK: $f this commit adds duplicate changelog entry versions:$added -- concurrent-write collision; read current head-of-file, renumber the new entry to next FREE version"
    fail=1
  fi
  if [ -n "$pre" ]; then
    echo "[version_truth] 预存(非本轮引入·不拦): $f already carries duplicate entry versions:$pre in HEAD -- 归位归原登记端，⛔不记在本次提交头上"
  fi
done < <(git -c core.quotepath=false diff --cached --name-only --diff-filter=ACM -- '*.md')

if [ -n "$STAMP_ACKS" ]; then
  echo "[version_truth] ℹ️ 本轮戳复审豁免 $(printf '%s\n' $STAMP_ACKS | grep -c .) 件:$STAMP_ACKS ——正门留痕=戳内 复审＋依据，⛔据此免记中央账（账仍由 changelog_guard 守）"
fi
# ── R5（2026-11-29 立）：CHANGELOG 顶条版本 > frontmatter 版本 ⇒ 账实漂移 ──
#   病根（good-good-study 实证）：版本号寄居 SKILL.md frontmatter，而版本变更可能只发生在
#   references/ 附件里（§六 step5 / §10.2-4 / §10.4 等）⇒ 抬了 CHANGELOG 段却漏抬 frontmatter。
#   R1 判的是「本体内容变不抬版本」（单文件 staged vs HEAD），覆盖不到「只改附件」这一形态。
#   ⇒ 本腿跨文件对账：<Skill>/SKILL.md 的 version  vs  <Skill>/references/CHANGELOG.md 顶条。
#   方向律：偏红不偏绿——漂移可见；⛔不因"CHANGELOG 更高=只是附加说明"而放行。
#   范围：技能配置/*/SKILL.md（随包 Skill 一律有 references/CHANGELOG.md）。
_r5_fail=0
# 仓根自定位（守卫 cwd=脚本中心/守卫 ⇒ 相对路径 find 技能配置 空转 ⇒ R5 静默失效·实证 2026-11-29）
# 口径改造（2026-11-29·条文47 声明驱动 + 包内形态域）：
#   ⛔原式用「作者侧家目录路径」做 fallback = 硬编码作者路径 ⇒ ①包内 personal_path 门禁报红
#     （包内不得含作者侧路径字面量）②端用户机上回落成**错误的家目录**⇒ R5 扫错根静默空转。
#   ✅改声明驱动：根唯一来源 = runtime_paths.py 的 archive_root 声明
#     （包内脚本同范式·如 watch_control_loop.sh·判据源=条文47）。
#   ⚠️形态域互覆（#C0442）：runtime_paths.py 在两落点**相对位置不同**——
#     作者机=脚本中心/守卫/ → ../runtime_paths.py（脚本中心/runtime_paths.py）
#     包内=references/scripts/ → ./runtime_paths.py（references/scripts/runtime_paths.py）
#     ⛔只写一种相对路径 ⇒ 另一形态落空⇒读不到声明⇒显形退出（本件不静默空转·但功能失效）。
#     修：两候选依次探测，取先命中者。
#   ⛔不回落默认值：runtime_paths 读不到声明即显形退出（回落=静默空转·包内 runtime_paths 亦同此纪律）。
#   Skill 根做**双形态探测**：作者机=技能配置/ ·包内=references/skills/（形态域互覆·#C0442）。
_r5_dir=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
_r5_rt=""
for _r5_cand in "$_r5_dir/../runtime_paths.py" "$_r5_dir/runtime_paths.py"; do
  if [ -f "$_r5_cand" ]; then _r5_rt="$_r5_cand"; break; fi
done
_repo_root=""
if [ -n "$_r5_rt" ]; then
  _repo_root=$(python3 "$_r5_rt" get archive_root 2>/dev/null)
fi
_repo_top=$(git rev-parse --show-toplevel 2>/dev/null || true)
_r5_domain_ok=1
if [ -n "$_repo_root" ] && [ -n "$_repo_top" ] && [ "$(cd "$_repo_root" && pwd)" != "$_repo_top" ]; then
  echo "ℹ️ [version_truth] R5 未执行：当前仓 $_repo_top ≠ archive_root（R5 判据域=archive_root/技能配置，跨仓评他仓 staged 属误归因）"
  _r5_domain_ok=0
fi
if [ "$_r5_domain_ok" = "0" ]; then
  echo "OK version_truth_guard passed (R1-R4 已跑·R5 域外跳过)"
  exit $fail
fi
if [ -z "$_repo_root" ] || [ ! -d "$_repo_root" ]; then
  echo "❌ version_truth_guard: 读不到 runtime_paths archive_root 声明（R5 判据域不可确定）" >&2
  echo "   ⇒ 作者机先跑 脚本中心/runtime_paths.py build / 端用户机跑安装器（条文47）" >&2
  _r5_fail=1
  _repo_root=""
fi
_r5_skill_roots=""
if [ -n "$_repo_root" ]; then
  for _r in "$_repo_root/技能配置" "$_repo_root/references/skills"; do
    [ -d "$_r" ] && _r5_skill_roots="$_r5_skill_roots $_r"
  done
fi
for _r5_root in $_r5_skill_roots; do
while IFS= read -r _sk; do
  [ -f "$_sk" ] || continue
  _fm=$(grep -m1 -E '^version:' "$_sk" | norm || true)
  [ -n "$_fm" ] || continue
  _cl="$(dirname "$_sk")/references/CHANGELOG.md"
  [ -f "$_cl" ] || continue
  _top=$(grep -m1 -E '^#{2,4}[[:space:]]*v?[0-9]+\.[0-9]+\.[0-9]+' "$_cl" \
         | sed -E 's/^#{2,4}[[:space:]]*v?([0-9]+\.[0-9]+\.[0-9]+).*/\1/' || true)
  [ -n "$_top" ] || continue
  # 语义化比较：段号.小号.补丁号 逐段比大小
  _hi=$(printf '%s\n%s\n' "$_fm" "$_top" | sort -t. -k1,1n -k2,2n -k3,3n | tail -1)
  if [ "$_hi" = "$_top" ] && [ "$_top" != "$_fm" ]; then
    echo "[version_truth] BLOCK: $(dirname "$_sk") CHANGELOG 顶条版本 $_top 高于 SKILL.md frontmatter $_fm -- 只改 references 附件也须抬 frontmatter（版本号住在 frontmatter，账实必须双面一致）"
    _r5_fail=1
  fi
done < <(find "$_r5_root" -maxdepth 2 -name SKILL.md 2>/dev/null | sort)
done
[ "$_r5_fail" -eq 0 ] || fail=1

if [ "$fail" -eq 0 ]; then echo "OK version_truth_guard passed"; fi
exit $fail
