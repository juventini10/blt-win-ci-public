#!/usr/bin/env python3
"""
job_audit_check.py — 童灵岗位账对账（只读 diff·v1.7.2 2026-11-04 叙述态伪号登记（反向缺口语义分层））

用途：30 秒回答"岗位账齐不齐"——初审日志决策ID vs 推翻率台账 decisions 双向 diff。
性质：纯只读，不写任何文件，不动台账，不动调度器。
用法：
  python3 job_audit_check.py               # 对账全部岗位（JOB-001/003/...）
  python3 job_audit_check.py --job JOB-001 # 只对账指定岗位
  python3 job_audit_check.py --json        # 输出 JSON（供后续脚本消费）
  python3 job_audit_check.py --selftest    # 对账尺自测（正例必收＋负例必不＋v1.5 变异对照）

对账口径（v1.5·2026-09-21 红队审计反哺 / 2026-09-22 批量简写展开）：
  日志ID = 初审日志（step3-first-review-log.md）中出现的唯一决策ID
  台账ID = job_probation_ledger.json jobs.<JOB>.decisions[].decision_id
  ⚠️ 已知合法差异：0911 批量日 45 条逐条差额已由 4 锚点补登收口（锚点条目注明范围），
     台账=19 条 vs 日志=60 ID 的量级差属"批量日按批登记"设计选择，不判 FAIL——
     本脚本报告缺口清单+锚点覆盖判定，人终判。
对账信号（DESIGN-PHILOSOPHY §七·v1.2）：
  EXIT 0 = 齐（或缺口全部被锚点覆盖）/ EXIT 1 = 有缺口 / EXIT 2 = 数据源异常
"""
# Win console UTF-8 guard (auto by clock-loop 1.7.2)
try:
    import sys; sys.stdout.reconfigure(encoding="utf-8"); sys.stderr.reconfigure(encoding="utf-8")
except Exception: pass

import json
import re
import sys
from pathlib import Path
from datetime import datetime

HOME = Path.home()
LEDGER_PATH = HOME / "[记忆共享中心]/数字分身/job_probation_ledger.json"
ID_RE = re.compile(r"JOB-\d{3}-\d{8}-\d{3}")
# v1.5·批量简写展开（2026-09-22 假红根治）。载体被明文允许"按批登记·批次ID范围"写法
# （good-good-study SKILL.md JOB-001 段：批量初审按批登记·决策ID连续·每批末尾汇总一条含批次ID范围），
# 而 ID_RE 只认逐号全串 → 批量尾号（如 `JOB-003-20260922-003/004` 的 004）物理匹配不上
# → 被误报「台账有而日志无·倒填嫌疑」。判据须随被检对象的合法写法一起演化，否则假红常态化。
BATCH_TAIL_RE = re.compile(
    r"\s*(?P<sep>[/、,，]|~|～|至|到)\s*(?:JOB-(?P<job>\d{3})-(?P<day>\d{8})-)?(?P<num>\d{3})"
)  # ⛔不写 ^ ：match(text,pos) 已从 pos 起手，加 ^ 会退化为「只在行首生效」致批量展开全量失效（自测 T1a-d 实测捕得）
# v1.6→v1.7.1 判据演化（2026-11-04 两批实证·本文件自我缺陷认领）：
#   v1.5 只认「全串ID 紧邻 分隔符+裸号」⇒ 看不见真实载体的括注隔断与省略前缀连字符续号
#     （10-22 L353／10-25 L356／10-26 L1144／10-27 L84 四条原行实证＝位置性假红·卡 C0080）；
#   v1.6 改行级扫描（裸号归左侧最近全串）⇒ 矫枉过正，把同行远端分数 `92/100` 也收成续号，
#     凭空造出 JOB-003-20260922-100（09-22 L407 实证·反向造红）；
#   v1.7.1 相邻游走＋括注可跳：从全串结尾起步，允许中间夹 0..n 个括注、分隔符可带省略前缀连字符；
#     一旦下一段不相邻于列表形态立即停——远端裸号（分数/行号/配额）一律不收（宁缺不造）。
_CONT = re.compile(
    r"(?P<ann>(?:\s*(?:（[^）\n]*）|\([^)\n]*\)))*)"          # 0..n 个括注隔断
    r"(?:\s*(?P<sep1>[/／、,，~～]|至|到)\s*-{0,1}\s*"          # 分隔符[+省略前缀连字符]
    r"|(?P<sep2>\s)-\s*)"                                       # 或 空白+连字符（` -004`）
    r"(?P<num>\d{3})(?!\d)"
)
RANGE_SEPS = {"~", "～", "至", "到"}
SPAN_CAP = 60  # 超此跨度的范围不展开：交锚点/按批登记口径处理，防批量日反向造红


def collect_ids(text):
    """全串 ID + 相邻续号展开：`001/-002`、`001（注）/ -003`、`001／002`、`001~015`、`001至015`。

    逐行找全串，从每个全串结尾做相邻游走；不相邻即停。只向后展开（num>last），
    回号属引用非新增；范围式跨度超 SPAN_CAP 时不展开也不合成端点。
    """
    out = set()
    for line in text.splitlines():
        for m in ID_RE.finditer(line):
            full = m.group(0)
            job, day, pos = full[4:7], full[8:16], m.end()
            last = int(full[19:])
            out.add(full)
            while True:
                c = _CONT.match(line, pos)
                if not c:
                    break
                sep = c.group("sep1") or "-"
                num = int(c.group("num"))
                if num <= last:
                    pos = c.end()  # 回号：跳过继续找下一个（不把回号当新基准）
                    continue
                if sep in RANGE_SEPS:
                    if num - last > SPAN_CAP:
                        break
                    out.update(f"JOB-{job}-{day}-{i:03d}" for i in range(last + 1, num + 1))
                else:
                    out.add(f"JOB-{job}-{day}-{num:03d}")
                last = num
                pos = c.end()
    return out


# 岗位→日志载体映射（v1.1·2026-09-21：各岗位决策记录的日志载体不同——
# JOB-001=step3-first-review-log.md（单一载体）；
# JOB-003=规范反哺日志+LEARNINGS+系统日志（分散载体·响应表绑定的record在动作列）
# 新增岗位时在此登记载体路径，否则该岗位日志ID=0（只能单向对账）
JOB_LOG_SOURCES = {
    "JOB-001": [
        HOME / "[记忆共享中心]/数字分身/steps/step3-first-review-log.md",
    ],
    "JOB-003": [
        HOME / "[记忆共享中心]/成长箱/experience/规范反哺日志.md",
        HOME / "[记忆共享中心]/成长箱/learnings/LEARNINGS.md",
        HOME / "[记忆共享中心]/工作日志/系统日志",   # 目录：递归扫当日+归档
    ],
    "JOB-004": [
        HOME / "[记忆共享中心]/数字分身/steps/step3-first-review-log.md",
    ],  # 技能卡审核岗（七闸）·与 JOB-001 共用同一初审台账载体（卡号 KXXX/SXXX 区分）·2026-09-22 上岗同轮登记
    "JOB-007": [
        (HOME / "[记忆共享中心]/工作日志/系统日志", "系统日志_*.md"),   # 方案预筛岗（2026-11-04 你「批」上岗同轮登记·筛报/裁决条目须带决策ID·09表v1.28）
    ],
    "JOB-005": [
        (HOME / "[记忆共享中心]/工作日志/系统日志", "系统日志_*.md"),   # Loop 交付条目须带决策ID（clock-loop SKILL.md 阶段4 岗位决策记录条款）
        (HOME / "[记忆共享中心]/评估知识库/test_results", "**/*.md"),   # 双盲评估报告·clock-loop_*.md／*_评估报告_*.md 形态（v1.6 起真扫得到，此前 glob 形态不匹配=0文件）
    ],  # Loop 标准确认岗·2026-10-13 追溯登记同轮登记载体（⛔留空=单向对账·新岗漏登记正是本文件要防的病）
    "JOB-002": [],  # 蒸馏调度岗·载体未登记（登记前该岗位仅单向对账）
}

# 锚点覆盖登记（v1.0 硬编码·补登锚点=批量日合法差额的收口凭证）
# 结构：锚点ID -> (覆盖范围说明, 覆盖的日志ID集合生成器描述)
ANCHOR_COVERAGE = {
    "JOB-001-20260911-016": "0911批量日决策-016至-056共41条未逐条入账·初审日志L156-229全量可查（2026-09-21红队审计补登锚点）",
    "JOB-003-20260909-001": "0909批次5条（-001~-005）·系统日志0909 L392记载'JOB-003推翻率台账5条approved'·载体措辞不含决策ID全串（2026-09-21考古定性·非倒填）〔v1.7.1 订正注：L392 现文实为『童灵根治 search_kb SIGKILL 137 收官…growth-box SKILL.md v1.17.0（E3.5同批同源合并门禁…）』——与该批 -005「成长箱流程E摩擦优化（合并门禁+精简Schema）→SKILL.md v1.17.0」对得上，但不是原说明的字面引句；五条落点各自可在 01-通用规范§二·十二/§二·八、守卫编写规范§3.0·7/§九、growth-box v1.17.0 复核，故本锚点定性成立，说明措辞按载体实况订正〕",
    "JOB-003-20260911-002": "0911批次3条（-002~-004）·系统日志0911 L331记载JOB-003台账入账·载体措辞不含决策ID全串（2026-09-21考古定性）",
    "JOB-003-20260919-005": "0919批次6条部分·系统日志0919在案·载体措辞不含决策ID全串（2026-09-21考古定性）",
    "JOB-005-20261019-001": "1019批次3条（-001~-003）·系统日志_2026-10-19.md L43-44 记载「你令P30按卡定案、P12按愿景最优解根治、装包工作全清后跑含Win真机的全量Loop」＋「JOB-005三裁决落账」·载体措辞不含决策ID（2026-11-04 考古定性·非倒填·取证断言见 ANCHOR_EVIDENCE）",
    "JOB-005-20261020-001": "1020批次1条（-001）·系统日志_2026-10-20.md L50「Q7 真机链收口」＋L56 三轮跑与发布判定记载·内容与台账 content（G路径条目18标准复用/红线处置/子Agent审查补跑/发布判定改✅）逐要素对得上·载体措辞不含决策ID（2026-11-04 考古定性）",
    # —— v1.7 补登：JOB-003 17 条（皮叔令「符合愿景根治处理完毕」批·逐条专属短语取证，非批量放行）——
    "JOB-003-20261001-010": "1001批次4条（-010~-013）·系统日志_2026-10-01.md L898 记 qodercn_config_guard v0.13 与守卫规范 v1.2.181→182 七律／L499「可执行性三档分类」／L521 你问安装包模板→两段路根治／L536「今日新增可抽象判据共 4 条逐条查归属」·四条均为实跑条目记载，载体措辞不含决策ID（2026-11-04 考古定性·非倒填）",
    "JOB-003-20261004-001": "1004批次1条（-001）·系统日志_2026-10-04.md L631「跨端互验…出厂自检」＋L1207 条文「§3.9f 判据器内部的求值/解析组件本身必须出厂自检」＋L1184「只该加 1 条——落 守卫编写规范.md」·§3.9f 即本岗裁决落点（同上口径）",
    "JOB-003-20261011-002": "1011批次2条（-002~-003）·系统日志_2026-10-11.md L451 记 PAT-052 晋升判定／L611＋L665 记 PAT-092「判保持·合并挂靠 铁律-002 v8.37 子款＋021①⑤b，不新立条文」·LEARNINGS.md L3506 同案在账（同上口径）",
    "JOB-003-20261013-001": "1013批次3条（-001~-003）·系统日志_2026-10-13.md L540 记「Δ=∅ 取代逐字一致·一行 grep 可复现·实扫 10＝声明 10」与「版本戳语义声明→报非漏改信号」／L533 C-20 条目／L541 记 antibody selftest 换根探针 rc 0→1（2/42 恰为会读文件的 C8+C11）·规范反哺日志.md L6431 同案在账（同上口径）",
    "JOB-003-20261019-001": "1019批次1条（-001）·系统日志_2026-10-19.md L318 记 R-20261019-01（路径类资产未登记即被凭字面造→规范反哺日志）·规范反哺日志.md L89 同条在账（同上口径）",
    "JOB-003-20261019-002": "1019批次3条（-002~-004）·系统日志_2026-10-19.md L576「E9.2账面出清」段逐要素对得上：①「7行已整合未出队→补出队注记」＝台账 -003「反哺队列账面出清7项」（短语不同内容同：日志用「7行」台账用「7项」）②「2行落点未归位改📌独立落地待你裁（GitHub绕行链归位三选一、dsh活性检测改判据）」＝台账 -002 与 -004。⚠️-002/-004 内容逐字相同且 -002 的 reason 记「并发写台账…本行去重」⇒ 本锚点按『一次裁决两行入账』定性，⛔不据此删行（删＝改历史·归你判），重复登记嫌疑已显形上报（同上口径）",
    "JOB-003-20261022-004": "1022批次1条（-004）·系统日志_2026-10-22.md L233 记 R-20261022-01（023/026 路牌落 core-identity→你书面令授权·铁律盲区反哺）·规范反哺日志.md L62 同条在账（同上口径）",
    "JOB-005-20261026-005": "1026批次1条（-005）·系统日志_2026-10-26.md L1106 记「本轮决策改登004/005」（撞号让号后的重登声明）——该提及与 -001/-002 列表不相邻，v1.7.1 相邻游走依「宁缺不造」原则不收远端裸号，故本条依载体现状走锚点收口而非放宽尺；同批 -004 由 L1144 相邻链直接展开在册（2026-11-04 考古定性·非倒填）",
    "JOB-003-20261025-003": "1025批次2条（-003~-004）·系统日志_2026-10-25.md L203 记结构性防御 v1.4.0→v1.5.0（原则5 二阶防御＋附3 实证账）与 01 规范 v2.8→v2.9／L205「判定存档」段记「闸门负例体检通用规则评估净增 0 条（三条拟增项全判已有覆盖，不新立规则）」＝R-20261025-03（同上口径）",
}

# 锚点条目级覆盖表（v1.7·2026-11-04 立·皮叔令「符合愿景根治处理完毕」）
# 动机：v1.6 及以前按「锚点ID 前 18 位＝同日」整日豁免——粒度太粗，同一天里未被取证的条目
# 会被一起放掉（＝免死金牌形态·卡 C0030）。本表把豁免范围绑成显式 ID 清单：
# 在表内 → 只豁免列出的 ID；不在表内 → 回退旧日级口径（历史锚点·显形标注未收紧）。
ANCHOR_COVERS = {
    "JOB-005-20261019-001": ["JOB-005-20261019-001", "JOB-005-20261019-002", "JOB-005-20261019-003"],
    "JOB-005-20261020-001": ["JOB-005-20261020-001"],
    "JOB-003-20261001-010": ["JOB-003-20261001-010", "JOB-003-20261001-011",
                              "JOB-003-20261001-012", "JOB-003-20261001-013"],
    "JOB-003-20261004-001": ["JOB-003-20261004-001"],
    "JOB-003-20261011-002": ["JOB-003-20261011-002", "JOB-003-20261011-003"],
    "JOB-003-20261013-001": ["JOB-003-20261013-001", "JOB-003-20261013-002",
                              "JOB-003-20261013-003"],
    "JOB-003-20261019-001": ["JOB-003-20261019-001"],
    "JOB-003-20261019-002": ["JOB-003-20261019-002", "JOB-003-20261019-003",
                              "JOB-003-20261019-004"],
    "JOB-003-20261022-004": ["JOB-003-20261022-004"],
    "JOB-003-20261025-003": ["JOB-003-20261025-003", "JOB-003-20261025-004"],
    "JOB-005-20261026-005": ["JOB-005-20261026-005"],
    "JOB-003-20260909-001": ["JOB-003-20260909-001", "JOB-003-20260909-002",
                              "JOB-003-20260909-003", "JOB-003-20260909-004",
                              "JOB-003-20260909-005"],
}


# 锚点取证断言（v1.6·2026-11-04 立·卡 #C0030：豁免名单本身要带到期与自动转红，否则免检名单变免死金牌）
# 结构：锚点ID -> [(载体相对个人AI档案路径, 必含串), ...]；全部必含串在载体中可达才算✅，
# 任一不可达 ⇒ 该锚点判失效 ⇒ 其覆盖的台账条目**转红**（豁免不再无条件生效）。
# ⛔只核验"记载还在不在"，不核验"记载对不对"——后者仍是人终判。
ANCHOR_EVIDENCE = {
    "JOB-003-20260909-001": [
        ("工作日志/系统日志/系统日志_2026-09-09.md", "growth-box SKILL.md v1.17.0"),
    ],
    "JOB-005-20261019-001": [
        ("工作日志/系统日志/系统日志_2026-10-19.md", "JOB-005三裁决落账"),
        ("工作日志/系统日志/系统日志_2026-10-19.md", "P30按卡定案"),
    ],
    "JOB-005-20261020-001": [
        ("工作日志/系统日志/系统日志_2026-10-20.md", "Q7 真机链收口"),
    ],
    "JOB-003-20261001-010": [
        ("工作日志/系统日志/系统日志_2026-10-01.md", "qodercn_config_guard v0.13"),
        ("工作日志/系统日志/系统日志_2026-10-01.md", "可执行性三档分类"),
        ("工作日志/系统日志/系统日志_2026-10-01.md", "可抽象判据"),
    ],
    "JOB-003-20261004-001": [
        ("工作日志/系统日志/系统日志_2026-10-04.md", "§3.9f"),
    ],
    "JOB-003-20261011-002": [
        ("工作日志/系统日志/系统日志_2026-10-11.md", "PAT-052"),
        ("工作日志/系统日志/系统日志_2026-10-11.md", "PAT-092"),
    ],
    "JOB-003-20261013-001": [
        ("工作日志/系统日志/系统日志_2026-10-13.md", "Δ=∅"),
        ("工作日志/系统日志/系统日志_2026-10-13.md", "版本戳语义声明"),
        ("工作日志/系统日志/系统日志_2026-10-13.md", "换根探针"),
    ],
    "JOB-003-20261019-001": [
        ("工作日志/系统日志/系统日志_2026-10-19.md", "R-20261019-01"),
    ],
    "JOB-003-20261019-002": [
        ("工作日志/系统日志/系统日志_2026-10-19.md", "E9.2账面出清"),
        ("工作日志/系统日志/系统日志_2026-10-19.md", "落点未归位"),
    ],
    "JOB-003-20261022-004": [
        ("工作日志/系统日志/系统日志_2026-10-22.md", "R-20261022-01"),
    ],
    "JOB-005-20261026-005": [
        ("工作日志/系统日志/系统日志_2026-10-26.md", "本轮决策改登004/005"),
    ],
    "JOB-003-20261025-003": [
        ("工作日志/系统日志/系统日志_2026-10-25.md", "结构性防御"),
        ("工作日志/系统日志/系统日志_2026-10-25.md", "R-20261025-03"),
    ],
}


def anchor_reach(aid):
    """锚点取证可达性：返回 (True/False/None, 说明)。None＝该锚点未回填取证断言（显形不判红）。"""
    checks = ANCHOR_EVIDENCE.get(aid)
    if not checks:
        return None, "未回填取证断言"
    bad = []
    for rel, needle in checks:
        p = HOME / "[记忆共享中心]" / rel
        if not p.exists():
            bad.append(f"{rel}:载体缺失")
            continue
        if needle not in p.read_text(encoding="utf-8", errors="replace"):
            bad.append(f"{rel}:必含串不可达")
    return (not bad), ("取证可达" if not bad else ";".join(bad))


def load_log_ids(job_id):
    """按岗位载体映射收集日志ID（v1.1·v1.6 目录型载体按登记模式扫描）

    v1.6 根因修：目录型源原硬编码只 `glob("系统日志_*.md")` ⇒ 登记成载体的
    `评估知识库/test_results`（文件名形态 `clock-loop_*.md`／`*_评估报告_*.md`）**一文件都读不到**
    ——载体在登记表里＝"已覆盖"，实际扫描面＝0，属"登记了但没量到"的尺盲区（铁律-031 同族：
    ⛔没量到≠对象真缺）。改为源可写成 `(路径, glob模式)`；裸路径保持旧默认（向后兼容）。
    """
    sources = JOB_LOG_SOURCES.get(job_id, [])
    if not sources:
        return None, "no-sources"
    ids = set()
    src_status = []
    for src in sources:
        p, pattern = (src, None) if not isinstance(src, (tuple, list)) else (src[0], src[1])
        if p.is_dir():
            files = sorted(p.glob(pattern)) if pattern else sorted(p.glob("系统日志_*.md"))
            for f in files:
                if f.is_file():
                    ids.update(collect_ids(f.read_text(encoding="utf-8", errors="replace")))
            src_status.append(f"{p.name}({len(files)}文件·{pattern or '系统日志_*.md'})")
        elif p.exists():
            ids.update(collect_ids(p.read_text(encoding="utf-8", errors="replace")))
            src_status.append(p.name)
        else:
            src_status.append(f"⚠️缺失:{p.name}")
    return ids, ";".join(src_status)


def load_ledger():
    if not LEDGER_PATH.exists():
        return None, f"台账不存在: {LEDGER_PATH}"
    try:
        d = json.loads(LEDGER_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        return None, f"台账JSON损坏: {e}"
    return d, None


def _v15_collect(text):
    """v1.5 姿势（全串紧邻式 match）——仅供 --selftest 变异对照，不作生产路径。"""
    out = set()
    for m in ID_RE.finditer(text):
        full = m.group(0)
        out.add(full)
        job, day, pos = full[4:7], full[8:16], m.end()
        last = int(full[19:])
        while True:
            s = BATCH_TAIL_RE.match(text, pos)
            if not s:
                break
            if s.group("job") and (s.group("job"), s.group("day")) != (job, day):
                break
            num = int(s.group("num"))
            if num > last:
                if s.group("sep") in RANGE_SEPS:
                    if num - last <= SPAN_CAP:
                        out.update(f"JOB-{job}-{day}-{i:03d}" for i in range(last + 1, num + 1))
                    else:
                        break
                else:
                    out.add(f"JOB-{job}-{day}-{num:03d}")
                last = num
            pos = s.end()
    return out


# 夹具：正例全部取自真实载体行（系统日志_2026-10-22/25/26/27），负例取真实噪声形态
_SELFTEST = [
    # (用例名, 载体文本, 必须展开出, 必须不出现)
    ("P1 括注隔断+连字符续号（10-22 L353 原行）",
     "- **JOB-005决策ID**：JOB-005-20261022-001（甲批扩题）/ -002（级联收口L1自动放行）/ -003（R4待你·questioned）/ -004（挂起分层呈现）",
     {"JOB-005-20261022-001", "JOB-005-20261022-002", "JOB-005-20261022-003", "JOB-005-20261022-004"}, set()),
    ("P2 全串首+斜杠连字符链（10-25 L356 原行）",
     "- **JOB-005 对账**：JOB-005-20261025-001/-002/-003/-004/-005",
     {f"JOB-005-20261025-00{i}" for i in range(1, 6)}, set()),
    ("P3 半角括注链（10-27 L84 原行）",
     "- **JOB-005 记账**：JOB-005-20261027-001(修复批授权执行)/-002(判据手术裁决)/-003(复核12候选七态)",
     {f"JOB-005-20261027-00{i}" for i in range(1, 4)}, set()),
    ("P4 全角／与半角混排（10-26 L1144 原行）",
     "- **JOB-005 记账**：JOB-005-20261026-001(判类E路径·approved)/-002(标准L1复用·approved)/-003(候选21条七态·approved)/-004(C1翻案P1→P2·modified)",
     {f"JOB-005-20261026-00{i}" for i in range(1, 5)}, set()),
    ("P5 v1.5 回归：裸斜杠尾号", "见 JOB-003-20260922-003/004 两条", {"JOB-003-20260922-003", "JOB-003-20260922-004"}, set()),
    ("P6 范围式展开", "JOB-001-20260911-016至-056 共41条",
     {f"JOB-001-20260911-{i:03d}" for i in range(16, 57)}, set()),
    ("P7 同行跨基准换岗", "JOB-001-20261024-001 / JOB-003-20261024-002/-003",
     {"JOB-001-20261024-001", "JOB-003-20261024-002", "JOB-003-20261024-003"},
     {"JOB-001-20261024-002", "JOB-001-20261024-003"}),
    ("N1 负例·行号区间无全串", "初审日志L156-229全量可查", set(), {"JOB-001-20260911-016"}),
    ("N2 负例·配额分数字段", "JOB-005-20261101-001 记录：Actions分钟2000/2000配额耗尽",
     {"JOB-005-20261101-001"}, {"JOB-005-20261101-200", "JOB-005-20261101-000", "JOB-005-20261101-002"}),
    ("N3 负例·回号引用不造新", "JOB-005-20261026-005 与 -002 撞号回指（我方顶response为approved）",
     {"JOB-005-20261026-005"}, {"JOB-005-20261026-002"}),
    ("N4 负例·无锚裸号不展开", "本轮决策改登004/005（前文无全串ID）", set(), set()),
    ("N6 伪号登记语义：叙述态 ID 不构成入账缺口（表内在册）",
     "对账结论：凭空造出幽灵号 JOB-003-20260922-100，本号从未真实裁决存在",
     {"JOB-003-20260922-100"}, set()),
    ("N5 负例·同行远端分数不造幽灵号（09-22 L407 真载体案型）",
     "- **结论**：job_audit_check v1.5 治 JOB-003-20260922-004「倒填」误判，机检得分 92/100 与 84/100 两条",
     {"JOB-003-20260922-004"},
     {"JOB-003-20260922-100", "JOB-003-20260922-084", "JOB-003-20260922-092"}),
]

# v1.7 锚点覆盖粒度夹具（与 ID 展开无关·另走 partition_unexplained）
_SELFTEST_COVERS = [
    ("P8 条目级精确豁免：清单内免·同日未取证条目仍红",
     {"JOB-003-20261019-001", "JOB-003-20261019-002", "JOB-003-20261019-003",
      "JOB-003-20261019-009"},
     {"JOB-003-20261019-001"},
     ["JOB-003-20261019-002", "JOB-003-20261019-003", "JOB-003-20261019-009"], []),
    ("P9 历史锚点回退日级：同日整日放掉并显形·跨日不豁免",
     {"JOB-001-20260911-020", "JOB-001-20261013-002"},
     {"JOB-001-20260911-016"},
     ["JOB-001-20261013-002"], ["JOB-001-20260911-016"]),
    ("P10 负例·单条目锚点不连带豁免同日其他条目",
     {"JOB-003-20261004-001", "JOB-003-20261004-007"},
     {"JOB-003-20261004-001"},
     ["JOB-003-20261004-007"], []),
]


# 叙述态伪号登记（v1.7.2·2026-11-04 立）
# 案型：对账/日志的**叙述**里把某个号当对象写出来（如本端在系统日志里描述"尺造出了
# 幽灵号 JOB-003-20260922-100"），该全串被 ID_RE 当入账声明收入 → 报「日志有·台账无」。
# 它不是缺账，是**台账里没有才是正确状态**。⛔不靠"放宽反向判据"解决（反向正是抓真漏的腿），
# 改为显式登记＋取证可达断言：叙述载体行仍在＝伪号定性成立；叙述被改写/删除→断言失效→转红复评。
PSEUDO_IDS = {
    "JOB-003-20260922-100": {
        "why": "本端 2026-11-04 系统日志条目描述 v1.6 续号缺陷时原样写出该号；它由同行分数 92/100 误展而生，从未真实裁决存在",
        "evidence": ("工作日志/系统日志/系统日志_2026-11-04.md", "凭空造出幽灵号 JOB-003-20260922-100"),
        "recheck": "月度对账复评：若该号出现在台账 decisions 里（说明真有此裁决入账），立即从本表移除",
    },
}


def pseudo_ok(pid):
    """伪号登记是否仍站得住：叙述载体行含取证串＝True；否则 False（转红复评）。"""
    rel, needle = PSEUDO_IDS[pid]["evidence"]
    p = HOME / "[记忆共享中心]" / rel
    if not p.exists():
        return False, "取证载体缺失"
    return (needle in p.read_text(encoding="utf-8", errors="replace")), "取证可达" if needle in p.read_text(encoding="utf-8", errors="replace") else "叙述串不可达"


def partition_unexplained(missing_in_log, live_anchors):
    """锚点豁免判定（v1.7 抽成纯函数·供 --selftest 直测）。

    返回 (未解释清单, 粗粒度豁免锚点清单)。规则：
    ①锚点在 ANCHOR_COVERS 有显式条目清单 → 只豁免清单内 ID（条目级·收紧）；
    ②锚点无清单（历史锚点）→ 回退旧「同日前缀」整日豁免，并计入 coarse 供显形；
    ③锚点ID 本身在缺口中且仍存活 → 一并豁免（兼容 v1.6 行为）。
    """
    covered_exact = {i for k in live_anchors for i in ANCHOR_COVERS.get(k, [])}
    coarse = sorted(k for k in live_anchors if k not in ANCHOR_COVERS)
    anchored_prefixes = {k[:18] for k in coarse}
    unexplained = [
        x for x in missing_in_log
        if x not in covered_exact and x not in live_anchors and x[:18] not in anchored_prefixes
    ]
    return sorted(unexplained), coarse


def run_selftest():
    """--selftest：正例必收＋负例必不＋变异对照（v1.5 在 P1~P4 上漏收＝证明 v1.6 增量必要）。"""
    print("🧪 job_audit_check 对账尺自测（v1.7.2）")
    print("═" * 50)
    fails = 0
    v15_miss = 0
    for name, text, must, mustnot in _SELFTEST:
        got = collect_ids(text)
        miss = must - got
        ghost = mustnot & got
        extras = got - must - mustnot
        ok = not miss and not ghost
        fails += 0 if ok else 1
        print(f"{'✅' if ok else '🔴'} {name}")
        if miss:
            print(f"     漏收: {sorted(miss)}")
        if ghost:
            print(f"     误收（负例命中）: {sorted(ghost)}")
        if extras:
            print(f"     ℹ️ 额外展开: {sorted(extras)[:4]}")
        if name.startswith("P") and name[1] in "1234":
            old = _v15_collect(text)
            lost = sorted(must - old)
            v15_miss += len(lost)
            print(f"     🔬 变异对照 v1.5：漏 {len(lost)} 条 {lost[:4]}{'…' if len(lost) > 4 else ''}")
    for name, missing, anchors, want_unex, want_coarse in _SELFTEST_COVERS:
        got_unex, got_coarse = partition_unexplained(sorted(missing), anchors)
        ok = (got_unex == sorted(want_unex)) and (got_coarse == want_coarse)
        fails += 0 if ok else 1
        print(f"{'✅' if ok else '🔴'} {name}")
        if not ok:
            print(f"     期望未解释 {sorted(want_unex)} 粗粒度 {want_coarse} | 实得 {got_unex} {got_coarse}")
    print("─" * 50)
    total = len(_SELFTEST) + len(_SELFTEST_COVERS)
    print(f"用例 {total} 条（ID展开 {len(_SELFTEST)}＋锚点粒度 {len(_SELFTEST_COVERS)}）| 失败 {fails} | v1.5 在 P1~P4 合计漏收 {v15_miss} 条（增量必要性实证）")
    if fails:
        print("🔴 自测未过——判据对不上真实载体写法，禁止合入")
        return 1
    print("✅ 自测全绿")
    return 0


def main():
    args = sys.argv[1:]
    if "--selftest" in args:
        sys.exit(run_selftest())
    as_json = "--json" in args
    job_filter = None
    if "--job" in args:
        i = args.index("--job")
        if i + 1 < len(args):
            job_filter = args[i + 1]

    ledger, err = load_ledger()
    if ledger is None:
        print(f"❌ {err}")
        sys.exit(2)

    jobs = ledger.get("jobs", {})
    if job_filter:
        jobs = {k: v for k, v in jobs.items() if k == job_filter}
        if not jobs:
            print(f"❌ 台账中无岗位 {job_filter}")
            sys.exit(2)

    # 按岗位前缀分派日志ID（JOB-xxx）
    all_report = {}
    any_gap = False

    for job_id, job in sorted(jobs.items()):
        ledger_ids = set()
        for dec in job.get("decisions", []):
            did = dec.get("decision_id", "")
            if did:
                ledger_ids.add(did)
        job_log_ids, src_note = load_log_ids(job_id)
        if job_log_ids is None:
            # 无载体登记：单向对账（只报台账侧）
            job_log_ids = set()
            src_note = "未登记载体·单向对账"
        else:
            job_log_ids = {x for x in job_log_ids if x.startswith(job_id + "-")}  # 跨岗位串扰过滤（载体含多岗位ID·v1.2）
        missing_in_ledger = sorted(job_log_ids - ledger_ids)      # 日志有·台账无
        # v1.7.2：叙述态伪号（带取证断言）从反向缺口剔除；断言失效则保留为红并显形
        pseudo_stale, pseudo_live = [], []
        for pid in list(missing_in_ledger):
            if pid in PSEUDO_IDS:
                ok, note = pseudo_ok(pid)
                (pseudo_live if ok else pseudo_stale).append(pid)
                missing_in_ledger.remove(pid)
        missing_in_log = sorted(ledger_ids - job_log_ids)          # 台账有·日志无（应=锚点）
        # 日志方向锚点覆盖：同日批次有锚点 → 按批登记设计口径（如0911批量日-016~-056）
        ledger_dates = {x[:18] for x in ledger_ids}
        missing_in_ledger_explained = [x for x in missing_in_ledger if x[:18] in ledger_dates]
        missing_in_ledger = [x for x in missing_in_ledger if x[:18] not in ledger_dates]

        # 锚点覆盖判定：台账多出的ID若落在已登记锚点/已考古定性的批次内 → 合法
        # 批次判定：同决策ID前18位（JOB-XXX-YYYYMMDD）存在锚点 → 该日批次整体被考古覆盖
        # v1.6：锚点生效前先过取证可达性断言——断言不可达即判失效，其覆盖条目转红（#C0030 免检名单要自动转红）
        anchor_state = {k: anchor_reach(k) for k in ANCHOR_COVERAGE
                        if k[:18] in {x[:18] for x in missing_in_log}}
        live_anchors = {k for k, (ok, _) in anchor_state.items() if ok is not False}
        # v1.7 覆盖粒度：有 ANCHOR_COVERS → 只豁免列出的 ID；无 → 回退旧日级并计入 coarse_anchors 显形
        unexplained_ledger_only, coarse_anchors = partition_unexplained(missing_in_log, live_anchors)
        stale_anchors = {k: note for k, (ok, note) in anchor_state.items() if ok is False}
        unverifiable_anchors = sorted(k for k, (ok, _) in anchor_state.items() if ok is None)

        bulk_warning = len(missing_in_ledger) > 20 and not missing_in_log
        if unexplained_ledger_only or (missing_in_ledger and not bulk_warning):
            status = "❌ 有缺口"
            any_gap = True
        elif missing_in_ledger and bulk_warning:
            status = "🟡 量级差·按批登记（同日台账有锚点则合法·人终判）"
        else:
            status = "✅ 齐"

        report = {
            "job": job_id,
            "job_name": job.get("job_name", "?"),
            "status": job.get("status", "?"),
            "log_sources": src_note,
            "log_ids": len(job_log_ids),
            "ledger_ids": len(ledger_ids),
            "missing_in_ledger": missing_in_ledger,
            "missing_in_ledger_explained_bulk": len(missing_in_ledger_explained),
            "missing_in_log": missing_in_log,
            "unexplained_ledger_only": unexplained_ledger_only,
            "anchor_coverage": {k: v for k, v in ANCHOR_COVERAGE.items()
                                if k in missing_in_log or k[:18] in {x[:18] for x in missing_in_log}},
            "anchor_stale": stale_anchors,
            "anchor_coarse": coarse_anchors,
            "anchor_unverified": unverifiable_anchors,
            "pseudo_ids_cleared": pseudo_live,
            "pseudo_ids_stale": pseudo_stale,
            "bulk_warning": bulk_warning,
            "verdict": status,
        }
        all_report[job_id] = report

    if as_json:
        print(json.dumps(all_report, ensure_ascii=False, indent=1))
        sys.exit(1 if any_gap else 0)

    ts = datetime.now().strftime("%Y-%m-%d %H:%M")
    print(f"📊 岗位账对账 · {ts}")
    print("═" * 50)
    for job_id, r in all_report.items():
        print(f"\n{r['verdict']} {job_id} {r['job_name']}（台账状态:{r['status']}）")
        print(f"   日志载体: {r['log_sources']}")
        print(f"   日志ID: {r['log_ids']} 个 | 台账decisions: {r['ledger_ids']} 条")
        for pid in (r.get("pseudo_ids_cleared") or []):
            print(f"      ℹ️ 叙述态伪号已剔除: {pid}（取证可达·台账无该号才是正确状态）")
        for pid in (r.get("pseudo_ids_stale") or []):
            print(f"      🔴 伪号登记取证失效: {pid}（叙述被改写/删除→转红复评，防免检名单变免死金牌）")
        if r["missing_in_ledger"]:
            show = r["missing_in_ledger"][:5]
            more = len(r["missing_in_ledger"]) - 5
            print(f"   ⚠️ 日志有而台账无: {len(r['missing_in_ledger'])} 条（{', '.join(show)}{'…' if more > 0 else ''}）")
            if r["bulk_warning"]:
                print("   🟡 量级差>20·属批量日按批登记设计口径（0911锚点在案）·人终判")
        if r["missing_in_log"]:
            print(f"   ℹ️ 台账有而日志无: {len(r['missing_in_log'])} 条（补登锚点·合法）")
            for k, v in r["anchor_coverage"].items():
                print(f"      🔗 {k}: {v[:60]}…")
        for k in (r.get("anchor_coarse") or []):
            print(f"      ⚠️ 日级粗粒度豁免: {k}（未收进 ANCHOR_COVERS·同日未取证条目会被一并放掉·待收紧）")
        for k, note in (r.get("anchor_stale") or {}).items():
            print(f"      🔴 锚点取证失效: {k} → {note}（其覆盖条目已转红·免检名单不豁免）")
        for k in (r.get("anchor_unverified") or []):
            print(f"      ⚠️ 锚点无取证断言: {k}（历史锚点未回填取证·不判红·显形待补）")
        if r["unexplained_ledger_only"]:
            print(f"   ❌ 台账有而日志无且非锚点: {r['unexplained_ledger_only']}（倒填嫌疑·人查）")
    print("\n" + "═" * 50)
    verdict = "✅ 岗位账齐（或缺口全部有锚点解释）" if not any_gap else "❌ 岗位账有缺口——见上行明细"
    print(verdict)
    sys.exit(1 if any_gap else 0)


if __name__ == "__main__":
    main()
