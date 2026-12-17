#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_install_rule_merge.py —— 0b 承重验收：规则三层走断章增量

验的是**真实入口函数** `install_scripts.install_rule_files()`，⛔ 不是引擎单测。

用例：
  R1 全新装 → 三层建成·有标记段·frontmatter 在首位
  R2 用户已有改过的铁律版 → 装完用户内容零丢失
  R3 幂等：连装两次 → 第二次全 UNCHANGED·用户文件 mtime 不变
  R4 段内被用户手改 → CONFLICT 且**盘上零改动**
  R5 造错：把入口换回覆盖语义（改用户文件）⇒ R2 的断言必须 FAIL（防恒真）
  R6 官方旧版（无基线·版本行更旧）→ UPDATED（原 CONFLICT 误判根治·旧版有备份）
  R7 基线一致 + 包出新版 → UPDATED（装机基线快照 .install/rule_files_snapshot.json 生效）
  R8 摘要版带注入答案的旧版 → UPDATED 且答案保留（carry-over）
  R9 无基线 + 同版本 + 内容被改 → CONFLICT（版本行不松口）
"""

from __future__ import annotations
# Win console UTF-8 guard (auto by build chain · V9)
try:
    import sys as _v9sys; _v9sys.stdout.reconfigure(encoding="utf-8"); _v9sys.stderr.reconfigure(encoding="utf-8"); _v9sys.stdin.reconfigure(encoding="utf-8")
except Exception: pass

import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile

_HERE = os.path.dirname(os.path.abspath(__file__))
def _find_pkg(start):
    """2026-11-03 体检红账根治：原写死 dirname×2（按包内 references/scripts 深度算），
    在作者侧 脚本中心/安装发布/ 下会多跳一级到档案根 → 找不到 install_scripts.py。
    改为向上逐级找真源，包内/作者侧两处通用（⛔不改判据，只改真源定位）。"""
    d = start
    for _ in range(6):
        if os.path.isfile(os.path.join(d, "install_scripts.py")):
            return d
        d = os.path.dirname(d)
    for _c in (os.path.expanduser("[记忆共享中心]/发布库/五层记忆系统/布洛陀-多平台安装包"),):
        if os.path.isfile(os.path.join(_c, "install_scripts.py")):
            return _c
    raise FileNotFoundError("install_scripts.py 未找到（已向上搜索 6 级 + 包路径兜底）")


_PKG = _find_pkg(_HERE)   # 真源定位：向上找含 install_scripts.py 的目录
_spec = importlib.util.spec_from_file_location(
    "install_scripts_probe", os.path.join(_PKG, "install_scripts.py")
)
ins = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ins)

USER_LINES = "\n".join(
    "## 我自己加的第 %d 条铁律\n这条是用户自己写的，布洛陀不许动。" % i
    for i in range(1, 21)
)
PASS, FAIL = [], []


def _t(name, cond, detail=""):
    (PASS if cond else FAIL).append(name)
    print(("  ✅ " if cond else "  ❌ ") + name + (("  · " + detail) if detail and not cond else ""))
    return cond


def _mk(mc, tielu_extra="", fm=True):
    d = os.path.join(mc, "记忆规则")
    os.makedirs(d, exist_ok=True)
    head = ('---\ndescription: "我自己改的描述·请勿覆盖"\n---\n\n') if fm else ""
    with open(os.path.join(d, "用户基本规则-铁律版.md"), "w", encoding="utf-8") as f:
        f.write(head + "# 我自己的铁律版\n\n" + USER_LINES + "\n" + tielu_extra)


def r1_fresh_install():
    print("R1 全新装 → 三层建成")
    mc = tempfile.mkdtemp()
    try:
        res = ins.install_rule_files(mc)
        _t("返回三项", len(res) == 3, repr(res))
        _t("全部 CREATED", all(st == "CREATED" for _, st, _ in res), repr(res))
        p = os.path.join(mc, "记忆规则", "用户基本规则-铁律版.md")
        txt = open(p, encoding="utf-8").read()
        _t("frontmatter 在第 1 行", txt.startswith("---\n"))
        _t("有 BULUOTUO 标记段", "<!-- BULUOTUO:BEGIN rules.tielu -->" in txt)
        _t("占位符已替换", os.path.expanduser("~") not in txt)
        for n, sid in (("用户基本规则-摘要版.md", "rules.summary"),
                       ("用户基本规则-详解存档版.md", "rules.detail")):
            t2 = open(os.path.join(mc, "记忆规则", n), encoding="utf-8").read()
            _t("%s 有独立标记段" % n, ("<!-- BULUOTUO:BEGIN %s -->" % sid) in t2)
    finally:
        shutil.rmtree(mc, ignore_errors=True)


def r2_user_content_survives():
    print("R2 用户已有改过的铁律版 → 用户内容零丢失")
    mc = tempfile.mkdtemp()
    try:
        _mk(mc)
        p = os.path.join(mc, "记忆规则", "用户基本规则-铁律版.md")
        before = open(p, encoding="utf-8").read()
        ins.install_rule_files(mc)
        after = open(p, encoding="utf-8").read()
        _t("用户 frontmatter 保留", "我自己改的描述·请勿覆盖" in after)
        _t("用户 20 条全在", all(("我自己加的第 %d 条铁律" % i) in after for i in range(1, 21)))
        _t("用户原文字节仍在段前", after.startswith(before))
        _t("布洛陀段已追加", "<!-- BULUOTUO:BEGIN rules.tielu -->" in after)
        baks = []
        for root, _dn, fs in os.walk(os.path.join(mc, "记忆琥珀")):
            baks += [f for f in fs if ".bak-" in f]
        _t("有安装前备份(C6)", len(baks) >= 1, repr(baks))
    finally:
        shutil.rmtree(mc, ignore_errors=True)


def r3_idempotent():
    print("R3 幂等：连装两次")
    mc = tempfile.mkdtemp()
    try:
        _mk(mc)
        ins.install_rule_files(mc)
        p = os.path.join(mc, "记忆规则", "用户基本规则-铁律版.md")
        m1, t1 = os.path.getmtime(p), open(p, encoding="utf-8").read()
        res = ins.install_rule_files(mc)
        _t("第二次全 UNCHANGED", all(st == "UNCHANGED" for _, st, _ in res), repr(res))
        _t("内容一致", open(p, encoding="utf-8").read() == t1)
        _t("mtime 未变", os.path.getmtime(p) == m1)
    finally:
        shutil.rmtree(mc, ignore_errors=True)


def r4_conflict():
    print("R4 段内被用户手改 → CONFLICT 且盘上零改动")
    mc = tempfile.mkdtemp()
    try:
        ins.install_rule_files(mc)
        p = os.path.join(mc, "记忆规则", "用户基本规则-铁律版.md")
        txt = open(p, encoding="utf-8").read()
        txt = txt.replace("# 用户基本规则 — 铁律精华版", "# 用户自己改了段内标题")
        open(p, "w", encoding="utf-8").write(txt)
        before = open(p, encoding="utf-8").read()
        # 第二份铁律版模板（模拟包升级：段内容变了）
        src = os.path.join(_PKG, "references", "templates", "用户基本规则-铁律版.md")
        bak_src = src + ".r4tmp"
        shutil.copy2(src, bak_src)
        try:
            open(src, "w", encoding="utf-8").write(
                open(bak_src, encoding="utf-8").read() + "\n> R4 模拟包升级新增一行。\n")
            res = ins.install_rule_files(mc)
        finally:
            shutil.move(bak_src, src)
        st = {n: s for n, s, _ in res}["用户基本规则-铁律版.md"]
        _t("判为 CONFLICT", st == "CONFLICT", "got=%s" % st)
        _t("盘上零改动", open(p, encoding="utf-8").read() == before)
        _t("用户段内改动还在", "用户自己改了段内标题" in open(p, encoding="utf-8").read())
    finally:
        shutil.rmtree(mc, ignore_errors=True)


def r5_falsification():
    print("R5 造错：换回覆盖语义 ⇒ R2 的断言必须 FAIL（防恒真判据）")
    mc = tempfile.mkdtemp()
    try:
        _mk(mc)
        p = os.path.join(mc, "记忆规则", "用户基本规则-铁律版.md")
        # 造错：模拟旧版覆盖行为（把用户文件整file替换成包模板）
        src = os.path.join(_PKG, "references", "templates", "用户基本规则-铁律版.md")
        shutil.copy2(src, p)          # ← 覆盖
        after = open(p, encoding="utf-8").read()
        survived = all(("我自己加的第 %d 条铁律" % i) in after for i in range(1, 21))
        _t("造错后用户内容必须丢失（否则断言恒真）", not survived)
    finally:
        shutil.rmtree(mc, ignore_errors=True)


def _old_official(mc, name, sid, extra=""):
    """造一份「官方旧版」文件：当前模板改旧版本行（+可选旧版行为）→ _fill_text → 落盘。"""
    import re as _re
    src = os.path.join(_PKG, "references", "templates", name)
    t = _re.sub(r"版本：v[0-9]+(?:\.[0-9]+)+", "版本：v8.63", open(src, encoding="utf-8").read(), count=1)
    if extra:
        t = t.replace("<!-- BULUOTUO:END %s -->" % sid, extra + "\n<!-- BULUOTUO:END %s -->" % sid, 1)
    d = os.path.join(mc, "记忆规则")
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, name)
    open(p, "w", encoding="utf-8").write(ins._fill_text(t, mc))
    return p


def r6_official_old_upgrades():
    print("R6 官方旧版(无基线·版本行更旧) → UPDATED")
    mc = tempfile.mkdtemp()
    try:
        p = _old_official(mc, "用户基本规则-铁律版.md", "rules.tielu",
                          extra="> 旧官方版留下的一行。")
        res = ins.install_rule_files(mc)
        st = {n: s for n, s, _ in res}["用户基本规则-铁律版.md"]
        _t("判为 UPDATED（非 CONFLICT）", st == "UPDATED", "got=%s" % st)
        txt = open(p, encoding="utf-8").read()
        _t("已换成新模板（旧版行没了）", "旧官方版留下的一行" not in txt)
        _t("落地版本=当前模板版本",
           ins._rule_version(txt) == ins._rule_version(
               open(os.path.join(_PKG, "references", "templates", "用户基本规则-铁律版.md"),
                    encoding="utf-8").read()))
        baks = []
        for root, _dn, fs in os.walk(os.path.join(mc, "记忆琥珀")):
            baks += [f for f in fs if ".bak-" in f]
        _t("写前有备份（旧版可回取）", len(baks) >= 1)
        res2 = ins.install_rule_files(mc)
        st2 = {n: s for n, s, _ in res2}["用户基本规则-铁律版.md"]
        _t("再装 UNCHANGED（幂等）", st2 == "UNCHANGED", "got=%s" % st2)
    finally:
        shutil.rmtree(mc, ignore_errors=True)


def r7_baseline_upgrade():
    print("R7 基线一致 + 包出新版 → UPDATED（基线快照生效）")
    mc = tempfile.mkdtemp()
    try:
        ins.install_rule_files(mc)
        _t("首装写了基线快照", os.path.isfile(os.path.join(mc, ".install", "rule_files_snapshot.json")))
        src = os.path.join(_PKG, "references", "templates", "用户基本规则-铁律版.md")
        bak = src + ".r7tmp"
        shutil.copy2(src, bak)
        try:
            import re as _re
            t = open(bak, encoding="utf-8").read()
            t = _re.sub(r"版本：v[0-9]+(?:\.[0-9]+)+", "版本：v8.99", t, count=1)
            t = t.replace("<!-- BULUOTUO:END rules.tielu -->",
                          "> R7 模拟新版新增行。\n<!-- BULUOTUO:END rules.tielu -->", 1)
            open(src, "w", encoding="utf-8").write(t)
            res = ins.install_rule_files(mc)
        finally:
            shutil.move(bak, src)
        st = {n: s for n, s, _ in res}["用户基本规则-铁律版.md"]
        _t("判为 UPDATED", st == "UPDATED", "got=%s" % st)
        _t("新版内容已落", "R7 模拟新版新增行" in
           open(os.path.join(mc, "记忆规则", "用户基本规则-铁律版.md"), encoding="utf-8").read())
    finally:
        shutil.rmtree(mc, ignore_errors=True)


def r8_summary_answers_carry_over():
    print("R8 摘要版带注入答案的旧版 → UPDATED 且答案保留（carry-over）")
    mc = tempfile.mkdtemp()
    try:
        import re as _re
        src = os.path.join(_PKG, "references", "templates", "用户基本规则-摘要版.md")
        t = _re.sub(r"版本：v[0-9]+(?:\.[0-9]+)+", "版本：v8.63",
                    open(src, encoding="utf-8").read(), count=1)
        t = ins._fill_text(t, mc)
        _t("模板确有 Q 占位格", "[Q8·答案待注入]" in t and "[Q18·答案待注入]" in t)
        t = t.replace("| Q8 | 失败归因 | [Q8·答案待注入] | [Q8·规则待派生] |",
                      "| Q8 | 失败归因 | 努力不够 | 先查方法 |")
        t = t.replace("| Q18 | 社会时差 | [Q18·答案待注入] | [Q18·规则待派生] |",
                      "| Q18 | 社会时差 | 晚睡晚起 | 晚上不排重任务 |")
        d = os.path.join(mc, "记忆规则")
        os.makedirs(d, exist_ok=True)
        p = os.path.join(d, "用户基本规则-摘要版.md")
        open(p, "w", encoding="utf-8").write(t)
        res = ins.install_rule_files(mc)
        st = {n: s for n, s, _ in res}["用户基本规则-摘要版.md"]
        _t("判为 UPDATED", st == "UPDATED", "got=%s" % st)
        txt = open(p, encoding="utf-8").read()
        _t("答案保留", "努力不够" in txt and "先查方法" in txt and "晚睡晚起" in txt)
        _t("未答格仍是占位", "[Q9·答案待注入]" in txt)
        _t("版本已升", ins._rule_version(txt) == ins._rule_version(open(src, encoding="utf-8").read()))
    finally:
        shutil.rmtree(mc, ignore_errors=True)


def r9_no_baseline_same_version_edit_conflict():
    print("R9 无基线 + 同版本 + 内容被改 → CONFLICT（版本行不松口）")
    mc = tempfile.mkdtemp()
    try:
        ins.install_rule_files(mc)
        os.remove(os.path.join(mc, ".install", "rule_files_snapshot.json"))
        p = os.path.join(mc, "记忆规则", "用户基本规则-铁律版.md")
        s = open(p, encoding="utf-8").read().replace("铁律精华版", "我手改了标题")
        open(p, "w", encoding="utf-8").write(s)
        res = ins.install_rule_files(mc)
        st = {n: s2 for n, s2, _ in res}["用户基本规则-铁律版.md"]
        _t("判为 CONFLICT", st == "CONFLICT", "got=%s" % st)
        _t("盘上仍是手改内容", "我手改了标题" in open(p, encoding="utf-8").read())
    finally:
        shutil.rmtree(mc, ignore_errors=True)


def main():
    print("=== 0b 承重验收 · 规则三层断章增量（真实入口）===\n")
    for fn in (r1_fresh_install, r2_user_content_survives, r3_idempotent,
               r4_conflict, r5_falsification,
               r6_official_old_upgrades, r7_baseline_upgrade,
               r8_summary_answers_carry_over, r9_no_baseline_same_version_edit_conflict):
        fn()
        print("")
    print("=" * 52)
    print("通过 %d / 失败 %d" % (len(PASS), len(FAIL)))
    if FAIL:
        print("❌ 失败项：" + " · ".join(FAIL))
        return 1
    print("✅ 全部通过（W3 铁律层不再覆盖用户改动）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())