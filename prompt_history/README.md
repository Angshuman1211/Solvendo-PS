# Prompt history

`transcript.md` — the Claude Code session that produced both answers, in order,
unedited apart from the redaction described below.
`export_transcript.py` — the script that produced it from the session log.

It is one session, run on 5 December 2026, start to finish: reading the data,
the measurement work, the wrong turns, and the writing.

## What was removed, and why

The session log mixes the conversation with things the harness injected and
with shell output from my own machine. Three categories are stripped:

1. **Harness material** — the system prompt, `<system-reminder>` blocks, the
   browser-tool instructions, and the pasted email screenshots and problem
   PDF. None of it is conversation.

2. **Unrelated local files.** Early on the model ran `git status`,
   `ls ~/Downloads` and `ls ~/.claude/projects`, which printed directory
   listings for other work of mine on the same laptop — other projects,
   coursework, personal files. Any line naming one is replaced with a count
   of the lines dropped. This is the "things you cannot share" case the brief
   mentions; it is other people's project names and my own private files, and
   none of it bears on these two problems.

3. **My own leak-audit output.** Checking (2) meant grepping for the very
   words I was trying to remove, which put them back into the log. Those
   lines are dropped too. The same trap caught the script: it originally
   carried its denylist inline, so the file doing the redacting published
   the list. Hence the external file above.

Nothing in the reasoning, the code, the measurements or the dead ends has
been touched. The redaction is line-level and leaves a marker wherever it
fires, so you can see exactly where and how much.

## Reproducing it

```sh
TERMS_FILE=my_terms.txt python3 export_transcript.py <session>.jsonl transcript.md
```

One term per line; any line containing one is dropped. The list is read from
a file rather than written into the script, and that file is **not in this
archive**, because a denylist enumerates the very things it exists to remove
and shipping it next to the transcript would undo the redaction. With no
list the script still strips the harness material and tells you it scrubbed
nothing.

## What the session actually shows

The shape of it, if you want to skim: about the first third is measurement
before any matcher exists — counting how names are corrupted, discovering
that slash dates are ambiguous *within* one file, and establishing that
jurisdiction and city never disagree on a true pair, which is the fact the
whole design rests on. Then a first matcher at F1 0.9347, a look at what it
was missing, the spelling-repair pass that took it to 0.9535, token splitting
to 0.9568, and a bootstrap and split-half check to decide whether the last
0.002 was real or noise. Two things were tried and dropped on measurement:
matching on an address alone, and matching on a date alone. Problem B is at
the end, and is mostly reading depositary pages.

One correction mid-session worth noting: the city-learning code first used
string length to tell an abbreviation from a city name, which silently
dropped Koln, Lyon and Pune. Abbreviations are distinguished by being
capitalised, not by being short.
