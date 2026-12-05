#!/usr/bin/env python3
"""Score matches.csv against sample_key.csv.

    python3 evaluate.py matches.csv sample_key.csv

The key lists every correct match for 2,500 A records, including the ones
with no match at all, so precision and recall can both be measured honestly
-- but only on predictions whose A record is in that sample.
"""
import csv
import sys
from collections import defaultdict


def main(pred_path, key_path):
    truth = defaultdict(set)
    sample = set()
    with open(key_path, newline="", encoding="utf-8") as f:
        rd = csv.reader(f)
        head = next(rd)
        if head and head[0].strip().lower() != "a_record_id":
            f.seek(0)
            rd = csv.reader(f)
        for row in rd:
            if not row:
                continue
            a = row[0].strip()
            b = row[1].strip() if len(row) > 1 else ""
            sample.add(a)
            if b:
                truth[a].add(b)

    pred = defaultdict(set)
    with open(pred_path, newline="", encoding="utf-8") as f:
        for row in csv.reader(f):
            if len(row) >= 2 and row[0].strip() and row[1].strip():
                pred[row[0].strip()].add(row[1].strip())

    ntrue = sum(len(v) for v in truth.values())
    tp = fp = 0
    for a in sample:
        p, g = pred.get(a, set()), truth.get(a, set())
        tp += len(p & g)
        fp += len(p - g)
    prec = tp / (tp + fp) if tp + fp else 0.0
    rec = tp / ntrue if ntrue else 0.0
    f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0

    tot = sum(len(v) for v in pred.values())
    print("evaluated on the %d A records in the key" % len(sample))
    print("  true pairs in key : %d" % ntrue)
    print("  predicted (sample): %d   tp=%d  fp=%d  fn=%d"
          % (tp + fp, tp, fp, ntrue - tp))
    print("  precision         : %.4f" % prec)
    print("  recall            : %.4f" % rec)
    print("  F1                : %.4f" % f1)
    print("  predicted (all A) : %d" % tot)
    return f1


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
