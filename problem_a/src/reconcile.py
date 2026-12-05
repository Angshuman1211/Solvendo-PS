#!/usr/bin/env python3
"""Reconcile two company registers.

    python3 reconcile.py register_a.csv register_b.csv matches.csv

Pure standard library, single core, no network. The approach:

  1. Normalise every field. Names are tokenised, punctuation-shattered legal
     forms are glued back together, abbreviations are expanded, and the token
     vocabulary of the two input files is used to repair spelling corruption.
     Dates are parsed into the SET of readings they could have, because both
     DD/MM/YYYY and MM/DD/YYYY occur inside the same file.
  2. Gate on jurisdiction and city. The generator blanks and abbreviates these
     but never substitutes a different value, so a disagreement between two
     filled values rules a pair out.
  3. Generate candidates from exact keys (address, date, name) plus rare-token
     keys with a one-deletion neighbourhood for typo tolerance.
  4. Score on name similarity and accept on corroboration from address or date.
"""
import csv
import itertools
import re
import sys
import unicodedata
from collections import defaultdict

# ------------------------------------------------------------------ config
# Both frequency cutoffs are fractions of the corpus, not absolute counts,
# so the program behaves the same way on a larger or smaller pair of files.
RARE_FRAC = 0.004   # a name token rarer than this identifies a company
REAL_FRAC = 0.0005  # a token at least this common is a correctly spelled word
T_HIGH = 1.00       # names identical once normalised: accept on name alone
T_MID = 0.70        # a weaker name needs a shared rare token AND corroboration

LEGAL = {
    "ltd", "limited", "llc", "lc", "plc", "inc", "incorporated", "corporation",
    "corp", "co", "company", "pte", "ltda", "sa", "sarl", "gmbh", "ag", "bv",
    "nv", "kk", "fze", "pvt", "private", "aktiengesellschaft", "kabushiki",
    "kaisha", "sas", "spa", "aps", "oy", "ab", "as", "kft", "srl", "oyj",
    "mbh", "sl", "bhd", "sdn", "pc", "llp", "lp",
}
ABBREV = {
    "intl": "international", "int": "international", "intnl": "international",
    "bros": "brothers", "bro": "brothers",
    "inds": "industries", "ind": "industries", "indus": "industries",
    "tech": "technologies", "techs": "technologies", "technology": "technologies",
    "pharma": "pharmaceuticals", "pharm": "pharmaceuticals",
    "pharmaceutical": "pharmaceuticals",
    "ent": "enterprises", "ents": "enterprises", "enterprise": "enterprises",
    "engg": "engineering", "eng": "engineering",
    "elec": "electronics", "electronic": "electronics",
    "chem": "chemicals", "chemical": "chemicals",
    "infra": "infrastructure", "mfg": "manufacturing",
    "natl": "national", "nat": "national", "glob": "global",
    "hldgs": "holdings", "hldg": "holdings", "holding": "holdings",
    "sols": "solutions", "solution": "solutions",
    "logistic": "logistics", "trade": "trading",
    "imp": "imports", "exp": "exports", "import": "imports", "export": "exports",
    "os": "overseas", "sys": "systems", "system": "systems",
    "corpn": "corporation",
}
STOP = {"and", "the", "of"}
MONTHS = {m: i + 1 for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun",
     "jul", "aug", "sep", "oct", "nov", "dec"])}
_comb = unicodedata.combining


def deaccent(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s) if not _comb(c))


# ------------------------------------------------------------------ names
def raw_tokens(name):
    """Tokenise, glue shattered initials, expand abbreviations."""
    toks = re.sub(r"[^a-z0-9]+", " ", deaccent(name).lower()).split()
    out, run = [], []
    for t in toks:
        if len(t) == 1 and t.isalpha():
            run.append(t)
            continue
        if run:
            out.append("".join(run) if len(run) > 1 else run[0])
            run = []
        out.append(t)
    if run:
        out.append("".join(run) if len(run) > 1 else run[0])
    return [ABBREV.get(t, t) for t in out]


def build_repair(df, real_df):
    """Map misspelled tokens onto the correctly spelled token they came from.

    Two tokens that share a one-character deletion are within one edit of
    each other, which also catches the transpositions and doubled letters in
    this data. Only tokens that are rare are corrected, and only onto tokens
    that are common, so real company names are never folded together.
    """
    real = [t for t, c in df.items() if c >= real_df]
    dv = defaultdict(list)
    for t in real:
        dv[t].append(t)
        for i in range(len(t)):
            dv[t[:i] + t[i + 1:]].append(t)
    fix = {}
    for t, c in df.items():
        if c >= real_df or len(t) < 4:
            continue
        best, bestdf = None, 0
        for v in [t] + [t[:i] + t[i + 1:] for i in range(len(t))]:
            for r in dv.get(v, ()):
                if abs(len(r) - len(t)) <= 2 and df[r] > bestdf:
                    best, bestdf = r, df[r]
        if best is not None:
            fix[t] = best
    return fix


def split_name(toks, fix, splits):
    """Repair a token list into (core, legal).

    Three corruptions are undone here: misspelling (via fix), two words run
    together (via splits), and legal forms shattered into single letters,
    whose one-character debris carries no information and is dropped.
    """
    core, legal = [], []
    for t0 in toks:
        for t in splits.get(t0, (fix.get(t0, t0),)):
            if t in LEGAL:
                legal.append(t)
            elif t in STOP or len(t) < 2:
                continue
            else:
                core.append(t)
    return core, legal


def build_splits(df, real_df):
    """Find tokens that are two known words run together.

    'PelunaIntl' and 'PteLtd' arrive as one token; splitting them restores
    both the brand and the legal form.
    """
    real = {t for t, c in df.items() if c >= real_df} | LEGAL
    out = {}
    for t, c in df.items():
        if c >= real_df or len(t) < 6:
            continue
        for i in range(3, len(t) - 2):
            a, b = t[:i], t[i:]
            if a in real and b in real:
                out[t] = (ABBREV.get(a, a), ABBREV.get(b, b))
                break
    return out


# ----------------------------------------------------------------- cities
def learn_cities(*tables):
    seen = defaultdict(int)
    for tab in tables:
        for r in tab:
            c = r[3].strip()
            if not c or "," in c or (c.isupper() and len(c) <= 4):
                continue
            s = " ".join(deaccent(c).lower().split())
            if s:
                seen[s] += 1
    return frozenset(k for k, v in seen.items() if v >= 3)


def city_set(raw, known):
    s = deaccent(raw).strip().lower()
    if not s:
        return frozenset()
    if "," in s:
        s = s.rsplit(",", 1)[-1].strip()
    s = " ".join(re.sub(r"[^a-z ]+", " ", s).split())
    if not s:
        return frozenset()
    if s in known:
        return frozenset([s])
    if len(s) <= 4:
        return frozenset(c for c in known if c.startswith(s))
    return frozenset([s])


def addr_key(raw):
    s = " ".join(deaccent(raw).lower().split())
    if not s:
        return "", ""
    m = re.match(r"^\s*(\d+)\s+(.*?)\s*,\s*(.*)$", s)
    if not m:
        return " ".join(re.sub(r"[^a-z0-9 ]+", " ", s).split()), ""
    num, kind, city = m.group(1), m.group(2), m.group(3)
    kind = " ".join(re.sub(r"[^a-z ]+", " ", kind).split())
    city = " ".join(re.sub(r"[^a-z ]+", " ", city).split())
    return "%s|%s|%s" % (num, kind, city), city


# ------------------------------------------------------------------ dates
def date_set(raw):
    s = raw.strip()
    if not s:
        return frozenset(), None
    m = re.fullmatch(r"(\d{4})-(\d{1,2})-(\d{1,2})", s)
    if m:
        y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
        return (frozenset([(y, mo, d)]) if 1 <= mo <= 12 and 1 <= d <= 31
                else frozenset()), y
    m = re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})", s)
    if m:
        x, y2, yr = int(m.group(1)), int(m.group(2)), int(m.group(3))
        out = set()
        if 1 <= y2 <= 12 and 1 <= x <= 31:
            out.add((yr, y2, x))
        if 1 <= x <= 12 and 1 <= y2 <= 31:
            out.add((yr, x, y2))
        return frozenset(out), yr
    m = re.fullmatch(r"(\d{1,2})\s+([A-Za-z]{3,})\.?\s+(\d{4})", s)
    if m:
        mo = MONTHS.get(m.group(2)[:3].lower())
        if mo:
            return frozenset([(int(m.group(3)), mo, int(m.group(1)))]), int(m.group(3))
    m = re.fullmatch(r"([A-Za-z]{3,})\.?\s+(\d{1,2}),?\s+(\d{4})", s)
    if m:
        mo = MONTHS.get(m.group(1)[:3].lower())
        if mo:
            return frozenset([(int(m.group(3)), mo, int(m.group(2)))]), int(m.group(3))
    m = re.search(r"(19|20)\d{2}", s)
    if m:
        return frozenset(), int(m.group(0))
    return frozenset(), None


# ----------------------------------------------------------------- record
class Rec:
    __slots__ = ("rid", "core", "coreset", "corestr", "tri", "legal",
                 "cities", "dates", "year", "juris", "addr", "rare", "w")

    def __init__(self, rid, core, legal, juris, cities, addr, dates, year, df,
                 rare_df):
        self.rid = rid
        self.core = core
        self.coreset = frozenset(core)
        self.corestr = "".join(core)
        s = self.corestr
        self.tri = (frozenset(s[i:i + 3] for i in range(len(s) - 2))
                    if len(s) >= 3 else (frozenset([s]) if s else frozenset()))
        self.legal = frozenset(legal)
        self.juris = juris
        self.cities = cities
        self.addr = addr
        self.dates = dates
        self.year = year
        self.rare = tuple(t for t in dict.fromkeys(core) if df[t] <= rare_df)


def load(path):
    with open(path, newline="", encoding="utf-8", errors="replace") as f:
        rows = list(csv.reader(f))
    hdr = [h.strip().lower() for h in rows[0]]
    cols = ("record_id", "name", "jurisdiction", "city",
            "address_line", "incorporated", "registry_ref")
    idx = [hdr.index(c) for c in cols]
    return [[r[i] if i < len(r) else "" for i in idx]
            for r in rows[1:] if r and len(r) >= 2]


# -------------------------------------------------------------- similarity
def name_sim(a, b):
    if not a.coreset or not b.coreset:
        return 0.0
    if a.core == b.core:
        return 1.0
    inter = len(a.coreset & b.coreset)
    jac = inter / (len(a.coreset) + len(b.coreset) - inter)
    ti = len(a.tri & b.tri)
    dice = 2.0 * ti / (len(a.tri) + len(b.tri)) if (a.tri and b.tri) else 0.0
    sim = jac if jac > dice else dice
    # truncation: one name is a prefix of the other
    x, y = a.corestr, b.corestr
    if len(x) > len(y):
        x, y = y, x
    if len(x) >= 5 and y.startswith(x):
        p = len(x) / len(y)
        if p > sim:
            sim = p
    return sim


def main(path_a, path_b, out_path):
    ta, tb = load(path_a), load(path_b)

    # pass 1: vocabulary of the two files, then the spelling repair map
    tok_a = [raw_tokens(r[1]) for r in ta]
    tok_b = [raw_tokens(r[1]) for r in tb]
    df_all = defaultdict(int)
    for toks in itertools.chain(tok_a, tok_b):
        for t in set(toks):
            df_all[t] += 1
    n_rec = len(ta) + len(tb)
    real_df = max(8, round(REAL_FRAC * n_rec))
    rare_df = max(40, round(RARE_FRAC * n_rec))
    fix = build_repair(df_all, real_df)
    splits = build_splits(df_all, real_df)

    # pass 2: build records
    known = learn_cities(ta, tb)
    df_core = defaultdict(int)
    parsed = []
    for tab, toks in ((ta, tok_a), (tb, tok_b)):
        out = []
        for r, tk in zip(tab, toks):
            core, legal = split_name(tk, fix, splits)
            for t in set(core):
                df_core[t] += 1
            out.append((r, core, legal))
        parsed.append(out)

    def make(rows):
        recs = []
        for r, core, legal in rows:
            cell = r[4].strip() or (r[3].strip() if "," in r[3] else "")
            ak, acity = addr_key(cell) if cell else ("", "")
            cities = city_set(r[3], known) or (city_set(acity, known) if acity
                                               else frozenset())
            dates, year = date_set(r[5])
            recs.append(Rec(r[0].strip(), core, legal, r[2].strip().upper(),
                            cities, ak, dates, year, df_core, rare_df))
        return recs

    A, B = make(parsed[0]), make(parsed[1])

    # index over B
    exact = defaultdict(list)
    tok = defaultdict(list)
    tokblank = defaultdict(list)
    for i, r in enumerate(B):
        if r.addr:
            exact["A" + r.addr].append(i)
        for d in r.dates:
            exact["D%d-%d-%d" % d].append(i)
        if r.core:
            ts = sorted(r.coreset)
            exact["N" + " ".join(ts)].append(i)
            exact["C" + r.corestr].append(i)
            if len(ts) >= 2:
                for x, y in itertools.combinations(ts, 2):
                    exact["P" + x + "|" + y].append(i)
        for t in r.rare:
            vs = [t] + [t[:k] + t[k + 1:] for k in range(len(t))]
            tgt = tok if r.juris else tokblank
            for v in vs:
                (tgt[(v, r.juris)] if r.juris else tgt[v]).append(i)
    alljur = sorted({r.juris for r in B if r.juris})

    out = []
    for a in A:
        cand = set()
        if a.addr:
            cand.update(exact.get("A" + a.addr, ()))
        for d in a.dates:
            cand.update(exact.get("D%d-%d-%d" % d, ()))
        if a.core:
            ts = sorted(a.coreset)
            cand.update(exact.get("N" + " ".join(ts), ()))
            cand.update(exact.get("C" + a.corestr, ()))
            if len(ts) >= 2:
                for x, y in itertools.combinations(ts, 2):
                    cand.update(exact.get("P" + x + "|" + y, ()))
        for t in a.rare:
            vs = [t] + [t[:k] + t[k + 1:] for k in range(len(t))]
            for v in vs:
                cand.update(tokblank.get(v, ()))
                if a.juris:
                    cand.update(tok.get((v, a.juris), ()))
                else:
                    for j in alljur:
                        cand.update(tok.get((v, j), ()))
        aj, ac, ad, adt, ay = a.juris, a.cities, a.addr, a.dates, a.year
        arare = frozenset(a.rare)
        for i in cand:
            b = B[i]
            if aj and b.juris and aj != b.juris:
                continue
            if ac and b.cities and not (ac & b.cities):
                continue
            if ay and b.year and ay != b.year:
                continue
            if adt and b.dates and not (adt & b.dates):
                continue
            same_addr = bool(ad and b.addr and ad == b.addr)
            same_date = bool(adt and b.dates)        # gate already forced overlap
            # an exact address and an exact full date together identify a
            # company even when the two files disagree about its name
            if same_addr and same_date:
                out.append((a.rid, b.rid))
                continue
            ns = name_sim(a, b)
            if ns >= T_HIGH:
                out.append((a.rid, b.rid))
            elif (ns >= T_MID
                  and (same_addr or same_date or (ay and b.year))
                  and not arare.isdisjoint(b.rare)):
                # a weaker name is only believed when the two records share
                # an identifying token, not merely an industry word
                out.append((a.rid, b.rid))

    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerows(out)
    return len(out)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print(__doc__)
        sys.exit(2)
    n = main(sys.argv[1], sys.argv[2], sys.argv[3])
    print("wrote %d pairs to %s" % (n, sys.argv[3]), file=sys.stderr)
