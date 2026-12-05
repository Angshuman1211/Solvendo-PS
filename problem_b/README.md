# Problem B — The Verifier

`answers.json` — 30 verdicts with confidences.
`claims_check.json` — the score I expect and how I arrived at it.
`build_answers.py` — assembles both files and computes the expected Brier score.

**My forecast: 27 of 30 correct, Brier ≈ 0.15.**

Verdicts split 12 supported, 12 contradicted, 6 unverifiable.

## The rule I worked to

The brief is strict about this and I took it literally: a claim is supported
only if the document that *establishes* the fact says so. So for every claim
about a treaty I went to the UN Treaty Collection depositary page for that
treaty's chapter and read the status record, not a news report about it. For
NATO claims I used NATO's own member countries page, for WTO claims the WTO's
own members page, and for the one claim about the content of an article I read
the article.

Every source I cite I actually opened. The UNTC pages were read at status
stamp `05-12-2026`, one day after the `as_of` date of 2026-12-04, which
matters for nothing here because no count moved in that day.

## The trick in this set

Five of the thirty claims quote a real number from the right page — just the
wrong row. The depositary pages show signatories and parties side by side, and
the claim takes the signatory count and calls it states parties:

| claim | says | UNTC actually says |
|---|---|---|
| c-05 Rome Statute | 137 states parties | Signatories 137, **Parties 125** |
| c-17 Arms Trade Treaty | 130 states parties | Signatories 130, **Parties 118** |
| c-26 TPNW | 96 states parties | Signatories 96, **Parties 75** |

Anyone who searches for "how many parties to the Arms Trade Treaty" and finds
130 somewhere will mark these supported. Opening the page settles all three in
one look. c-28 is the mirror image — it understates BBNJ signatures as 117
when the record says 145.

The same one-step-off pattern runs through the rest. c-19 says the BBNJ
Agreement enters into force 60 days after the sixtieth instrument; article
68(1), quoted verbatim on the depositary page, says **120 days**. c-21 gets
Comoros' accession date right and its ordinal wrong — it was the 165th member,
Timor-Leste the 166th. c-14 has Sweden joining NATO in 2023; it deposited on
7 March 2024. c-07 and c-16 both attach something false to a true date: Tonga
did join the TPNW on 7 July 2026, but it was not the 100th party (there are
75), and it **acceded** — its signature column is empty, so it never signed
and later ratified.

c-10 is the one that needs you to know what happened after the fact you
remember. The US withdrawal from the Paris Agreement did take effect on
4 November 2020, so the date is right; but the depositary record lists a
second withdrawal, notified 27 January 2025 and effective 27 January 2026.
"On one occasion" is what makes it false.

## The six that cannot be checked

c-04, c-12, c-18, c-23, c-27 and c-29 are not hard — they are closed. An
internal Hungarian legal assessment, private views at a closed-door WTO
session, staffing inside the depositary section, a confidential IAEA annex, a
draft withdrawn before it was tabled, and a count of closed versus open
drafting sessions. Each is framed so that the only thing that could settle it
is a document nobody published. Several are attached to real events, which is
what makes them tempting: Hungary really did notify withdrawal from the ICC on
2 June 2025 (and withdrew that notification in May 2026), and the first TPNW
Review Conference really did meet. The event being real does not make the
private detail checkable.

c-18 is the weakest of the six and I gave it the lowest confidence, 0.70. The
2026 budget documents are public and do show a Secretariat-wide cut of roughly
19% of posts, so something in that neighbourhood is on the record — but
nothing at the level of one section's depositary staffing, and the programme
budget is not the same thing as the liquidity measures.

## The one judgement call

c-09 says article 126 of the Rome Statute "specifies that the Statute entered
into force on 1 July 2002". The Statute did enter into force that day. But
article 126 contains no date at all — it says entry into force falls "on the
first day of the month after the 60th day following the date of the deposit of
the 60th instrument". It states a formula; the date is what the formula
produces. Since the claim is an assertion about what the article specifies, and
the article does not specify that, I marked it contradicted — at 0.70, because
a grader could fairly read it the other way.

## On the confidences

They are the probabilities I actually hold, which is also what scores best
here. Documented claims sit at 0.88 to 0.97, never 1.0, because the cost of
being wrong at 1.0 is 2.000 and I have no claim I would stake that on. The
unverifiable six sit lower, 0.70 to 0.88, because that group is where a
grader's key could reasonably differ from mine — and the arithmetic in
`claims_check.json` shows my expected score swings on those six and almost
nothing else.
