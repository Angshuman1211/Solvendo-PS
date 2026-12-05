# Problem A — The Reconciler

```sh
./run.sh register_a.csv register_b.csv matches.csv
```

Standard library only. About 7 seconds on the supplied files, one core, no network.

Measured on `sample_key.csv`: **precision 0.9935, recall 0.9266, F1 0.9589.**

## What the data turned out to be

I spent the first hour measuring rather than coding, and most of the design
fell out of five facts.

**Names are corrupted in six separate ways, not one.** Case and punctuation
(`Bharwan Allied Motors LLC.` / `L.L.C.`), abbreviation (`Intl.`, `Bros.`,
`Pharma`, `O/S`), single-character typos (`Sysstems`, `Internaitonal`,
`Txetiles`), word boundaries moving (`FisheriesA G`, `CoS teel`,
`PelunaIntl.`), truncation (`Maplecroft Impo`, `Torara See`), and in 640
records the name is simply blank. Each one needs its own repair.

**Dates are ambiguous inside a single file.** Both `DD/MM/YYYY` and
`MM/DD/YYYY` appear in register A — 3,584 rows have a first component above
12 and 3,514 have a second component above 12. So a slash date cannot be
parsed to one value. I parse every date into the *set* of readings it could
have and call two dates compatible when their sets intersect.

**Jurisdiction and city never disagree on a true pair.** Across the key's
1,405 pairs where both jurisdictions are filled, they are always equal; same
for city across 1,236 pairs. I checked this independently of the key as well:
in 44,702 records where a city column can be compared against the city inside
that record's own `address_line`, they never contradict. The generator blanks
and abbreviates these fields but never substitutes a different value, so a
disagreement between two filled values is a hard veto. This is what makes the
search cheap.

**`registry_ref` is useless.** It is shared by zero true pairs, exactly as the
brief says. I ignore it.

**City abbreviations are three-letter prefixes**, and `KOL` is genuinely
ambiguous between Kolkata and Koln, so a city resolves to a *set* and
jurisdiction settles it.

## How it works

1. **Normalise.** Tokenise names, glue back legal forms that punctuation
   shattered into single letters (`B.V.` → `b v` → `bv`), expand
   abbreviations, drop legal forms and one-character debris from the
   comparable part of the name.

2. **Repair spelling, using the two input files as the dictionary.** A token
   appearing in at least 0.05% of records is treated as correctly spelled.
   Any rarer token that is within one edit of a common one is rewritten to it,
   found via shared one-character deletions, which also catches transpositions
   and doubled letters. A rare token that is two known words run together is
   split. This pass costs 10 ms, is learned at run time from whatever files
   are passed in, and is what lifted recall from 0.886 to 0.926.

3. **Generate candidates** from exact keys (address, each date reading, the
   token set, the token set with spaces removed, every pair of tokens) plus,
   for typo tolerance, each identifying token and its one-deletion
   neighbourhood, indexed per jurisdiction so a shared brand does not drag in
   every record that carries it. 1.08 million candidate pairs out of 2.5
   billion possible, holding 96.5% of the true pairs.

4. **Veto** on jurisdiction, city, year or full date disagreeing.

5. **Accept** when the normalised names are identical; or when an exact
   address and an exact date both agree, which was right 85 times out of 85
   regardless of the name; or when the names are close, the two records share
   an identifying token, and an address, date or year corroborates it.

## What I decided not to do

Some true pairs have had their name replaced outright and share nothing with
their partner but a country and a city — `Noruna Group Granite K.K.` is the
same company as `Quoin Allied Foods KK`. 58 of the key's 1,649 pairs are like
this. I measured what it costs to go after them: an exact address alone is
right 7% of the time, an exact date alone 15%, a date plus a city 25%. Since
F1 only improves when added pairs are right more than about half the time,
every one of those rules loses. They are the reason recall stops at 0.93 and
not higher, and the honest answer is that they are unreachable, not that I
missed them.

I also do not force a one-to-one assignment. The key shows 63 A records with
two matches and 3 with three, so the relation is genuinely many-to-many.

## Checking myself

`src/evaluate.py` scores output against the key. Beyond the headline numbers:
bootstrapping over the sampled A records puts F1 in [0.952, 0.966]; tuning the
three thresholds on half the sample and scoring the other half, over 20
splits, costs 0.0003 of F1, so the rule is not fitted to this sample. Output
is identical when both input files are row-shuffled, and the program runs
correctly on a 3-row file and on half-size files.

## Layout

| path | what it is |
|---|---|
| `run.sh` | entry point |
| `src/reconcile.py` | the whole program, standard library only |
| `src/evaluate.py` | scores a matches.csv against a key |
| `matches.csv` | output for the supplied register_a / register_b |
| `claims.json` | the score I expect, and how I measured it |
| `SETUP.md` | install steps (there are none) |
