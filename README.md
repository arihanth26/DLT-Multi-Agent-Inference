# DLT Multi-Agent Inference

Multi-agent LLM workflows make many model calls per task, and research code usually issues
them one at a time and re-reads the same context on every call. This project measures, on one
GPU serving an open-weight model, how much three standard serving levers cut the end-to-end
latency of a real multi-agent workflow, how that changes under load, and whether answer
quality holds:

- **L1, parallel dispatch:** send the independent calls of a debate round concurrently.
- **L2, prefix caching:** vLLM automatic prefix caching reuses KV for shared prompt prefixes.
- **L3, shared-prefix prefill:** a 1-token warm-up of the shared prompt, and (full L3) one
  shared round-2 transcript for all agents instead of a different prompt per agent.

**Workload:** Du et al. (2023) multi-agent debate, 3 agents x 2 rounds + majority vote, with
the released prompts and problem order (GSM8K) and a documented adaptation for long-context
multiple choice (QuALITY). **BASE** = sequential dispatch with prefix caching **on**.
**Model and server:** Llama-3.1-8B-Instruct, bf16, snapshot `0e9e39f249a16976918f6564b8830bc894c89659`,
vLLM 0.31.0, one NVIDIA H100 80 GB (Georgia Tech PACE-ICE).
**Extension (exploratory):** a supply-chain disruption workflow that combines Du et al.'s
parallel debate with an AutoGen-style serial coordinator (`data/supply_chain/`, `pilot/supply_chain.py`).

Course project, CSE 8803 Deep Learning for Text Data, Georgia Tech, Fall 2026
(Tanishk Deo, Arihanth Jayavijayan, Malhar Jadhav). The five preregistered decision rules
are listed in the report (Table 1); deviations are listed at the end of this file.

**Video presentation:** https://mediaspace.gatech.edu/media/t/1_dfhaq7vl

## Headline result

At one debate in flight (C=1), parallel dispatch (L1) cuts median end-to-end latency
from BASE by **2.32x on GSM8K [95% CI 2.19, 2.48] and 2.24x on QuALITY [2.15, 2.37]**
(paired bootstrap over problems, 100 problems x seeds 0-2, one H100 80 GB), with no accuracy
regression under the preregistered guardrail. Reproduce it with the commands under
[Reproduce the results](#reproduce-the-results); the number is rule 1 in `results/final_report.md`.

## Repository layout

```
models/
  model_config.py            Model registry (Llama-3.1-8B, max_model_len 32768, gpu fraction 0.90)
  serve_vllm.py              Builds the vLLM server command (--prefix-caching / --no-prefix-caching)
  client.py                  Async OpenAI-compatible client with per-call timing and token counts
data/
  gsm8k/                     GSM8K answer parsing for scoring
  supply_chain/generate.py   Seeded supply-chain scenarios + exact cost solver (gold answers)
pilot/
  debate.py                  Debate harness: modes seq, par, l3a, l3, single; closed-loop load --conc
  supply_chain.py            Supply-chain workflow (3 stages, 9 calls per task), same modes
  analyze.py                 Final analysis: five decision rules, guardrail, H2, factorial, extension
  input_audit.py             Checks what each configuration sends (L3a inputs unchanged; what L3 changes)
  figures.py                 Report figures (PDF/PNG) and a CSV of every plotted number
  replication.py             Compares an independent rerun with the primary results
  report_numbers.py          Table 2 (mean +- SD over seeds), Table 3, error analysis, examples
  summarize.py               Pilot summary (Nov 6 results)
slurm/
  campaign.sbatch            Runs every final configuration in priority order; resumable
  smoke.sbatch               15-minute end-to-end check on one GPU
  pilot.sbatch               The Nov 6 pilot grid
tests/                       Unit tests, no GPU or network needed (26 tests)
results/
  pilot/                     Pilot results (exploratory)
  final_<GPU model>/         Final results, one JSONL file per configuration (download, see below)
  final_report.md            Rule verdicts, guardrail, H2, factorial, supply chain (pilot.analyze)
  final_numbers.json         The same numbers in machine-readable form
  input_audit.md             Input audit (pilot.input_audit)
  report_numbers.md          Tables 2-3, error analysis, examples, other quoted numbers (pilot.report_numbers)
  figures/                   Report figures and figures_data.csv (pilot.figures)
  replication/               Independent H100 rerun vs primary (pilot.replication)
```

## Setup

Python 3.10+, a CUDA GPU with 80 GB for the server, and a Hugging Face account with access to
`meta-llama/Llama-3.1-8B-Instruct` (gated; request it on the model page).

```bash
unzip dlt_code_submission.zip && cd DLT-Multi-Agent-Inference
# (or: git clone -b pilot-initial-results https://github.com/arihanth26/DLT-Multi-Agent-Inference.git)
python -m venv .venv && source .venv/bin/activate
pip install -U pip
pip install -r requirements.txt -r requirements-serving.txt   # vLLM 0.31.0 and client deps
python -m pytest -q                                           # 26 passed, no GPU needed

hf auth login
HF_HUB_DISABLE_XET=1 hf download meta-llama/Llama-3.1-8B-Instruct \
    --revision 0e9e39f249a16976918f6564b8830bc894c89659 --exclude "original/*"
# Pin "main" to that snapshot so the server, which loads "main", always gets the same weights:
M=${HF_HOME:-~/.cache/huggingface}/hub/models--meta-llama--Llama-3.1-8B-Instruct
mkdir -p $M/refs && echo -n 0e9e39f249a16976918f6564b8830bc894c89659 > $M/refs/main

# Datasets (GSM8K test; QuALITY validation and train) download from the Hugging Face Hub on
# first use; cache them once if the GPU jobs run offline:
python -c "from datasets import load_dataset as L; L('openai/gsm8k','main',split='test'); L('emozilla/quality',split='validation'); L('emozilla/quality',split='train')"
```

The supply-chain scenarios need no download: `python -m data.supply_chain.generate --n 300 --seed 0`
regenerates them exactly (gold letters A/B/C/D = 79/81/66/74).

## Reproduce the results

**On a Slurm cluster (as we ran it, on Georgia Tech PACE-ICE).** From the repository root, with the venv
active:

```bash
export VENV=$PWD/.venv HF_HOME=${HF_HOME:-$HOME/.cache/huggingface}   # or DLT=<folder with dlt-venv/ and hf/>
sbatch slurm/smoke.sbatch                        # optional, ~15 min end-to-end check
sbatch --cpus-per-task=4 --mem=48G slurm/campaign.sbatch   # as run; resubmit until the log ends "0 run"
python -m pilot.analyze results/final_NVIDIA-H100-80GB-HBM3 --json results/final_numbers.json \
    > results/final_report.md                   # all five rule verdicts; rule 1 = headline
python -m pilot.input_audit results/final_NVIDIA-H100-80GB-HBM3 \
    --tokenizer meta-llama/Llama-3.1-8B-Instruct > results/input_audit.md   # CPU only
python -m pilot.figures results/final_NVIDIA-H100-80GB-HBM3 --out results/figures
python -m pilot.report_numbers results/final_NVIDIA-H100-80GB-HBM3 \
    > results/report_numbers.md                 # Tables 2-3, error analysis, examples, other quoted numbers
```

`campaign.sbatch` runs, in order: the C=1 headline (2 tasks x 7 configurations x 100
problems x seeds 0-2, prompts and responses recorded), a BASE-vs-BASE noise floor, the load
sweep (C = 16, 32, 4; 6 configurations; 300 GSM8K and 265 QuALITY problems), then the
supply-chain extension. A complete configuration file is skipped and a partial one is rerun,
so resubmitting continues where a job stopped; several jobs of one account split the work.
`ONLY=c1|noise|load|scd` restricts a job to one phase. Results land in
`results/final_<GPU model>/`, so runs on different GPU types never mix.

`slurm/campaign.sbatch` has ICE-specific lines (`-q coc-ice`, `--gres=gpu:h100:1`, `--exclude=...`); change
them for another cluster. On ICE, the home directory has a 30 GB quota: put the venv, `PIP_CACHE_DIR` and
`HF_HOME` on scratch (`pace-quota` shows the path). Access to the gated Llama model can take a few hours to
be approved. Jobs run with `HF_HUB_OFFLINE=1`, so cache the model and datasets on the login node first.
The full campaign takes about 11 H100-hours of measured debate time.

A rerun reproduces the rule verdicts and the latencies within run-to-run variation (an independent rerun
on other H100 nodes matched per-configuration median latencies with a median absolute difference of 2.5%;
`results/replication/`), but not bit-identical timings or answers: batched inference is not exactly
repeatable. The raw traces linked below reproduce every reported number exactly.

**On any machine with a GPU (no Slurm).** Start the server, then run single configurations:

```bash
VLLM_SERVER_DEV_MODE=1 $(python -m models.serve_vllm --model llama-3.1-8b --prefix-caching --dry-run) &
until curl -sf localhost:8000/health; do sleep 5; done
python -m pilot.debate --task gsm8k --mode seq --apc on --n 100 --conc 1 --seed 0 --out results/final_X/gsm8k_seq_apcon_C1_s0.jsonl
python -m pilot.debate --task gsm8k --mode par --apc on --n 100 --conc 1 --seed 0 --out results/final_X/gsm8k_par_apcon_C1_s0.jsonl
python -m pilot.analyze results/final_X
```

`VLLM_SERVER_DEV_MODE=1` exposes `/reset_prefix_cache`, which the harness calls before each
configuration. For caching-off configurations, restart the server with `--no-prefix-caching`
and pass `--apc off`. File names follow `<task>_<mode>_apc<on|off>_C<conc>_s<seed>.jsonl`.

## Final results in this repository

- `results/final_report.md`: all five rule verdicts with paired 95% bootstrap CIs, the guardrail,
  H2, the factorial and the supply-chain table (generated by `pilot.analyze`).
- `results/final_numbers.json`: the same numbers in machine-readable form.
- `results/input_audit.md`: what each configuration sends to the model (L3a inputs unchanged).
- `results/report_numbers.md`: Table 2 (mean +- SD over seeds), Table 3, the error analysis, the two
  qualitative examples, and every other number quoted in the report (generated by `pilot.report_numbers`).
- `results/figures/`: the report figures (PDF/PNG) and `figures_data.csv` with every plotted number.

The raw per-debate traces behind these files (91 JSONL files, about 420 MB, one H100 80 GB) are
too large for the code zip. Download them from [dlt_final_raw_results_h100.tgz](https://gtvault-my.sharepoint.com/:u:/g/personal/tdeo7_gatech_edu/IQAF6qsaXjl8QbUZqbZ_tfFwAW60W2PIGOlKO4ovKq-LbM4?e=CTQ2eX) (Georgia Tech login; 104 MB, sha256 73a0d3cbee4a135dd8b8ca185c79dbc740ba43e10c3ef7d6ffc508f2aea0d5b9) and unpack them so that the
files sit in `results/final_NVIDIA-H100-80GB-HBM3/`; then
`python -m pilot.analyze results/final_NVIDIA-H100-80GB-HBM3` reproduces the report without a GPU.

## Output format

One JSON line per task: `task, mode, id, T` (end-to-end seconds, clock stopped after the vote),
`cp` (critical path: sum over rounds of the slowest call), `final, gold, correct, preds`,
`apc, conc, seed, model`, and `calls`: per call its kind, agent, round, latency, prompt tokens,
cached tokens and output tokens. With `--record-inputs` each call also stores its messages,
response, request seed and a SHA-256 of the messages. Supply-chain records add the stage-3
time, the coordinator's chosen specialist and the stage-2 vote.

## Deviations from the proposal

These are the seven deviations listed in the report (Section 4), in the same order.

1. **Prompts aligned with the released implementation** (after the milestone, at the TA's request):
   GSM8K prompts and problem selection match Du et al. `gsm/gen_gsm.py` (commit 9846749) character
   for character (`tests/test_released_prompts.py`). QuALITY applies the same template, repeating
   the question and options but not the story in round 2. We keep our own answer parser, because
   the released evaluation script counts unparseable answers as correct.
2. **QuALITY under load uses 265 problems instead of 300**, because the dataset has 265 distinct
   stories; we take one question per story, validation stories first and then train stories.
3. **The accuracy guardrail pools seeds 0-2**, paired by problem and seed, with a BASE-vs-BASE
   repeat as a noise floor.
4. **L3 is split into L3a and full L3.** L3a is the warm-up alone (prompts unchanged, verified by
   `pilot/input_audit.py`); full L3 adds the shared round-2 transcript, which changes the round-2
   prompt. vLLM has no prefill-only request, so the warm-up generates one token; its time and
   tokens count toward L3.
5. **Completion time T stops when the majority vote is recorded.**
6. **A supply-chain workflow was added** as an exploratory extension; it is not part of any
   preregistered decision rule.
7. **The rounds sweep (R in {2,3,4}) and the reduced KV-memory sweep were not run** for lack of
   time, so H3's prediction about exhausting KV-cache memory is untested.

No preregistered threshold was changed.
