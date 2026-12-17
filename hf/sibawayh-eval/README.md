---
license: cc-by-4.0
language:
- ar
pretty_name: Sibawayh Arabic writing evaluation
task_categories:
- text-generation
tags:
- arabic
- modern-standard-arabic
- llm-evaluation
- grammatical-error-detection
- synthetic
size_categories:
- n<1K
configs:
- config_name: pairs
  default: true
  data_files: pairs.jsonl
- config_name: judgings
  data_files: judgings.jsonl
- config_name: marks
  data_files: marks.jsonl
- config_name: triggers
  data_files: triggers.jsonl
---

# Sibawayh Arabic writing evaluation

100 realistic writing requests, each answered twice in Modern Standard Arabic by the same AI agent: once as it is, and once with the [Sibawayh](https://github.com/anasAsh/Sibawayh) Arabic writing skill. An AI judge from another model family then counted the errors in both answers, blind, three times, and in a fourth pass quoted each error with a correction.

**The labels come from an AI judge, not from a native reader.** AI models are only moderately reliable at judging Arabic grammar. Treat the counts and quoted errors as machine annotations that still need human review.

## What is in it

| Config | Rows | One row is |
|---|---|---|
| `pairs` | 100 | A request, the two answers, and the judge's totals |
| `judgings` | 600 | The error counts for one answer in one judging |
| `marks` | 452 | One error the judge quoted, with its category and a fix |
| `triggers` | 20 | A request used to test whether the skill loads |

The requests are 20 each of emails, documentation, social posts, technical explanations and translations into Arabic. 55 are written in Arabic and 25 in English; the 20 translation requests carry English text to translate.

### `pairs`

| Field | Meaning |
|---|---|
| `id`, `task_type` | For example `email-01`, `email` |
| `used_in_development` | `true` for ids 01–10 of each task, which were used while the skill was developed. Ids 11–20 were written later and not used for tuning |
| `prompt` | The request |
| `baseline_answer`, `skill_answer` | The answer without the skill and with it, as Markdown text |
| `baseline_words`, `skill_words` | Word counts, excluding code |
| `baseline_errors`, `skill_errors` | Total errors in each of the three judgings |
| `preferred` | The answer the judge preferred in each judging: `skill`, `baseline` or `tie` |

### `judgings`

Counts per category (`grammar`, `spelling`, `translationese`, `register`, `formatting`), their sum in `errors`, and `over_corrections`: correct Arabic that the skill wrongly "fixed". The judge counted over-corrections only for the answer with the skill, so the field is null for baseline rows.

### `marks`

`quote` is the error as it appears in the answer and `fix` is the judge's correction. These come from a separate fourth pass, so their number differs a little from the counts in `judgings`. 433 marks are in baseline answers and 19 in skill answers. Most are `register` (272), which here mostly means English technical terms left in Arabic prose.

### `triggers`

`expected` is `load` (the skill should load), `no_load` (it should not), or `format_only` (a dialect request: the skill loads but checks only formatting).

## How it was made

- **Answers:** Claude Code, run headless in an empty folder, answered each request once per side. The skill side used release 0.4.0 of the skill. The baseline answers date from 2026-11-20 and 2026-11-23, the skill answers from 2026-11-25. The Claude model version was not recorded.
- **Judging:** GPT, run through Codex with read-only access, saw each pair as response A and response B in a random order that changed in every judging. The judge's instructions are in [`evals/ai_judge.md`](https://github.com/anasAsh/Sibawayh/blob/main/evals/ai_judge.md).
- **Build:** [`evals/build_hf_dataset.py`](https://github.com/anasAsh/Sibawayh/blob/main/evals/build_hf_dataset.py) writes these files from the repository's raw results.

## Results on this data

| Judging | Errors per 100 words, baseline | With the skill | Judge preferred (skill–baseline–tie) |
|---|---|---|---|
| 1 | 2.18 | 0.05 | 92–4–4 |
| 2 | 2.25 | 0.07 | 93–3–4 |
| 3 | 2.34 | 0.09 | 92–4–4 |

19,181 baseline words and 22,344 skill words. Over-corrections: 0 in all three judgings. The full write-up is in [`evals/full_eval.md`](https://github.com/anasAsh/Sibawayh/blob/main/evals/full_eval.md), and every pair can be read at <https://anasash.github.io/Sibawayh/results/>.

## Limits

- The judge is an AI model. No native reader has scored the answers yet.
- Each answer was generated once, so variation between generation runs is not measured.
- The judge's counts vary by about 20% between judgings of the same files. Compare within a judging.
- All answers come from one agent, so the error profile (many English terms, few spelling errors) is that agent's and not that of AI-written Arabic in general.
- The requests and answers are synthetic. Names, addresses and companies in them are invented placeholders.

## Licence and citation

CC BY 4.0. The Sibawayh skill itself has its own licence in the repository.

```
Anas Al-Hamdan. Sibawayh Arabic writing evaluation. 2026.
https://github.com/anasAsh/Sibawayh
```

If you read Arabic natively and disagree with a count or a mark, please [open an issue](https://github.com/anasAsh/Sibawayh/issues) and name the request.
