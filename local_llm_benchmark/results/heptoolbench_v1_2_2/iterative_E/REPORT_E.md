# Run E: iterative native baseline on all 30 local deployments (up to 5 answers, S2 primary)

Repeat-and-extend of A3/A6 under BRIEF_M2_extension_E. Rules: RULES_E.md with Addendum 1 (frozen, FREEZE_E.txt). Plain numbers; no claims. Responses, thinking, MG logs and dossiers are local only (raw/).

- Units: 150 (30 deployments x 5 native tasks). Answers produced: 476. Unit outcomes: {'answers_exhausted': 71, 's2_success': 69, 'infra_fail': 10}.
- Units per condition (Addendum 1: an infra_fail at answer k removes a unit only from the conditions that need answer k): D 145, S1cap3 140, S2cap3 140, S2cap5 140; C1 and C4 150.
- Conditions per unit (same conversation): D = answer 1 (docs only); S1cap3 = first S1 success within answers 1-3, else answer 3 (A3 protocol); S2cap3 = same with S2; S2cap5 = first S2 success within 1-5, else answer 5 (primary). C1 = native one-shot, C4 = structured (official), canonical v1.2.2.
- Views: tolerant (extracted artifact, primary) and official (response as saved by the canonical runner). C4 is official in both views. C1 official from the package main CSV; C1 tolerant from the package symmetric records, whose official values equal the main CSV on 150/150 units.
- Paired exclusion (Addendum 1.2): C1 and C4 are compared on the units of the E condition; each test uses the units both of its conditions have.
- Test code check: family_tests.py functions loaded without running the script; its first output line is reproduced exactly: `mean score                                    dep n=42 W+=897.0 p=3.18e-12 (41, 0, 1) | fam n=12 W+=78.0 p=0.000244 (1/4096) (12, 0, 0)`.

## 1. Passes and mean score per condition (primary: infra_fail units excluded per condition)

### tolerant (primary)

| condition | n | passes | mean score | C1 on the same units: passes, mean | C4 on the same units: passes, mean | n without 003 | passes | mean score | C1 same units | C4 same units |
|---|---:|---:|---:|---|---|---:|---:|---:|---|---|
| D | 145 | 27 | 0.544 | 11, 0.359 | 110, 0.890 | 115 | 26 | 0.561 | 6, 0.329 | 86, 0.885 |
| S1cap3 | 140 | 25 | 0.531 | 11, 0.362 | 108, 0.905 | 112 | 25 | 0.565 | 6, 0.330 | 85, 0.897 |
| S2cap3 | 140 | 26 | 0.538 | 11, 0.362 | 108, 0.905 | 112 | 26 | 0.567 | 6, 0.330 | 85, 0.897 |
| S2cap5 | 140 | 26 | 0.530 | 11, 0.362 | 108, 0.905 | 112 | 26 | 0.560 | 6, 0.330 | 85, 0.897 |
| C1 (all units) | 150 | 11 | 0.358 | | | 120 | 6 | 0.330 | | |
| C4 (all units, official) | 150 | 112 | 0.879 | | | 120 | 88 | 0.870 | | |

### official

| condition | n | passes | mean score | C1 on the same units: passes, mean | C4 on the same units: passes, mean | n without 003 | passes | mean score | C1 same units | C4 same units |
|---|---:|---:|---:|---|---|---:|---:|---:|---|---|
| D | 145 | 18 | 0.498 | 9, 0.335 | 110, 0.890 | 115 | 17 | 0.516 | 5, 0.307 | 86, 0.885 |
| S1cap3 | 140 | 16 | 0.482 | 9, 0.336 | 108, 0.905 | 112 | 16 | 0.512 | 5, 0.308 | 85, 0.897 |
| S2cap3 | 140 | 17 | 0.490 | 9, 0.336 | 108, 0.905 | 112 | 17 | 0.515 | 5, 0.308 | 85, 0.897 |
| S2cap5 | 140 | 17 | 0.482 | 9, 0.336 | 108, 0.905 | 112 | 17 | 0.508 | 5, 0.308 | 85, 0.897 |
| C1 (all units) | 150 | 9 | 0.336 | | | 120 | 5 | 0.308 | | |
| C4 (all units, official) | 150 | 112 | 0.879 | | | 120 | 88 | 0.870 | | |

## 2. Per deployment (tolerant passes / units in the condition; C1 and C4 over the deployment's 5 units, C4 official)

| # | deployment | size | family | C1 | D | S1cap3 | S2cap3 | S2cap5 | C4 | S2cap5 mean score | answers produced (001..005) | ctx_retry answers | cpu_fallback answers | infra_fail (task:answer) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | gemma3:270m | 268.10M | Gemma | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 0.075 | 5 5 5 5 5 | 5 | 0 | - |
| 2 | phi4-mini:3.8b | 3.8B | Phi | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 1/5 | 0.361 | 5 3 1 5 5 | 0 | 0 | - |
| 3 | gemma3:4b | 4.3B | Gemma | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 2/5 | 0.168 | 5 5 5 5 5 | 1 | 0 | - |
| 4 | gemma4:e2b | 5.1B | Gemma | 0/5 | 1/5 | 1/5 | 1/5 | 1/5 | 1/5 | 0.481 | 1 5 5 1 5 | 2 | 0 | - |
| 5 | qwen2.5-coder:7b | 7.6B | Qwen | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 4/5 | 0.377 | 5 5 5 1 5 | 2 | 0 | - |
| 6 | gemma4:e4b | 8.0B | Gemma | 0/5 | 1/5 | 1/5 | 1/5 | 1/5 | 2/5 | 0.459 | 1 5 5 1 5 | 2 | 0 | - |
| 7 | llama3.1:8b | 8.0B | Llama | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 3/5 | 0.470 | 2 5 5 1 3 | 0 | 0 | - |
| 8 | llama3:8b | 8.0B | Llama | 0/5 | 1/5 | 1/5 | 1/5 | 1/5 | 3/5 | 0.394 | 2 5 5 1 5 | 3 | 0 | - |
| 9 | qwen3:8b | 8.2B | Qwen | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 4/5 | 0.422 | 5 3 5 5 4 | 0 | 0 | - |
| 10 | falcon3:10b | 10.3B | Falcon | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 4/5 | 0.425 | 5 5 5 1 5 | 0 | 0 | - |
| 11 | gemma4:12b | 11.9B | Gemma | 0/5 | 1/3 | 1/2 | 1/2 | 1/2 | 4/5 | 0.738 | 0 1 2 1 0 | 0 | 0 | 001:1, 003:3, 005:1 |
| 12 | gemma3:12b | 12.2B | Gemma | 0/5 | 1/5 | 1/5 | 1/5 | 1/5 | 5/5 | 0.576 | 5 5 5 1 5 | 0 | 0 | - |
| 13 | ministral-3:14b | 13.9B | Mistral | 0/5 | 1/5 | 1/5 | 2/5 | 2/5 | 5/5 | 0.637 | 3 5 5 1 5 | 0 | 0 | - |
| 14 | phi4-reasoning:plus | 14.7B | Phi | 0/5 | 0/3 | 0/0 | 0/0 | 0/0 | 0/5 | - | 1 0 1 1 0 | 0 | 0 | 001:2, 002:1, 003:2, 004:2, 005:1 |
| 15 | phi4:14b | 14.7B | Phi | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 5/5 | 0.558 | 5 3 5 1 5 | 0 | 0 | - |
| 16 | qwen2.5-coder:14b | 14.8B | Qwen | 0/5 | 1/5 | 1/5 | 1/5 | 1/5 | 3/5 | 0.602 | 5 1 5 1 5 | 0 | 0 | - |
| 17 | qwen3:14b | 14.8B | Qwen | 0/5 | 2/5 | 2/5 | 1/5 | 1/5 | 5/5 | 0.598 | 2 1 5 1 5 | 0 | 0 | - |
| 18 | gpt-oss:20b | 20.9B | gpt-oss | 0/5 | 1/5 | 1/5 | 1/5 | 1/5 | 5/5 | 0.624 | 2 2 5 1 5 | 0 | 0 | - |
| 19 | devstral:24b | 23.6B | Mistral | 0/5 | 1/5 | 1/5 | 1/5 | 1/5 | 4/5 | 0.619 | 5 1 5 1 2 | 0 | 0 | - |
| 20 | mistral-small3.2:24b | 24.0B | Mistral | 1/5 | 1/5 | 1/5 | 1/5 | 1/5 | 5/5 | 0.577 | 5 1 5 1 5 | 0 | 0 | - |
| 21 | gemma4:26b | 25.8B | Gemma | 0/5 | 1/5 | 1/5 | 2/5 | 2/5 | 5/5 | 0.705 | 2 1 4 1 5 | 5 | 0 | - |
| 22 | qwen3.5:27b | 27.8B | Qwen | 1/5 | 2/5 | 2/5 | 2/5 | 2/5 | 5/5 | 0.758 | 1 1 5 1 1 | 0 | 0 | - |
| 23 | gemma4:31b | 31.3B | Gemma | 1/5 | 2/4 | 2/4 | 2/4 | 2/4 | 5/5 | 0.775 | 1 1 2 1 0 | 0 | 0 | 005:1 |
| 24 | granite4:32b-a9b-h | 32.2B | Granite | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 4/5 | 0.334 | 5 5 5 1 5 | 0 | 0 | - |
| 25 | qwen3.5:35b | 36.0B | Qwen | 1/5 | 1/5 | 1/5 | 2/5 | 2/5 | 3/5 | 0.697 | 3 1 5 1 2 | 0 | 0 | - |
| 26 | deepseek-r1:70b | 70.6B | DeepSeek | 0/5 | 2/5 | 2/5 | 1/5 | 1/5 | 5/5 | 0.541 | 2 5 5 1 2 | 0 | 0 | - |
| 27 | llama3.3:70b | 70.6B | Llama | 0/5 | 1/5 | 1/5 | 1/5 | 1/5 | 5/5 | 0.558 | 2 5 5 1 1 | 0 | 0 | - |
| 28 | qwen3-coder-next:Q4_K_M | 79.7B | Qwen | 1/5 | 1/5 | 1/5 | 1/5 | 1/5 | 5/5 | 0.586 | 5 3 5 1 5 | 0 | 0 | - |
| 29 | qwen3-next:80b | 79.7B | Qwen | 2/5 | 3/5 | 1/4 | 1/4 | 1/4 | 5/5 | 0.675 | 2 1 5 1 2 | 2 | 0 | 005:3 |
| 30 | gpt-oss:120b | 116.8B | gpt-oss | 4/5 | 2/5 | 2/5 | 2/5 | 2/5 | 5/5 | 0.770 | 1 2 5 1 4 | 0 | 0 | - |

## 3. Exact one-sided Wilcoxon signed-rank tests (primary)

Same code and conventions as stats/family_tests.py (midranks, zero differences dropped, exact enumeration; one-sided, alternative = first condition larger). Units = units both conditions have (Addendum 1.2). Deployment level: per-deployment mean over those units. Family level: family means of deployment values (fam()). Counts are (first larger, equal, first smaller). C4 is always official.

### tolerant (primary)

| test | metric | units | result |
|---|---|---:|---|
| D > C1 | mean score | 145 | dep n=30 W+=448.5 p=1.59e-07 (27, 0, 3) | fam n=9 W+=44.0 p=0.00391 (1/256) (8, 0, 1) |
| D > C1 | pass fraction | 145 | dep n=30 W+=137.0 p=0.000641 (16, 13, 1) | fam n=9 W+=20.0 p=0.0312 (1/32) (5, 3, 1) |
| S2cap5 > D | mean score | 140 | dep n=29 W+=115.0 p=0.757 (12, 6, 11) | fam n=9 W+=18.0 p=0.715 (183/256) (4, 0, 5) |
| S2cap5 > D | pass fraction | 140 | dep n=29 W+=9.0 p=0.734 (3, 23, 3) | fam n=9 W+=4.0 p=0.688 (11/16) (2, 5, 2) |
| S2cap5 > S2cap3 | mean score | 140 | dep n=29 W+=21.0 p=0.924 (3, 17, 9) | fam n=9 W+=3.0 p=0.977 (125/128) (1, 2, 6) |
| S2cap5 > S2cap3 | pass fraction | 140 | dep n=29 W+=0.0 p=1 (0, 29, 0) | fam n=9 W+=0.0 p=1 (1) (0, 9, 0) |
| C4 > S2cap5 | mean score | 140 | dep n=29 W+=435.0 p=1.86e-09 (29, 0, 0) | fam n=9 W+=45.0 p=0.00195 (1/512) (9, 0, 0) |
| C4 > S2cap5 | pass fraction | 140 | dep n=29 W+=378.0 p=7.45e-09 (27, 2, 0) | fam n=9 W+=45.0 p=0.00195 (1/512) (9, 0, 0) |

### official

| test | metric | units | result |
|---|---|---:|---|
| D > C1 | mean score | 145 | dep n=30 W+=442.0 p=5.96e-07 (26, 0, 4) | fam n=9 W+=44.0 p=0.00391 (1/256) (8, 0, 1) |
| D > C1 | pass fraction | 145 | dep n=30 W+=55.5 p=0.0161 (10, 19, 1) | fam n=9 W+=7.5 p=0.25 (1/4) (3, 5, 1) |
| S2cap5 > D | mean score | 140 | dep n=29 W+=100.0 p=0.806 (9, 7, 13) | fam n=9 W+=18.0 p=0.715 (183/256) (3, 0, 6) |
| S2cap5 > D | pass fraction | 140 | dep n=29 W+=4.0 p=0.75 (2, 25, 2) | fam n=9 W+=1.0 p=0.75 (3/4) (1, 7, 1) |
| S2cap5 > S2cap3 | mean score | 140 | dep n=29 W+=22.5 p=0.902 (3, 17, 9) | fam n=9 W+=7.0 p=0.891 (57/64) (2, 2, 5) |
| S2cap5 > S2cap3 | pass fraction | 140 | dep n=29 W+=0.0 p=1 (0, 29, 0) | fam n=9 W+=0.0 p=1 (1) (0, 9, 0) |
| C4 > S2cap5 | mean score | 140 | dep n=29 W+=435.0 p=1.86e-09 (29, 0, 0) | fam n=9 W+=45.0 p=0.00195 (1/512) (9, 0, 0) |
| C4 > S2cap5 | pass fraction | 140 | dep n=29 W+=378.0 p=7.45e-09 (27, 2, 0) | fam n=9 W+=45.0 p=0.00195 (1/512) (9, 0, 0) |

## 3b. Sensitivity: every infra_fail counted as a failure (score 0, not passed) where it occurs (Addendum 1.4)

### main table, tolerant

| condition | n | passes | mean score | C1 on the same units: passes, mean | C4 on the same units: passes, mean | n without 003 | passes | mean score | C1 same units | C4 same units |
|---|---:|---:|---:|---|---|---:|---:|---:|---|---|
| D | 150 | 27 | 0.526 | 11, 0.358 | 112, 0.879 | 120 | 26 | 0.538 | 6, 0.330 | 88, 0.870 |
| S1cap3 | 150 | 25 | 0.496 | 11, 0.358 | 112, 0.879 | 120 | 25 | 0.527 | 6, 0.330 | 88, 0.870 |
| S2cap3 | 150 | 26 | 0.502 | 11, 0.358 | 112, 0.879 | 120 | 26 | 0.529 | 6, 0.330 | 88, 0.870 |
| S2cap5 | 150 | 26 | 0.494 | 11, 0.358 | 112, 0.879 | 120 | 26 | 0.523 | 6, 0.330 | 88, 0.870 |
| C1 (all units) | 150 | 11 | 0.358 | | | 120 | 6 | 0.330 | | |
| C4 (all units, official) | 150 | 112 | 0.879 | | | 120 | 88 | 0.870 | | |

### main table, official

| condition | n | passes | mean score | C1 on the same units: passes, mean | C4 on the same units: passes, mean | n without 003 | passes | mean score | C1 same units | C4 same units |
|---|---:|---:|---:|---|---|---:|---:|---:|---|---|
| D | 150 | 18 | 0.481 | 9, 0.336 | 112, 0.879 | 120 | 17 | 0.494 | 5, 0.308 | 88, 0.870 |
| S1cap3 | 150 | 16 | 0.450 | 9, 0.336 | 112, 0.879 | 120 | 16 | 0.478 | 5, 0.308 | 88, 0.870 |
| S2cap3 | 150 | 17 | 0.457 | 9, 0.336 | 112, 0.879 | 120 | 17 | 0.480 | 5, 0.308 | 88, 0.870 |
| S2cap5 | 150 | 17 | 0.450 | 9, 0.336 | 112, 0.879 | 120 | 17 | 0.474 | 5, 0.308 | 88, 0.870 |
| C1 (all units) | 150 | 9 | 0.336 | | | 120 | 5 | 0.308 | | |
| C4 (all units, official) | 150 | 112 | 0.879 | | | 120 | 88 | 0.870 | | |

### tests, tolerant

| test | metric | units | result |
|---|---|---:|---|
| D > C1 | mean score | 150 | dep n=30 W+=445.5 p=2.88e-07 (27, 0, 3) | fam n=9 W+=44.0 p=0.00391 (1/256) (8, 0, 1) |
| D > C1 | pass fraction | 150 | dep n=30 W+=137.0 p=0.000832 (16, 13, 1) | fam n=9 W+=20.0 p=0.0312 (1/32) (5, 3, 1) |
| S2cap5 > D | mean score | 150 | dep n=30 W+=115.0 p=0.899 (12, 5, 13) | fam n=9 W+=8.0 p=0.963 (493/512) (2, 0, 7) |
| S2cap5 > D | pass fraction | 150 | dep n=30 W+=9.0 p=0.734 (3, 24, 3) | fam n=9 W+=4.0 p=0.688 (11/16) (2, 5, 2) |
| S2cap5 > S2cap3 | mean score | 150 | dep n=30 W+=21.0 p=0.924 (3, 18, 9) | fam n=9 W+=3.0 p=0.977 (125/128) (1, 2, 6) |
| S2cap5 > S2cap3 | pass fraction | 150 | dep n=30 W+=0.0 p=1 (0, 30, 0) | fam n=9 W+=0.0 p=1 (1) (0, 9, 0) |
| C4 > S2cap5 | mean score | 150 | dep n=30 W+=465.0 p=9.31e-10 (30, 0, 0) | fam n=9 W+=45.0 p=0.00195 (1/512) (9, 0, 0) |
| C4 > S2cap5 | pass fraction | 150 | dep n=30 W+=378.0 p=7.45e-09 (27, 3, 0) | fam n=9 W+=45.0 p=0.00195 (1/512) (9, 0, 0) |

### tests, official

| test | metric | units | result |
|---|---|---:|---|
| D > C1 | mean score | 150 | dep n=30 W+=436.0 p=1.62e-06 (26, 0, 4) | fam n=9 W+=44.0 p=0.00391 (1/256) (8, 0, 1) |
| D > C1 | pass fraction | 150 | dep n=30 W+=55.5 p=0.0234 (10, 19, 1) | fam n=9 W+=7.5 p=0.25 (1/4) (3, 5, 1) |
| S2cap5 > D | mean score | 150 | dep n=30 W+=100.0 p=0.924 (9, 6, 15) | fam n=9 W+=6.0 p=0.98 (251/256) (1, 0, 8) |
| S2cap5 > D | pass fraction | 150 | dep n=30 W+=4.0 p=0.75 (2, 26, 2) | fam n=9 W+=1.0 p=0.75 (3/4) (1, 7, 1) |
| S2cap5 > S2cap3 | mean score | 150 | dep n=30 W+=22.5 p=0.902 (3, 18, 9) | fam n=9 W+=8.0 p=0.852 (109/128) (2, 2, 5) |
| S2cap5 > S2cap3 | pass fraction | 150 | dep n=30 W+=0.0 p=1 (0, 30, 0) | fam n=9 W+=0.0 p=1 (1) (0, 9, 0) |
| C4 > S2cap5 | mean score | 150 | dep n=30 W+=465.0 p=9.31e-10 (30, 0, 0) | fam n=9 W+=45.0 p=0.00195 (1/512) (9, 0, 0) |
| C4 > S2cap5 | pass fraction | 150 | dep n=30 W+=378.0 p=7.45e-09 (27, 3, 0) | fam n=9 W+=45.0 p=0.00195 (1/512) (9, 0, 0) |

## 4. Passes gained and lost at answers 2-5

(i) Answer k against answer k-1, over units that produced answer k (tolerant; official in brackets).

| answer k | units with answer k | gained | lost | S2 successes at k |
|---:|---:|---:|---:|---:|
| 2 | 99 | 1 [1] | 4 [3] | 14 |
| 3 | 83 | 2 [1] | 0 [0] | 7 |
| 4 | 76 | 1 [0] | 0 [0] | 3 |
| 5 | 73 | 0 [0] | 1 [0] | 2 |

(ii) S2cap5 final answer against D, by the index of the S2cap5 final answer, over the 140 units that have both (tolerant; official in brackets).

| final answer | units | pass in S2cap5, fail in D | pass in D, fail in S2cap5 |
|---:|---:|---:|---:|
| 1 | 43 | 0 [0] | 0 [0] |
| 2 | 14 | 1 [1] | 3 [2] |
| 3 | 7 | 2 [1] | 0 [0] |
| 4 | 3 | 0 [0] | 0 [0] |
| 5 | 73 | 0 [0] | 1 [1] |

## 5. S2cap5 final answers

- Final answers (units in S2cap5): 140. S2 successes: 69; of these, scorer pass 26 tolerant, 17 official.
- S2 successes failing the scorer (tolerant): 43; classes (classes_E.csv, reviewed): {'a': 15, 'b': 11, 'c': 2, 'd': 15}; changed by review: 0.
- Detail of class (d): {'process generated, no run launched': 15}.
- Final answers with at least one MG "not recognized" line: 24.
- Units that reached answer 5 without an S2 success: 71.
- S2 failure reason of the final answers that are not S2 successes: {'error': 49, 'degenerate': 5, 'not_recognized': 16, 'no_events': 1}.
- Per answer (all answers produced): S1 successes 187, S2 successes 69; S2 failure reasons {'error': 284, 'degenerate': 33, 'not_recognized': 85, 'no_events': 5}.

## 6. The 10 A3 deployments: run E next to A3 and A6

Run E is a repeat run (unseeded): same prompts, docs, feedback, harness and settings, new generations. Tolerant passes; E cells are passes/units in the condition.

| deployment | A3 C2 (attempt 1) | E D | A3 C3 (S1, cap 3) | E S1cap3 | A6 C3-S2 (S2, cap 3) | E S2cap3 | E S2cap5 | E answer 1 identical to A3 attempt 1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| gemma3:4b | 0 | 0/5 | 0 | 0/5 | 0 | 0/5 | 0/5 | 1/5 |
| qwen2.5-coder:7b | 0 | 0/5 | 0 | 0/5 | 0 | 0/5 | 0/5 | 0/5 |
| qwen3:8b | 0 | 0/5 | 0 | 0/5 | 0 | 0/5 | 0/5 | 1/5 |
| phi4:14b | 0 | 0/5 | 0 | 0/5 | 0 | 0/5 | 0/5 | 0/5 |
| qwen2.5-coder:14b | 1 | 1/5 | 1 | 1/5 | 1 | 1/5 | 1/5 | 1/5 |
| gemma4:26b | 1 | 1/5 | 1 | 1/5 | 2 | 2/5 | 2/5 | 2/5 |
| qwen3.5:27b | 4 | 2/5 | 3 | 2/5 | 3 | 2/5 | 2/5 | 1/5 |
| granite4:32b-a9b-h | 0 | 0/5 | 0 | 0/5 | 0 | 0/5 | 0/5 | 0/5 |
| llama3.3:70b | 1 | 1/5 | 1 | 1/5 | 1 | 1/5 | 1/5 | 1/5 |
| qwen3-coder-next:Q4_K_M | 1 | 1/5 | 1 | 1/5 | 1 | 1/5 | 1/5 | 0/5 |
| total | 8/50 | 6/50 | 7/50 | 6/50 | 8/50 | 7/50 | 7/50 | 7/50 |

## 7. Units excluded or affected; deviations

### infra_fail units (Addendum 1.5)

| deployment | task | answer | reason | call tries: wall time (s) | total (s) | conditions without this unit |
|---|---|---:|---|---|---:|---|
| gemma4:12b | mg_basic_001 | 1 | timeout | calls/c1 ollama_timeout 1800.09; calls/c1 ollama_timeout 1800.1 | 3600.2 | D, S1cap3, S2cap3, S2cap5 |
| gemma4:12b | mg_basic_003 | 3 | timeout | calls/c1 ollama_timeout 1800.032; calls/c1 ollama_timeout 1800.004 | 3600.0 | S1cap3, S2cap3, S2cap5 |
| gemma4:12b | mg_workflow_005 | 1 | timeout | calls/c1 ollama_timeout 1800.045; calls/c1 ollama_timeout 1800.101 | 3600.1 | D, S1cap3, S2cap3, S2cap5 |
| phi4-reasoning:plus | mg_basic_001 | 2 | timeout | calls/c1 ollama_timeout 1800.101; calls/c1 ollama_timeout 1800.1 | 3600.2 | S1cap3, S2cap3, S2cap5 |
| phi4-reasoning:plus | mg_basic_002 | 1 | timeout | calls/c1 ollama_timeout 1800.084; calls/c1 ollama_timeout 1800.1 | 3600.2 | D, S1cap3, S2cap3, S2cap5 |
| phi4-reasoning:plus | mg_basic_003 | 2 | timeout | calls/c1 ollama_timeout 1800.101; calls/c1 ollama_timeout 1800.101 | 3600.2 | S1cap3, S2cap3, S2cap5 |
| phi4-reasoning:plus | mg_runcard_004 | 2 | timeout | calls/c1 ollama_timeout 1800.101; calls/c1 ollama_timeout 1800.1 | 3600.2 | S1cap3, S2cap3, S2cap5 |
| phi4-reasoning:plus | mg_workflow_005 | 1 | timeout | calls/c1 ollama_timeout 1800.101; calls/c1 ollama_timeout 1800.1 | 3600.2 | D, S1cap3, S2cap3, S2cap5 |
| gemma4:31b | mg_workflow_005 | 1 | timeout | calls/c1 ollama_timeout 1800.101; calls/c1 ollama_timeout 1800.101 | 3600.2 | D, S1cap3, S2cap3, S2cap5 |
| qwen3-next:80b | mg_workflow_005 | 3 | timeout | calls/c1 ollama_timeout 1800.101; calls/c1 ollama_timeout 1800.005 | 3600.1 | S1cap3, S2cap3, S2cap5 |

- Answers that completed after a timed-out try: 15 [('falcon3:10b', 'mg_workflow_005', '1'), ('gemma4:12b', 'mg_basic_003', '1'), ('gemma4:12b', 'mg_basic_003', '2'), ('phi4-reasoning:plus', 'mg_basic_001', '1'), ('phi4-reasoning:plus', 'mg_basic_003', '1'), ('gemma4:26b', 'mg_basic_003', '4'), ('gemma4:26b', 'mg_workflow_005', '5'), ('gemma4:31b', 'mg_basic_001', '1'), ('gemma4:31b', 'mg_basic_002', '1'), ('gemma4:31b', 'mg_basic_003', '1'), ('granite4:32b-a9b-h', 'mg_basic_003', '1'), ('deepseek-r1:70b', 'mg_basic_003', '3'), ('deepseek-r1:70b', 'mg_workflow_005', '2'), ('llama3.3:70b', 'mg_basic_002', '1'), ('qwen3-next:80b', 'mg_basic_003', '3')].
- Units excluded per condition: D 5, S1cap3 10, S2cap3 10, S2cap5 10.
- Other unit outcomes: not_loaded 0, digest_mismatch 0, incomplete 0.
- cpu_fallback answers: 0 ({}).
- ctx_retry answers: 22 ({'gemma3:270m': 5, 'gemma3:4b': 1, 'gemma4:e2b': 2, 'qwen2.5-coder:7b': 2, 'gemma4:e4b': 2, 'llama3:8b': 3, 'gemma4:26b': 5, 'qwen3-next:80b': 2}); reasons {'done_reason_length': 8, 'prompt_plus_eval_at_num_ctx': 10, 'history_truncated': 9, 'precheck_history_over_16384': 3}; still hitting the limit after the retry: 5; retry failed (16384 answer kept): 1.
- HTTP 500 retries: 6; transport retries: 3.
- Answers whose model digest differed from canonical at call time: 0.
- MG configuration restored after an answer changed it: 4 times.
- Scorer exceptions: 0; pass-critical inconsistencies: 0.

### DECISIONS.md entries

- 2026-12-27 12:19 IST (06:49Z) E-D1: main disk has 9.7 GB free, below the 15 GB precondition
- 2026-12-27 12:19 IST (06:49Z) E-D2: snap hold not possible
- 2026-12-27 12:30 IST (07:00Z) E-D3: E0 environment record (observation)
- 2026-12-27 12:34 IST (07:04Z) E-D4: E1 freeze and implementation choices (fixed in RULES_E.md before the first call)
- 2026-12-27 12:41 IST (07:11Z) E-D5: resume test (plumbing check, no design change)
- 2026-12-27 22:17 IST (16:47Z) E-D6: first 30-min timeouts (observation; fallback table applied, no design change)
- 2026-12-28 06:20 IST (00:50Z) E-D7: status line fix (display only)
- 2026-12-28 10:05 IST (04:35Z) E-D8: analysis clarification for E4 (user request), recorded before any analysis
- 2026-12-29 08:15 IST (02:45Z) E-D9: repeated empty replies (observation; frozen rule applied, no design change)
- 2026-12-30 00:22 IST (2026-12-29 18:52Z) E-D10: E2 complete, final pass, E3 review (record; no design change)

