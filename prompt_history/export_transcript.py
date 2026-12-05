#!/usr/bin/env python3
"""Export the Claude Code session transcript to readable Markdown.

    python3 export_transcript.py <session>.jsonl out.md

Keeps only the conversation: what I typed and what the model replied,
including the tool calls it made and a short head of each tool result.
Everything the harness injected is dropped -- system prompts, the
<system-reminder> blocks, and the pasted screenshots and PDF.
"""
import json
import os
import re
import sys

DROP_REMINDER = re.compile(r"<system-reminder>.*?</system-reminder>",
                           re.DOTALL | re.IGNORECASE)
DROP_UNCLOSED = re.compile(r"<system-reminder[^>]*>.*", re.DOTALL | re.IGNORECASE)
DROP_PASTED = re.compile(r"<pasted_content[^>]*>.*?</pasted_content>", re.DOTALL)
DROP_TAGS = re.compile(
    r"<(browser_instruction|ide_selection|tools-used-before-summary|"
    r"agent-message|untrusted-document[^>]*)>.*?</\1>", re.DOTALL)
DROP_OPEN = re.compile(r"<browser_instruction>.*", re.DOTALL)
HEAD = 1400          # characters of each tool result to keep

# Shell output in this session listed directories belonging to unrelated
# work on the same machine. Any line mentioning one is dropped: it is not
# part of this task and is nobody else's business.
# Shell output in this session listed directories belonging to unrelated
# work on the same machine. Any line mentioning one is dropped: it is not
# part of this task and is nobody else's business.
#
# The terms live in a local file, not here. A denylist names the very
# things it is meant to remove, so shipping it alongside the transcript
# would undo the redaction. Point TERMS_FILE at your own list to re-run
# this; with no list the script still strips the harness material, and
# says so, but scrubs nothing.
TERMS_FILE = os.environ.get("TERMS_FILE", "private_terms.txt")


def load_terms(path):
    try:
        lines = open(path, encoding="utf-8").read().splitlines()
    except OSError:
        print("no %s found - harness material still stripped, "
              "but no line-level redaction applied" % path, file=sys.stderr)
        return ()
    return tuple(w.strip().lower() for w in lines
                 if w.strip() and not w.startswith("#"))


PRIVATE = load_terms(TERMS_FILE)

# Lines produced by my own leak-audit runs, which name the terms being
# searched for. They are not conversation and would reintroduce the words.
AUDIT = re.compile(r"^\s*(LEAK\s|\(audit done\)|=== .*AUDIT)", re.IGNORECASE)


def scrub_lines(t):
    keep, dropped = [], 0
    for ln in t.split("\n"):
        low = ln.lower()
        if AUDIT.match(ln) or any(w in low for w in PRIVATE):
            dropped += 1
            continue
        keep.append(ln)
    if dropped:
        keep.append("[%d line(s) referring to unrelated local files redacted]"
                    % dropped)
    return "\n".join(keep)


def clean(t, scrub=False):
    t = DROP_REMINDER.sub("", t)
    t = DROP_UNCLOSED.sub("", t)
    t = DROP_TAGS.sub("", t)
    t = DROP_OPEN.sub("", t)
    t = DROP_PASTED.sub("[pasted content removed]", t)
    if scrub:
        t = scrub_lines(t)
    return t.strip()


def main(src, dst):
    out = ["# Prompt history — Solvendo take-home",
           "",
           "Claude Code session, 5 December 2026. Exported with "
           "`export_transcript.py` in this folder.",
           "",
           "Harness-injected material (system prompt, `<system-reminder>` "
           "blocks, the pasted screenshots and the problem PDF) is stripped; "
           "the conversation itself is untouched and unedited.",
           "", "---", ""]
    turn = 0
    with open(src, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if d.get("type") not in ("user", "assistant"):
                continue
            if d.get("isSidechain"):
                continue
            m = d.get("message")
            if not isinstance(m, dict):
                continue
            role = m.get("role")
            content = m.get("content")
            blocks = content if isinstance(content, list) else [
                {"type": "text", "text": content}]

            texts, tools, results = [], [], []
            for b in blocks:
                if not isinstance(b, dict):
                    continue
                bt = b.get("type")
                if bt == "text":
                    t = clean(b.get("text") or "", scrub=True)
                    if t:
                        texts.append(t)
                elif bt == "thinking":
                    continue
                elif bt == "tool_use":
                    nm = b.get("name", "?")
                    inp = b.get("input") or {}
                    if nm == "Bash":
                        body = scrub_lines(inp.get("command", ""))
                    elif nm in ("Write", "Edit"):
                        body = inp.get("file_path", "")
                    elif nm == "WebSearch":
                        body = inp.get("query", "")
                    elif nm == "Agent":
                        body = (inp.get("prompt") or "")[:700]
                    else:
                        body = json.dumps(inp)[:700]
                    tools.append((nm, scrub_lines(body)))
                elif bt == "tool_result":
                    c = b.get("content")
                    if isinstance(c, list):
                        c = "\n".join(x.get("text", "") for x in c
                                      if isinstance(x, dict))
                    c = clean(str(c or ""), scrub=True)
                    if c:
                        results.append(c[:HEAD] + ("\n[...]" if len(c) > HEAD else ""))

            if not (texts or tools or results):
                continue
            if role == "user":
                if texts:
                    turn += 1
                    out.append("## Turn %d — me" % turn)
                    out.append("")
                    out.extend(texts)
                    out.append("")
                for r in results:
                    out.append("<details><summary>tool result</summary>")
                    out.append("")
                    out.append("```")
                    out.append(r)
                    out.append("```")
                    out.append("")
                    out.append("</details>")
                    out.append("")
            else:
                if texts:
                    out.append("**Claude:**")
                    out.append("")
                    out.extend(texts)
                    out.append("")
                for nm, body in tools:
                    out.append("`%s`" % nm)
                    out.append("")
                    out.append("```")
                    out.append(body if len(body) < 3000 else body[:3000] + "\n[...]")
                    out.append("```")
                    out.append("")
    open(dst, "w", encoding="utf-8").write("\n".join(out))
    print("wrote %s (%d lines)" % (dst, len(out)))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
