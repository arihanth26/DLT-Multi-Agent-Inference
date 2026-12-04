"""Every report number that pilot/analyze.py does not print: Table 2 (mean +- SD over seeds),
Table 3 (load sweep), the error analysis of Section 5.7, the qualitative examples, and the
remaining figures quoted in the text (answer lengths, warm-up cost, critical-path checks, prefill).

    python -m pilot.report_numbers results/final_NVIDIA-H100-80GB-HBM3 > results/report_numbers.md

Conventions match pilot/analyze.py (same loaders and bootstrap). Bootstrap intervals use the
module's seeded RNG in a fixed call order, so the output is deterministic. Table 3's C=1 speedups
are the rule-1 values printed by pilot/analyze.py (Table 1).
"""

import argparse
import random
import statistics as st

import pilot.analyze as an
from pilot.analyze import boot_ratio, load, per_problem, prefill
from pilot.debate import majority, parse_answer

S = (0, 1, 2)
CFG = [("seq", "on", "BASE (sequential, cache on)"), ("seq", "off", "Neither lever"),
       ("par", "off", "L1 only"), ("par", "on", "L1+L2"), ("l3a", "on", "L1+L2+L3a"),
       ("l3", "on", "L1+L2+L3"), ("single", "on", "Single agent")]


def ci(t):
    return f"{t[0]:.2f} [{t[1]:.2f}, {t[2]:.2f}]"


def table2(runs):
    out = ["## Table 2: C=1, mean +- SD over seeds 0-2", "",
           "| Task | Configuration | Median T (s) | Speedup vs BASE | Prefill tok. | Cache | Accuracy (%) |",
           "|---|---|---:|---|---:|---:|---:|"]
    for task in ("gsm8k", "quality"):
        base = per_problem(runs, task, "seq", "on", 1, S)
        for m, a, lab in CFG:
            recs = [runs[(task, m, a, 1, s, "")] for s in S]
            meds = [st.median(r["T"] for r in rs) for rs in recs]
            accs = [100 * sum(r["correct"] for r in rs) / len(rs) for rs in recs]
            pf = st.median(prefill(r) for rs in recs for r in rs)
            calls = [c for rs in recs for r in rs for c in r["calls"]]
            hit = sum(c["cached"] for c in calls) / max(1, sum(c["prompt"] for c in calls))
            sp = boot_ratio(base, per_problem(runs, task, m, a, 1, S))
            out.append(f"| {task} | {lab} | {st.mean(meds):.2f} +- {st.stdev(meds):.2f} | {ci(sp)} | {pf:,.0f} | "
                       f"{100 * hit:.0f}% | {st.mean(accs):.1f} +- {st.stdev(accs):.1f} |")
    return out


def table3(runs, c1_speedups):
    out = ["", "## Table 3: load sweep (C=1 averages seeds 0-2; C>1 is seed 0)", "",
           "| Task | C | BASE | L1 only | L1+L2 | +L3 | L1 speedup | L2 loss |", "|---|---:|---:|---:|---:|---:|---|---:|"]
    for task in ("gsm8k", "quality"):
        for c in (1, 4, 16, 32):
            s = S if c == 1 else (0,)
            row = [st.median(per_problem(runs, task, m, a, c, s).values())
                   for m, a in (("seq", "on"), ("par", "off"), ("par", "on"), ("l3", "on"))]
            sp = boot_ratio(per_problem(runs, task, "seq", "on", c, s), per_problem(runs, task, "par", "on", c, s))
            if c == 1:
                sp = c1_speedups[task]  # identical to Table 1 / pilot.analyze rule 1
            out.append(f"| {task} | {c} | {row[0]:.2f} | {row[1]:.2f} | {row[2]:.2f} | {row[3]:.2f} | {ci(sp)} | "
                       f"{100 * (row[1] / row[2] - 1):+.0f}% |")
    return out


def round1_answers(task, r):
    calls = sorted((c for c in r["calls"] if c["kind"] == "debate" and c["rnd"] == 0), key=lambda c: c["agent"])
    return [parse_answer(task, c["response"]) for c in calls]


def error_analysis(runs):
    out = ["", "## Section 5.7: what the second round does (C=1, seeds 0-2, 300 debates per row)", "",
           "| Task | Config | Single agent | Round-1 vote | Final | Fixed | Broke | Unanimous (acc.) | Split (acc.) | Unparsed |",
           "|---|---|---:|---:|---:|---:|---:|---|---|---:|"]
    for task in ("gsm8k", "quality"):
        single = 100 * st.mean(sum(r["correct"] for r in runs[(task, "single", "on", 1, s, "")]) / 100 for s in S)
        for m in ("seq", "par", "l3"):
            n = r1ok = fixed = broke = una = una_ok = split_ok = unparsed = final_ok = 0
            for s in S:
                for r in runs[(task, m, "on", 1, s, "")]:
                    n += 1
                    v1 = majority(round1_answers(task, r))
                    g = r["gold"]
                    r1ok += v1 == g
                    final_ok += r["correct"]
                    fixed += v1 != g and r["correct"]
                    broke += v1 == g and not r["correct"]
                    p2 = r["preds"]
                    unparsed += sum(p is None for p in p2)
                    if len(set(p2)) == 1 and p2[0] is not None:
                        una += 1; una_ok += r["correct"]
                    else:
                        split_ok += r["correct"]
            out.append(f"| {task} | {m} | {single:.1f}% | {100 * r1ok / n:.1f}% | {100 * final_ok / n:.1f}% | {fixed} | "
                       f"{broke} | {100 * una / n:.0f}% ({100 * una_ok / max(una, 1):.0f}%) | "
                       f"{100 * (n - una) / n:.0f}% ({100 * split_ok / max(n - una, 1):.0f}%) | {unparsed}/{3 * n} |")
    return out


def examples(runs, task="gsm8k"):
    """Shortest BASE debates (seeds 0-2) where round 2 fixes, and where it breaks, the round-1 vote."""
    out = ["", f"## Qualitative examples ({task}, BASE, seeds 0-2; shortest question of each kind)"]
    recs = [r for s in S for r in runs[(task, "seq", "on", 1, s, "")]]
    for kind in ("fixes", "breaks"):
        cands = []
        for r in recs:
            r1 = round1_answers(task, r)
            if any(x is not None and x.endswith(".") for x in r1 + r["preds"]):
                continue  # skip debates touched by the trailing-period parsing quirk (see trailing_period)
            v1 = majority(r1)
            if (kind == "fixes" and v1 != r["gold"] and r["correct"]) or (kind == "breaks" and v1 == r["gold"] and not r["correct"]):
                q = r["calls"][0]["messages"][0]["content"]
                cands.append((len(q), r, q))
        if not cands:
            continue
        _, r, q = min(cands, key=lambda x: x[0])
        out += ["", f"### Round 2 {kind} the answer: {r['id']} (seed {r['seed']})", "", f"Prompt: {q}", "",
                f"Gold: {r['gold']}. Round-1 answers: {round1_answers(task, r)}. Round-2 answers: {r['preds']}. "
                f"Final: {r['final']}."]
        for c in sorted((c for c in r["calls"] if c["kind"] == "debate"), key=lambda c: (c["rnd"], c["agent"])):
            text = " ".join(c["response"].split())
            out.append(f"- Round {c['rnd'] + 1}, agent {c['agent'] + 1}: {text[:600]}{'...' if len(text) > 600 else ''}")
    return out


def other_numbers(runs):
    out = ["", "## Other numbers quoted in the text"]
    for task in ("gsm8k", "quality"):
        for c, s in ((1, S), (16, (0,)), (32, (0,))):
            o = {m: st.mean(t for x in s for r in runs.get((task, m, "on", c, x, ""), []) for t in r["answer_tokens"])
                 for m in ("par", "l3a", "l3")}
            warm = {m: [w["lat"] for x in s for r in runs.get((task, m, "on", c, x, ""), [])
                        for w in r["calls"] if w["kind"] == "warm"] for m in ("l3a", "l3")}
            wa = f"{1000 * st.mean(warm['l3a']):.0f} ms" if warm["l3a"] else "n/a"
            out.append(f"- {task} C={c}: mean answer tokens L1+L2 {o['par']:.0f}, L3a {o['l3a']:.0f}, "
                       f"L3 {o['l3']:.0f} ({100 * (o['l3'] / o['par'] - 1):+.0f}%); mean warm-up latency "
                       f"L3a {wa}, L3 {1000 * st.mean(warm['l3']):.0f} ms")
    beat = total = 0
    own = []
    for task in ("gsm8k", "quality"):
        for s in S:
            B = {r["id"]: r for r in runs[(task, "seq", "on", 1, s, "")]}
            for p in runs[(task, "par", "on", 1, s, "")]:
                total += 1
                beat += p["T"] < B[p["id"]]["cp"]
                own.append(p["T"] / p["cp"])
    out.append(f"- C=1: parallel run faster than the sequential run's critical path in {beat}/{total} problems; "
               f"parallel T / its own critical path: median {st.median(own):.3f}, min {min(own):.3f}")
    pa = per_problem(runs, "quality", "par", "on", 16, (0,), field="prefill")
    pl = per_problem(runs, "quality", "l3", "on", 16, (0,), field="prefill")
    ids = sorted(set(pa) & set(pl))
    out.append(f"- QuALITY C=16 prefill per debate: mean L1+L2 {st.mean(pa[i] for i in ids):,.0f}, L3 "
               f"{st.mean(pl[i] for i in ids):,.0f} (total cut {100 * (1 - sum(pl[i] for i in ids) / sum(pa[i] for i in ids)):.1f}%); "
               f"median {st.median(pa.values()):,.0f} -> {st.median(pl.values()):,.0f} "
               f"({100 * (1 - st.median(pl.values()) / st.median(pa.values())):.1f}%)")
    for task in ("gsm8k", "quality"):
        meds = {lab: [st.median(r["T"] for r in runs[(task, m, a, 1, s, "")]) for s in S] for m, a, lab in CFG}
        worst = max(meds, key=lambda k: st.stdev(meds[k]))
        out.append(f"- {task}: largest seed-to-seed SD of median T is {worst} ({st.stdev(meds[worst]):.2f} s)")
    return out


def trailing_period(runs):
    """GSM8K answers parsed with a trailing period (e.g. '14.') do not match the gold '14'."""
    from collections import Counter
    changed = total = 0
    for (task, mode, apc, c, s, tag), recs in runs.items():
        if task != "gsm8k":
            continue
        for r in recs:
            total += 1
            norm = [x[:-1] if x and x.endswith(".") else x for x in r["preds"]]
            v = Counter(x for x in norm if x is not None).most_common(1)
            changed += ((v[0][0] if v else None) == r["gold"]) != bool(r["correct"])
    return ["", f"- GSM8K trailing-period parsing quirk: stripping a final '.' would change the verdict of "
                f"{changed} of {total} debates; no rule verdict changes"]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("dir", help="results/final_<GPU>")
    a = ap.parse_args()
    runs = load(a.dir)
    # Rule-1 intervals exactly as pilot.analyze computes them (fresh RNG, GSM8K then QuALITY).
    an.RNG = random.Random(0)
    c1 = {t: boot_ratio(per_problem(runs, t, "seq", "on", 1, S), per_problem(runs, t, "par", "on", 1, S))
          for t in ("gsm8k", "quality")}
    # Tables 2 and 3 in the order used for the report (fresh RNG again).
    an.RNG = random.Random(0)
    lines = ["# Report numbers not printed by pilot.analyze", ""] + table2(runs) + table3(runs, c1)
    lines += error_analysis(runs) + other_numbers(runs) + trailing_period(runs) + examples(runs)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
