#!/usr/bin/env python3
"""扫描 front-matter 生成 INDEX.md 与 llms.txt；--check 做只读校验（CI 用）。

用法:
  python3 00-meta/scripts/index.py            # 重写 INDEX.md 与 llms.txt
  python3 00-meta/scripts/index.py --check    # 只校验，不写文件，有问题退出码 1
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SKIP_DIRS = {"00-meta", ".git", ".keys", ".github"}
QUOTES = chr(34) + chr(39)
SKIP_NAMES = ("INDEX.md", "README.md", "AGENTS.md", "llms.txt")
TYPES = {"case", "concept", "contract", "errata", "reference", "explanation",
         "howto", "quiz", "plan", "log", "index"}
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+\.md)(?:#[^)]*)?\)")


def parse_front_matter(path):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    if not text.startswith("---"):
        return {}, text, False
    end = text.find(chr(10) + "---", 3)
    if end < 0:
        return {}, text, False
    meta = {}
    for line in text[3:end].splitlines():
        line = line.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        key, val = line.split(":", 1)
        meta[key.strip()] = val.strip().strip(QUOTES)
    return meta, text[end + 4:], True


def first_heading(body):
    for line in body.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return ""


def walk_markdown():
    for base, dirs, names in os.walk(ROOT):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for name in sorted(names):
            if not name.endswith(".md") or name in SKIP_NAMES:
                continue
            path = os.path.join(base, name)
            yield path, os.path.relpath(path, ROOT)


def collect():
    cases, docs, problems, warnings = [], [], [], []
    for path, rel in walk_markdown():
        meta, body, has_fm = parse_front_matter(path)
        row = {
            "rel": rel,
            "title": meta.get("id") or first_heading(body) or os.path.basename(rel)[:-3],
            "type": meta.get("type", ""),
            "scope": meta.get("scope", ""),
            "platform": meta.get("platform", ""),
            "module": meta.get("module", ""),
            "date": meta.get("date", meta.get("updated", "")),
            "status": meta.get("status", ""),
            "symptom": meta.get("symptom", ""),
        }
        if not has_fm:
            warnings.append("无 front-matter: %s" % rel)
        else:
            t = row["type"]
            if not t:
                problems.append("缺 type 字段: %s" % rel)
            elif t not in TYPES:
                problems.append("type 不在枚举内 (%s): %s" % (t, rel))
        (cases if rel.startswith("50-cases") else docs).append(row)
    return cases, docs, problems, warnings


def check_links() -> list:
    problems = []
    for path, rel in walk_markdown():
        _, body, _ = parse_front_matter(path)
        base = os.path.dirname(path)
        for target in LINK_RE.findall(body):
            if target.startswith(("http://", "https://")):
                continue
            if not os.path.exists(os.path.normpath(os.path.join(base, target))):
                problems.append("断链 %s -> %s" % (rel, target))
    return problems


def table(rows, header, keys):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    for r in rows:
        cells = []
        for i, k in enumerate(keys):
            v = r[k]
            cells.append("[%s](%s)" % (v, r["rel"]) if i == 0 and k == "rel" else v)
        out.append("| " + " | ".join(cells) + " |")
    return out


def render_index(cases, docs) -> str:
    cases = sorted(cases, key=lambda r: r["date"], reverse=True)
    docs = sorted(docs, key=lambda r: r["rel"])
    lines = [
        "# 索引（脚本生成，勿手改）",
        "",
        "重新生成：`python3 00-meta/scripts/index.py`",
        "",
        "## 案例（%d 条，按日期倒序）" % len(cases),
        "",
    ]
    lines += table(cases,
                   ["案例", "日期", "module", "scope", "platform", "状态", "现象"],
                   ["rel", "date", "module", "scope", "platform", "status", "symptom"])
    lines += ["", "## 知识条目（%d 条）" % len(docs), ""]
    lines += table(docs, ["条目", "type", "scope", "platform", "日期"],
                   ["rel", "type", "scope", "platform", "date"])
    lines += [""]
    return chr(10).join(lines)


GROUPS = [("10-common", "方法论与双栈对照"), ("20-linux", "Linux 内核态驱动"),
          ("30-rtos", "RTOS 侧驱动"), ("40-platforms", "平台私有事实"),
          ("50-cases", "案例库"), ("60-ref", "外部资料"), ("70-gaps", "我还不知道什么"),
          ("80-lab", "最小复现与脚本"), ("90-learn", "学习与交流"),
          ("GLOSSARY.md", "术语表")]


def render_llms(cases, docs) -> str:
    rows = sorted(cases + docs, key=lambda r: r["rel"])
    lines = [
        "# NPU 驱动知识库",
        "",
        "> 自研+外购 NPU、Linux+RTOS 双栈的驱动知识库。只收公开信息；自研私有事实（寄存器偏移、固件版本、时序参数）一律不入库。",
        "> 每条带 front-matter：type / scope / date。案例在 50-cases/，方法论在 10-common/，题库在 90-learn/quiz/。",
        "",
        "## 先读这几个",
        "",
        "- [README.md](README.md): 知识库是什么、怎么找",
        "- [INDEX.md](INDEX.md): 全量索引（脚本生成，勿手改）",
        "- [AGENTS.md](AGENTS.md): 给 AI/脚本的读写规则与 front-matter schema",
        "- [00-meta/conventions.md](00-meta/conventions.md): 硬约定",
        "",
    ]
    for prefix, title in GROUPS:
        bucket = [r for r in rows if r["rel"] == prefix or r["rel"].startswith(prefix + "/")]
        if not bucket:
            continue
        lines += ["## " + title, ""]
        for r in bucket:
            extra = " ".join(x for x in (r["type"], r["scope"], r["date"]) if x)
            note = (" — " + extra) if extra else ""
            lines.append("- [%s](%s)%s" % (r["title"], r["rel"], note))
        lines.append("")
    return chr(10).join(lines)


def read_if_exists(path) -> str:
    if not os.path.exists(path):
        return ""
    with open(path, encoding="utf-8") as f:
        return f.read()


def main():
    check = "--check" in sys.argv
    cases, docs, problems, warnings = collect()
    index_text = render_index(cases, docs)
    llms_text = render_llms(cases, docs)
    index_path = os.path.join(ROOT, "INDEX.md")
    llms_path = os.path.join(ROOT, "llms.txt")
    problems += check_links()
    if check:
        if read_if_exists(index_path) != index_text:
            problems.append("INDEX.md 与 front-matter 不同步（跑 python3 00-meta/scripts/index.py）")
        if read_if_exists(llms_path) != llms_text:
            problems.append("llms.txt 与 front-matter 不同步（跑 python3 00-meta/scripts/index.py）")
    else:
        with open(index_path, "w", encoding="utf-8") as f:
            f.write(index_text)
        with open(llms_path, "w", encoding="utf-8") as f:
            f.write(llms_text)
    print("%s: %d cases, %d docs, %d 无元数据" %
          ("check" if check else "written", len(cases), len(docs), len(warnings)))
    for w in warnings:
        print("  warn " + w)
    for p in problems:
        print("  FAIL " + p)
    if problems:
        sys.exit(1)


if __name__ == "__main__":
    main()