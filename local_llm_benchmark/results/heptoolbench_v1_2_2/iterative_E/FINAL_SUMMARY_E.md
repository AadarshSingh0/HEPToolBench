# Run E final summary

30 local deployments x 5 native tasks; up to 5 answers per unit; S2 primary. Answers produced: 476. infra_fail units: 10. Full report: REPORT_E.md; rules: RULES_E.md (with Addendum 1); freeze: FREEZE_E.txt.

## Main table (tolerant view; C4 official; infra_fail units excluded per condition, C1/C4 on the same units)

| condition | n | passes | mean score | C1 same units | C4 same units | n w/o 003 | passes w/o 003 | mean w/o 003 |
|---|---:|---:|---:|---|---|---:|---:|---:|
| D | 145 | 27 | 0.544 | 11, 0.359 | 110, 0.890 | 115 | 26 | 0.561 |
| S1cap3 | 140 | 25 | 0.531 | 11, 0.362 | 108, 0.905 | 112 | 25 | 0.565 |
| S2cap3 | 140 | 26 | 0.538 | 11, 0.362 | 108, 0.905 | 112 | 26 | 0.567 |
| S2cap5 | 140 | 26 | 0.530 | 11, 0.362 | 108, 0.905 | 112 | 26 | 0.560 |
| C1 | 150 | 11 | 0.358 |  |  | 120 | 6 | 0.330 |
| C4 | 150 | 112 | 0.879 |  |  | 120 | 88 | 0.870 |

Official view passes: D 18/145; S1cap3 16/140; S2cap3 17/140; S2cap5 17/140; C1 9/150; C4 112/150.
Sensitivity (infra_fail = failure), tolerant passes: D 27/150; S1cap3 25/150; S2cap3 26/150; S2cap5 26/150; C1 11/150; C4 112/150.

## Tests (exact one-sided Wilcoxon, family_tests.py conventions; tolerant view; paired units)

| test | metric | units | deployment level | family level | sensitivity: deployment p, family p |
|---|---|---:|---|---|---|
| D > C1 | mean score | 145 | n=30 W+=448.5 p=1.59e-07 (27, 0, 3) | n=9 W+=44.0 p=0.00391 (8, 0, 1) | 2.88e-07, 0.00391 |
| D > C1 | pass fraction | 145 | n=30 W+=137.0 p=0.000641 (16, 13, 1) | n=9 W+=20.0 p=0.0312 (5, 3, 1) | 0.000832, 0.0312 |
| S2cap5 > D | mean score | 140 | n=29 W+=115.0 p=0.757 (12, 6, 11) | n=9 W+=18.0 p=0.715 (4, 0, 5) | 0.899, 0.963 |
| S2cap5 > D | pass fraction | 140 | n=29 W+=9.0 p=0.734 (3, 23, 3) | n=9 W+=4.0 p=0.688 (2, 5, 2) | 0.734, 0.688 |
| S2cap5 > S2cap3 | mean score | 140 | n=29 W+=21.0 p=0.924 (3, 17, 9) | n=9 W+=3.0 p=0.977 (1, 2, 6) | 0.924, 0.977 |
| S2cap5 > S2cap3 | pass fraction | 140 | n=29 W+=0.0 p=1 (0, 29, 0) | n=9 W+=0.0 p=1 (0, 9, 0) | 1, 1 |
| C4 > S2cap5 | mean score | 140 | n=29 W+=435.0 p=1.86e-09 (29, 0, 0) | n=9 W+=45.0 p=0.00195 (9, 0, 0) | 9.31e-10, 0.00195 |
| C4 > S2cap5 | pass fraction | 140 | n=29 W+=378.0 p=7.45e-09 (27, 2, 0) | n=9 W+=45.0 p=0.00195 (9, 0, 0) | 7.45e-09, 0.00195 |

## infra_fail units

- gemma4:12b mg_basic_001 answer 1: timeout, 2 tries, 3600.2 s in total
- gemma4:12b mg_basic_003 answer 3: timeout, 2 tries, 3600.0 s in total
- gemma4:12b mg_workflow_005 answer 1: timeout, 2 tries, 3600.1 s in total
- phi4-reasoning:plus mg_basic_001 answer 2: timeout, 2 tries, 3600.2 s in total
- phi4-reasoning:plus mg_basic_002 answer 1: timeout, 2 tries, 3600.2 s in total
- phi4-reasoning:plus mg_basic_003 answer 2: timeout, 2 tries, 3600.2 s in total
- phi4-reasoning:plus mg_runcard_004 answer 2: timeout, 2 tries, 3600.2 s in total
- phi4-reasoning:plus mg_workflow_005 answer 1: timeout, 2 tries, 3600.2 s in total
- gemma4:31b mg_workflow_005 answer 1: timeout, 2 tries, 3600.2 s in total
- qwen3-next:80b mg_workflow_005 answer 3: timeout, 2 tries, 3600.1 s in total

## Deviations and decisions (DECISIONS.md)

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

