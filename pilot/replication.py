"""Cross-run replication: do independent runs of the same configurations agree?

The primary set is fixed by the rule written before the final data were seen (first complete file
per configuration, one GPU type). Each replica is another account's or job's complete files for
some of the same configurations. Nothing is pooled: every replica is compared to the primary on
its own, and the five rule verdicts are recomputed from each run set alone.

    python -m pilot.replication results/final_NVIDIA-H100-80GB-HBM3 \
        --replica "Arihanth H100=<dir>" --replica "Arihanth A100-80GB=<dir>" --out results/replication

Outputs <out>/replication.md, replication.json, replication_latency.{pdf,png},
replication_accuracy.{pdf,png}. A replica whose name contains "A100" is a cross-hardware check:
its latencies are expected to differ, so it is reported in a separate panel and table.
"""

import argparse
import json
import math
import os
import statistics
from typing import Any, Dict, List, Tuple

from pilot.analyze import load, mcnemar_exact, rules

Key = Tuple[str, str, str, int, int, str]


def expected() -> Dict[Key, int]:
    """Every configuration the campaign defines, with its problem count."""
    exp: Dict[Key, int] = {}
    seven = (("seq", "on"), ("par", "on"), ("l3a", "on"), ("l3", "on"), ("single", "on"), ("seq", "off"), ("par", "off"))
    six = (("seq", "on"), ("par", "on"), ("l3a", "on"), ("l3", "on"), ("seq", "off"), ("par", "off"))
    for s in (0, 1, 2):
        for t in ("gsm8k", "quality"):
            for m, a in seven:
                exp[(t, m, a, 1, s, "")] = 100
    for t in ("gsm8k", "quality"):
        exp[(t, "seq", "on", 1, 0, "repeat")] = 100
    for c in (4, 16, 32):
        for t, n in (("gsm8k", 300), ("quality", 265)):
            for m, a in six:
                exp[(t, m, a, c, 0, "")] = n
    for m, a in seven:
        exp[("scd", m, a, 1, 0, "")] = 100
    for m, a in (("seq", "on"), ("par", "on"), ("l3", "on"), ("par", "off")):
        exp[("scd", m, a, 16, 0, "")] = 300
    return exp


def complete(d: str) -> Dict[Key, List[Dict[str, Any]]]:
    """Only configurations with exactly the expected number of distinct problems."""
    exp = expected()
    out = {}
    for k, recs in load(d).items():
        if k in exp and len(recs) == exp[k] and len({r["id"] for r in recs}) == len(recs):
            out[k] = recs
    return out


def name(k: Key) -> str:
    t, m, a, c, s, tag = k
    return f"{t} {m} apc={a} C={c} s{s}{' repeat' if tag else ''}"


def compare(primary, replica) -> List[Dict[str, Any]]:
    """Per configuration present in both: latency ratio, accuracy difference, answer agreement."""
    rows = []
    for k in sorted(set(primary) & set(replica)):
        P = {r["id"]: r for r in primary[k]}
        R = {r["id"]: r for r in replica[k]}
        ids = sorted(set(P) & set(R))
        tp = statistics.median(P[i]["T"] for i in ids)
        tr = statistics.median(R[i]["T"] for i in ids)
        better = sum(R[i]["correct"] and not P[i]["correct"] for i in ids)
        worse = sum(P[i]["correct"] and not R[i]["correct"] for i in ids)
        agree = sum(P[i]["final"] == R[i]["final"] for i in ids)
        rows.append({"config": name(k), "key": list(k), "n": len(ids), "T_primary": tp, "T_replica": tr,
                     "T_ratio": tr / tp, "acc_primary": sum(P[i]["correct"] for i in ids) / len(ids),
                     "acc_replica": sum(R[i]["correct"] for i in ids) / len(ids),
                     "acc_diff_pp": 100 * (better - worse) / len(ids), "better": better, "worse": worse,
                     "p": mcnemar_exact(better, worse), "answer_agreement": agree / len(ids)})
    return rows


def summarize(rows) -> Dict[str, Any]:
    if not rows:
        return {}
    dev = sorted(abs(r["T_ratio"] - 1) for r in rows)
    acc = [r["acc_diff_pp"] for r in rows]
    m = len(rows)
    return {"configs": m, "T_ratio_median": statistics.median(r["T_ratio"] for r in rows),
            "abs_dev_median_pct": 100 * statistics.median(dev), "abs_dev_max_pct": 100 * dev[-1],
            "within_5pct": sum(d <= 0.05 for d in dev), "within_10pct": sum(d <= 0.10 for d in dev),
            "acc_diff_mean_pp": statistics.mean(acc), "acc_diff_sd_pp": statistics.pstdev(acc),
            "acc_abs_over_2pp": sum(abs(a) > 2 for a in acc),
            "acc_sig_unadjusted": sum(r["p"] < 0.05 for r in rows),
            "acc_sig_bonferroni": sum(r["p"] < 0.05 / m for r in rows),
            "answer_agreement_median": statistics.median(r["answer_agreement"] for r in rows)}


RULE_ROWS = [  # (label, extractor over the analyze.rules numbers dict, format)
    ("Rule 1: GSM8K L1 speedup, C=1", lambda n: n["rule1"]["gsm8k"], "x"),
    ("Rule 1: QuALITY L1 speedup, C=1", lambda n: n["rule1"]["quality"], "x"),
    ("Rule 2: GSM8K L1 speedup, C=32", lambda n: n["rule2"]["gsm8k"]["speedup_c32"], "x"),
    ("Rule 2: QuALITY L1 speedup, C=32", lambda n: n["rule2"]["quality"]["speedup_c32"], "x"),
    ("Rule 3: QuALITY caching loss, C=1 (s)", lambda n: n["rule3"]["quality_c1"], "s"),
    ("Rule 3: QuALITY caching loss, C=16 (s)", lambda n: n["rule3"]["quality_c16"], "s"),
    ("Rule 3: GSM8K caching loss, C=1 (% of T)", lambda n: [n["rule3"]["gsm8k_share_pct"]], "%"),
    ("Rule 4: QuALITY L3 prefill cut, C=16 (%)", lambda n: [n["rule4"]["prefill_cut_pct"]], "%"),
    ("Rule 4: QuALITY L3/L1+L2 time ratio, C=16", lambda n: n["rule4"]["T_ratio"], "x"),
]


def rule_numbers(runs) -> Tuple[Dict[str, Any], List[str]]:
    numbers: Dict[str, Any] = {}
    lines = rules(runs, numbers)
    return numbers, lines


def fmt_val(v) -> str:
    if not v or v[0] is None or (isinstance(v[0], float) and math.isnan(v[0])):
        return "n/a"
    if len(v) == 3:
        return f"{v[0]:.2f} [{v[1]:.2f}, {v[2]:.2f}]"
    return f"{v[0]:.1f}"


def verdict_lines(lines: List[str]) -> Dict[str, str]:
    """Map 'rule quantity' -> verdict from analyze.rules' markdown rows."""
    out = {}
    for ln in lines:
        cells = [c.strip() for c in ln.strip("|").split("|")]
        if len(cells) == 5 and cells[0].isdigit():
            out[f"{cells[0]} {cells[1]}"] = cells[4]
    return out


def figures(results, out_dir):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.grid": True, "grid.color": "#e6e6e6", "legend.frameon": False,
                         "pdf.fonttype": 42, "savefig.dpi": 200})
    colors = ["#257de0", "#f47230", "#00b894"]  # first three slots: validated for all-pairs use
    markers = ["o", "s", "^"]
    groups = [("Same GPU type (H100 80 GB)", [r for r in results if "A100" not in r["replica"]]),
              ("Different GPU type (A100), cross-hardware", [r for r in results if "A100" in r["replica"]])]
    groups = [g for g in groups if g[1]]
    fig, axes = plt.subplots(1, len(groups), figsize=(3.6 * len(groups), 3.1), squeeze=False)
    axes = axes[0]
    for ax, (title, group) in zip(axes, groups):
        lo, hi = 1.0, 60.0
        ax.fill_between([lo, hi], [lo * 0.9, hi * 0.9], [lo * 1.1, hi * 1.1], color="#efefef", zorder=0)
        ax.plot([lo, hi], [lo, hi], color="#191919", linewidth=0.8)
        for i, r in enumerate(group):
            xs = [c["T_primary"] for c in r["rows"]]
            ys = [c["T_replica"] for c in r["rows"]]
            ax.scatter(xs, ys, s=18, color=colors[i % 3], marker=markers[i % 3], edgecolor="white",
                       linewidth=0.6, label=f"{r['replica']} ({len(xs)} configs)", zorder=3)
        ax.set_xscale("log"); ax.set_yscale("log")
        ax.set_xlim(lo, hi); ax.set_ylim(lo, hi)
        ax.set_xlabel("Median T, primary run (s)")
        ax.set_ylabel("Median T, replica (s)")
        ax.set_title(title, loc="left", fontsize=9)
        ax.legend(loc="upper left", fontsize=7.5)
    axes[0].annotate("±10% band", (20, 20 * 0.86), fontsize=7.5, color="#666666", ha="center")
    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(out_dir, f"replication_latency.{ext}"))
    plt.close(fig)

    h100 = [r for r in results if "A100" not in r["replica"]]
    fig, ax = plt.subplots(figsize=(7, 2.4))
    for i, r in enumerate(h100):
        d = [c["acc_diff_pp"] for c in r["rows"]]
        y = [i + (j % 7 - 3) * 0.05 for j in range(len(d))]
        ax.scatter(d, y, s=14, color=colors[i % 3], marker=markers[i % 3], edgecolor="white", linewidth=0.5)
    ax.axvspan(-2, 2, color="#efefef", zorder=0)
    ax.axvline(0, color="#191919", linewidth=0.8)
    ax.set_yticks(range(len(h100)))
    ax.set_yticklabels([r["replica"] for r in h100])
    ax.set_ylim(-0.6, len(h100) - 0.4)
    ax.set_xlabel("Accuracy, replica minus primary, same configuration (pp); shaded: ±2 pp")
    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(out_dir, f"replication_accuracy.{ext}"))
    plt.close(fig)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("primary")
    ap.add_argument("--replica", action="append", default=[], help='"Label=dir"; repeatable')
    ap.add_argument("--out", default="results/replication")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    primary = complete(a.primary)
    sets = [("Primary", primary)] + [(lab, complete(d)) for lab, d in (x.split("=", 1) for x in a.replica)]

    results, rule_cols = [], []
    for label, runs in sets:
        nums, lines = rule_numbers(runs)
        rule_cols.append((label, len([k for k in runs if k[0] != "scd"]), nums, verdict_lines(lines)))
        if label != "Primary":
            rows = compare(primary, runs)
            results.append({"replica": label, "rows": rows, "summary": summarize(rows)})

    md = ["# Cross-run replication", "",
          f"Primary: `{a.primary}` ({len([k for k in primary if k[0] != 'scd'])} preregistered + "
          f"{len([k for k in primary if k[0] == 'scd'])} supply-chain configurations, complete files only).",
          "Each replica is compared with the primary on the configurations both ran (same problems, "
          "same seeds); nothing is pooled.", "", "## Agreement per configuration", "",
          "| Replica | Configs | Median T ratio | Median abs. latency deviation | Max | Within 10% | "
          "Mean acc. diff (pp) +- SD | abs diff > 2 pp | McNemar p<0.05 (raw / Bonferroni) | Answer agreement |",
          "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for r in results:
        s = r["summary"]
        if not s:
            continue
        md.append(f"| {r['replica']} | {s['configs']} | {s['T_ratio_median']:.3f} | {s['abs_dev_median_pct']:.1f}% | "
                  f"{s['abs_dev_max_pct']:.1f}% | {s['within_10pct']}/{s['configs']} | "
                  f"{s['acc_diff_mean_pp']:+.2f} +- {s['acc_diff_sd_pp']:.2f} | {s['acc_abs_over_2pp']}/{s['configs']} | "
                  f"{s['acc_sig_unadjusted']} / {s['acc_sig_bonferroni']} | {100 * s['answer_agreement_median']:.0f}% |")
    md += ["", "## Rule quantities recomputed from each run set alone", "",
           "| Quantity | " + " | ".join(f"{lab} ({n} configs)" for lab, n, _, _ in rule_cols) + " |",
           "|---|" + "---|" * len(rule_cols)]
    for label, f, _ in RULE_ROWS:
        cells = []
        for _, _, nums, _ in rule_cols:
            try:
                cells.append(fmt_val(f(nums)))
            except (KeyError, TypeError, IndexError):
                cells.append("n/a")
        md.append(f"| {label} | " + " | ".join(cells) + " |")
    keys = [k for k in rule_cols[0][3]]
    md += ["", "## Verdicts", "", "| Rule row | " + " | ".join(lab for lab, *_ in rule_cols) + " |",
           "|---|" + "---|" * len(rule_cols)]
    for k in keys:
        md.append(f"| {k} | " + " | ".join(v.get(k, "n/a") for *_, v in rule_cols) + " |")
    md += ["", "A verdict computed from a replica that lacks some configurations or seeds uses only what "
               "that replica ran; `n/a` means it did not run the configurations the rule needs.", "",
           "## Largest latency deviations (same GPU type)", "",
           "| Replica | Configuration | Primary T (s) | Replica T (s) | Ratio | Acc. diff (pp) |", "|---|---|---:|---:|---:|---:|"]
    for r in results:
        if "A100" in r["replica"]:
            continue
        for c in sorted(r["rows"], key=lambda c: -abs(c["T_ratio"] - 1))[:5]:
            md.append(f"| {r['replica']} | {c['config']} | {c['T_primary']:.2f} | {c['T_replica']:.2f} | "
                      f"{c['T_ratio']:.3f} | {c['acc_diff_pp']:+.1f} |")
    with open(os.path.join(a.out, "replication.md"), "w") as fh:
        fh.write("\n".join(md) + "\n")
    with open(os.path.join(a.out, "replication.json"), "w") as fh:
        json.dump({"results": results,
                   "rules": {lab: {"configs": n, "numbers": nums} for lab, n, nums, _ in rule_cols}},
                  fh, indent=1, default=str)
    figures(results, a.out)
    print("\n".join(md))


if __name__ == "__main__":
    main()
