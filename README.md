# Solvendo Internship 2026 — Angshuman Chakravertty

Both problems. Each folder stands on its own and has its own README with the
reasoning.

| folder | what |
|---|---|
| [`problem_a/`](problem_a/) | The Reconciler — `run.sh`, source, `matches.csv`, `claims.json` |
| [`problem_b/`](problem_b/) | The Verifier — `answers.json`, `claims_check.json` |
| [`prompt_history/`](prompt_history/) | the full Claude Code session, and the script that exported it |

## Problem A

```sh
cd problem_a && ./run.sh register_a.csv register_b.csv matches.csv
```

Python 3 standard library only. Nothing to install, no network. About 7
seconds on the supplied 50,000 x 50,000 files, one core.

Measured against `sample_key.csv`: **precision 0.9935, recall 0.9266,
F1 0.9589.** I claim 0.952 on unseen files, slightly below the measurement,
for reasons set out in `problem_a/claims.json`.

The short version of the approach: the generator corrupts fields by blanking,
abbreviating and misspelling them, but it never substitutes a *different*
jurisdiction or city — which makes those two fields a hard veto and the search
cheap. Names are repaired against a vocabulary learned from the two input
files at run time, which is what most of the accuracy comes from. Dates are
parsed into the set of readings they could have, because `DD/MM` and `MM/DD`
both occur inside the same file.

## Problem B

**12 supported, 12 contradicted, 6 unverifiable. I expect 27 of 30 correct,
Brier ≈ 0.15.**

Every verdict is traced to the document that establishes the fact — the UN
Treaty Collection depositary record, NATO's and the WTO's own pages, the text
of the article — never to reporting about it. Five claims in the set quote a
real number off the right page but the wrong row, giving the *signatories*
count as the number of states parties; opening the page settles all of them.

## Format checks

Both supplied checkers pass:

```
OK: matches.csv is well-formed — 30,438 unique pairs.
OK: answers.json is well-formed — 30 answers.
```

## A note on the prompt history

It is included and it is the untidy version. One thing is redacted: shell
output from early in the session listed directories of unrelated work on my
laptop. `prompt_history/README.md` says exactly what was removed and the
script that does it is in the folder.
