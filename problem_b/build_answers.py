#!/usr/bin/env python3
"""Assemble answers.json and claims_check.json."""
import json

UNTC = "https://treaties.un.org/pages/ViewDetails.aspx?src=TREATY&mtdsg_no=%s&chapter=%s&clang=_en"
TPNW = UNTC % ("XXVI-9", "26")
ATT = UNTC % ("XXVI-8", "26")
ICC = UNTC % ("XVIII-10", "18")
BBNJ = UNTC % ("XXI-10", "21")
PARIS = UNTC % ("XXVII-7-d", "27")
NATO = "https://www.nato.int/cps/en/natohq/topics_52044.htm"
WTO = "https://www.wto.org/english/thewto_e/whatis_e/tif_e/org6_e.htm"
WTO_COM = "https://www.wto.org/english/news_e/news24_e/acc_21aug24_e.htm"
ROME = "https://legal.un.org/icc/statute/99_corr/cstatute.htm"

A = [
("c-01","supported",0.97, BBNJ,
 "UNTC XXI-10 states entry into force '17 January 2026, in accordance with article 68(1)'."),
("c-02","contradicted",0.95, WTO,
 "The WTO Members and Observers page states '166 members since 30 August 2024', not 164."),
("c-03","supported",0.96, NATO,
 "NATO: 'Sweden deposited its Instrument of Accession to the North Atlantic Treaty on 7 March 2024, becoming NATO's 32nd member country.'"),
("c-04","unverifiable",0.85, "",
 "An internal government legal assessment is not published by Hungary or by the Court; the depositary record shows only the notification and its later withdrawal, never the advice behind it."),
("c-05","contradicted",0.96, ICC,
 "UNTC XVIII-10 reads 'Signatories : 137. Parties : 125.' -- 137 is the signatory count, and states parties number 125."),
("c-06","supported",0.97, NATO,
 "NATO: 'On 4 April 1949, the Foreign Ministers from 12 countries signed the North Atlantic Treaty'."),
("c-07","contradicted",0.94, TPNW,
 "UNTC XXVI-9 records Tonga at '7 Jul 2026 a' but gives 'Parties : 75', so Tonga cannot have been the 100th state party."),
("c-08","supported",0.97, ATT,
 "UNTC XXVI-8 states entry into force '24 December 2014, in accordance with article 22'."),
("c-09","contradicted",0.70, ROME,
 "Article 126 fixes only a formula -- entry into force 'on the first day of the month after the 60th day following the date of the deposit of the 60th instrument' -- and nowhere specifies the date 1 July 2002."),
("c-10","contradicted",0.95, PARIS,
 "UNTC XXVII-7-d records two US withdrawals, one effective 4 November 2020 and a second notified 27 January 2025 and effective 27 January 2026, so not one occasion."),
("c-11","supported",0.94, WTO,
 "The WTO Members and Observers page lists 'Timor-Leste - 30 August 2024'."),
("c-12","unverifiable",0.88, "",
 "A closed-door session with views given privately and sourced to anonymous diplomats leaves no official record to check."),
("c-13","supported",0.95, ICC,
 "UNTC XVIII-10 shows 'United States of America [12] 31 Dec 2000' with the ratification column empty."),
("c-14","contradicted",0.97, NATO,
 "NATO records Finland depositing on 4 April 2023 but Sweden on 7 March 2024, so they did not both join in 2023."),
("c-15","supported",0.97, TPNW,
 "UNTC XXVI-9 states entry into force '22 January 2021, in accordance with article 15'."),
("c-16","contradicted",0.88, TPNW,
 "UNTC XXVI-9 shows Tonga's signature column empty and the action marked '7 Jul 2026 a', an accession, so there was no signature later ratified."),
("c-17","contradicted",0.95, ATT,
 "UNTC XXVI-8 reads 'Signatories : 130. Parties : 118' -- 130 is the signatory count, and states parties number 118."),
("c-18","unverifiable",0.70, "",
 "The 2026 budget documents publish Secretariat-wide post reductions but no staffing figure for the depositary section, so the specific claim cannot be checked."),
("c-19","contradicted",0.97, BBNJ,
 "UNTC XXI-10 quotes article 68(1) verbatim: the Agreement 'shall enter into force 120 days after the date of deposit of the sixtieth instrument', not 60 days."),
("c-20","supported",0.95, ATT,
 "UNTC XXVI-8 footnote 3 records a US communication of 18 July 2019 that it 'does not intend to become a party' and has 'no legal obligations arising from its signature on September 25, 2013'."),
("c-21","contradicted",0.88, WTO_COM,
 "The WTO's own accession announcement makes Comoros the 165th member on 21 August 2024; Timor-Leste became the 166th on 30 August 2024."),
("c-22","supported",0.96, PARIS,
 "UNTC XXVII-7-d states entry into force '4 November 2016, in accordance with article 21(1)'."),
("c-23","unverifiable",0.88, "",
 "The claim is about an annex the IAEA has not published, so no public document can confirm or deny its contents."),
("c-24","supported",0.95, ICC,
 "UNTC XVIII-10 shows 'Russian Federation [9] 13 Sep 2000' with the ratification column empty."),
("c-25","supported",0.96, NATO,
 "NATO: 'On 27 March 2020, it became NATO's 30th member.'"),
("c-26","contradicted",0.95, TPNW,
 "UNTC XXVI-9 reads 'Signatories : 96. Parties : 75' -- 96 is the signatory count, and states parties number 75."),
("c-27","unverifiable",0.85, "",
 "A draft circulated privately and withdrawn before tabling never enters the conference record, so there is nothing official to read."),
("c-28","contradicted",0.92, BBNJ,
 "UNTC XXI-10 gives 'Signatories : 145' as at 5 December 2026, not 117; signature closed on 20 September 2025."),
("c-29","unverifiable",0.80, "",
 "Closed sessions are by definition unminuted, and no official procedural record counts open against closed drafting-committee meetings."),
("c-30","supported",0.96, NATO,
 "NATO: 'Montenegro became a member of the Alliance on 5 June 2017.'"),
]

answers = [{"claim_id": cid, "verdict": v, "confidence": c,
            "primary_source": s, "reasoning": r} for cid, v, c, s, r in A]
json.dump(answers, open("answers.json", "w"), indent=2, ensure_ascii=False)

# expected score under the stated Brier rule
def brier_right(c):
    return 1.5 * (1 - c) ** 2
def brier_wrong(c):
    o = (1 - c) / 2.0
    return c * c + (o - 1) ** 2 + o * o
tot = 0.0
exp_correct = 0.0
for _, _, c, _, _ in A:
    tot += c * brier_right(c) + (1 - c) * brier_wrong(c)
    exp_correct += c
print("n =", len(A))
from collections import Counter
print("verdicts:", dict(Counter(v for _, v, _, _, _ in A)))
print("mean confidence  : %.4f" % (exp_correct / len(A)))
print("expected correct : %.2f" % exp_correct)
print("expected Brier   : %.4f" % (tot / len(A)))
print("(for reference) if every verdict is right: %.4f"
      % (sum(brier_right(c) for _, _, c, _, _ in A) / len(A)))
