# Files that differ from their source

Every file in this package was copied from the authors' working files. The files below differ from their source, and only in the ways listed. Private network addresses, local folder paths and cloud-workspace paths were replaced, and scripts that must run from this package were anchored to their own location. No number, label, rule or check was changed.

The placeholders are `<HTB_RESTORE>` (the authors' working folder), `<DATA_VOLUME>` (their data disk) and `<PATCH_DIR>` (their patch folder). `host A` and `host B` are the two addresses of the Ollama server described in `config/HARDWARE_REPORT.md`. The iterative scripts cannot run from this package anyway: they need the model responses and MadGraph logs, which are not released.

## Frozen files whose released hash differs

These files are pinned by a checked line of a freeze record. Run in its folder, each freeze record's check (`grep -v '^#' FREEZE.txt | sha256sum -c`, or the hash lines of the symmetric and audit records) fails on exactly these lines, and every other checked line passes. The "frozen sha256" is the value in the freeze record.

| released file | frozen in | frozen sha256 | released sha256 | change |
|---|---|---|---|---|
| `audit/audit_contract_v121.md` | `audit/AUDIT_FREEZE.txt` | `11c2f5abbdf75893e0266807761086763d368c72c9b3f1658d2e7b50936f28be` | `186ea5b3af91cd127173d1ad0058978f42798fa4e00b3612e2d90ef73b93c687` | a local checkout path on line 3 replaced by `HEPToolBench_v121` (a local checkout) |
| `symmetric/test_extract_native.py` | `symmetric/FREEZE.txt` | `3b8e974b88a0ebc945fce11fa695ac0cfcab05f56cc671b29e31c651f7bcfe66` | `6985e114282f9aa062bc9310f13a9c914a6d7b9a46656719e909f1fca92bc591` | the absolute path to local_llm_benchmark/ replaced by a path anchored to the file (`HERE.parents[2]`) |
| `ablation/prompts/build_summary.json` | `ablation/FREEZE.txt` | `1bae58c13da71ffc33b9973aa465a5dbc83a308f3775bcd404137de8961aa84f` | `0223c67c57f05ddc684ffefe003e86ff3213b8f1d076af8c2d54e38ca0f6f1fa` | the absolute prefix of six task-file paths removed (paths now start at local_llm_benchmark/) |
| `ablation/scripts/build_prompts.py` | `ablation/FREEZE.txt` | `d433007e4de1b251e621bbc92e032a9711b515a2a189c0ac6861f06666f0d536` | `13d8afc1326c1e9cddd6f8c21b6825b976063ff032edf9dcd7dd3731f3cac8ba` | the absolute path to local_llm_benchmark/ replaced by a path anchored to the file (`HERE.parents[3]`) |
| `iterative/RULES.md` | `iterative/FREEZE.txt` | `340d948d559e3d3b71428c1f3ab20d916d3aee8f88d2b258d6ca8ac92932febc` | `c36b03f6dda01a11f154f3901ae49380e0c3a4f1e0486fcabd58f292133a8419` | private Ollama addresses replaced by `host A` / `host B`; local paths replaced by `<HTB_RESTORE>` / `<DATA_VOLUME>` |
| `iterative/RULES_A6.md` | `iterative/FREEZE_A6.txt` | `14dc868101d01106665bcf0301af5465a93c78f53df3c7744ff9a21a8c3050b0` | `a795669f40e37bb739cd2590ca7c17e2ee38fac72431c1b16fdda6e95ab2f67a` | a local patch path replaced by `<PATCH_DIR>` |
| `iterative/scripts/a6_common.py` | `iterative/FREEZE_A6.txt` | `99773d6198393769402e2e154b9f5c06b23d59ab3fe32b46adbce850bd24ee42` | `4db67fb623f672feb4e3799a25dfc81ce85b2843d0bd143e419c7211fd590f7b` | a local path replaced by `<HTB_RESTORE>` |

## Other files that differ from their source

| released file | source sha256 | released sha256 | change |
|---|---|---|---|
| `ablation/ablation_records.csv` | `b4e9475769142345eb4d099c5d9721765f52ce9fd8da9764e1a70d19524655f4` | `49739769bf802fc8eff60c2760e8ee3254b9949011e2ec02656b41ce8bb3ad48` | the `host` column: the private Ollama address replaced by the label `host B` (150 rows) |
| `iterative/harness.py` | `01ace899c69a634eed2cd894e48f2b19474e3fcecf09603ccdad7c9ed730a4e4` | `719c9c30f2bed80eb59243da90d9c04d5e81b3dcf344b75f457172291c5e77c6` | the local run-directory volume replaced by the placeholder `<DATA_VOLUME>` (2 places). Its hash `01ace899…` appears only in comment lines of FREEZE.txt and FREEZE_A6.txt, which are informational |
| `iterative/FREEZE.txt` | `b9406ced6b4f037bc9df875bc6c60c2fe1558eafff18a77aa8233992ddd057e8` | `f93c16f7490fd54b35271060226ca861dfa87baea4d2b405f4e930433a9e54e2` | comment lines only: local paths replaced by `<PATCH_DIR>` / `<DATA_VOLUME>`; every checked hash line is unchanged |
| `iterative/FREEZE_A6.txt` | `4340a41f5588fecf7892f91c7ba9f1735d085a3d673234c5b118a62866a8db0e` | `fe1e7bdfced2480636dc0822b0fff44fdb918e8353ad56e4cfafc0163e46b461` | comment line only: a local path replaced by `<HTB_RESTORE>`; every checked hash line is unchanged |
| `iterative/scripts/score_iterative.py` | `d0d8f163134514ff1db232a7781c4d5fde1449c72aa6e9cc1af8d3993201c8e6` | `ebb08bba49161053399afca7a372d89c1926c9166a2ce0529cacca86809abaca` | local paths replaced by `<HTB_RESTORE>` |
| `iterative/scripts/score_a6.py` | `8faab78cce05a909a4a5a35e6e4c06021e8cc51bde4fad98708761b4878f0a39` | `fdba0e9018a2e5adc430677f49c42d5037b46170f5615fe15a211170e97e031d` | a local path replaced by `<HTB_RESTORE>` |
| `iterative/scripts/a6_classify.py` | `072b6d947949c8aef5964f73307fd8df644b852ae57ada653476c1aee45402e8` | `1f93cf6cb5c53cf11e38ec504f073333693653b0d2e98ba6fa12f206ea1444a4` | local paths replaced by `<HTB_RESTORE>` / `<DATA_VOLUME>` |
| `iterative/scripts/report_iterative.py` | `c64b3c9f564b51d8664cc0bfe7c514ac44fa00c1df7bbaeeba685eb14578ba39` | `75b2658a55eeb97b4eac68791833178a6942c4d98eb3be758feac0d1822bf73a` | private addresses replaced by `host A` / `host B`; local paths replaced by `<HTB_RESTORE>` / `<PATCH_DIR>` / `<DATA_VOLUME>` |
| `iterative/iterative_records.csv` | `e3a6b79e4dd47f0ddba9e266d9286529464cdfa7f11d7175b37ae2c3dcb79d5e` | `16fd4756735a622507a058a2bcad583709ca736cc2c03b76af1376dedd10f52d` | the `host` column: the private Ollama address replaced by `host B` (96 rows) |
| `iterative/iterative_records_S2.csv` | `bc6b7d44fe4363114b0f1891cbbfdcf541986f81b0644aafcda63faa9bf1a300` | `9019ac71533c77f8d74bc378daafa8512809ae093cff84cb1cf47fcf378d0943` | the `host` column: the private Ollama address replaced by `host B` (120 rows) |
| `taxonomy/cohort_v122.py` | `9b738ea87d94d2bc2a7221ef39a47c43a021d83ff1cb13080adfa41b3ae10246` | `296821b7739c7fdd48467a400b545901fbd66ebc05ef565cd90a771e8d13dbad` | command-line input/output paths replaced by paths anchored to the file |
| `taxonomy/probe_classify.py` | `812ce2d6bfe088ec332835fd3705efa7f2715bc3d25089c1dffbd7f9140df3bf` | `43a03ee8c5d77d039ec073fe882c77b17194be8c37ee342ac13a8cea524dd690` | command-line input/output paths replaced by paths anchored to the file; output renamed probe_classification.csv |
| `taxonomy/fig_taxonomy.py` | `f43e16bd6492d9ddd929dc1c7be47c4e7a51177bfa252816f5979f99645e5f7a` | `9720ceb05b47d4745a1a262be318f57fdb64e65379d0fb1173ed03607c0e9501` | working-directory paths replaced by paths anchored to the file; input renamed probe_classification.csv |
| `stats/family_tests.py` | `7f4609ad9da0b6f68338eb3be442dd30398bc886a6caa3fee0550967319eb0b5` | `ef21e191853e691d4827df76d6523af329b887a193a8afc13bddfdb79efc003e` | three absolute paths in the authors' cloud workspace replaced by paths anchored to the file |
| `config/HARDWARE_REPORT.md` | `40d0e4a8b24216e832bbbd51f52628eaa444c2d66412bd46ae44f1ce48e04b79` | `bc083b8ecd1ef898ad029a22744e6f2ef946776d18ecce311b1372b19086820f` | the heading of section 5 named a local folder; it now says the evidence files are kept locally |

## Renamed without change

- `symmetric/symmetric_records.csv` was `symmetric_records_c8c9.csv`.
- `ablation/ablation_records.csv` was `ablation_records_c8c9.csv` (with the `host` change above).
- `taxonomy/probe_classification.csv` was `probe_v1.csv`.
- `data/rescore_diff_v121_to_v122_A-C7.csv` was `rescore_diff_v122.csv`.
- `data/rescore_diff_v122_pre_to_post_C8C9.csv` was `rescore_diff_c8c9.csv`.

## Added in v1.2.3: `iterative_E/` (run E)

The run E files were copied from the run's working folder. The placeholders are `<WORK>` (the run E working folder) and `<MG_RUNS>` (its MadGraph run folder), both on the data disk, plus `<HTB_RESTORE>`, `<DATA_VOLUME>` and `<PATCH_DIR>` as above. No private address appears in these files: the run records already name the Ollama server `host B`.

### Frozen files whose released hash differs

Run in `iterative_E/`, `grep -v '^#' FREEZE_E.txt | sha256sum -c` fails on these two lines because of the change shown. Its other failing lines name files outside `iterative_E/`; `iterative_E/README.md` lists them.

| released file | frozen in | frozen sha256 | released sha256 | change |
|---|---|---|---|---|
| `iterative_E/frozen/RULES_E.md` | `iterative_E/FREEZE_E.txt` | `e109cb5179273a76a1b9c2d59ca561043f4bd19e9f16bfedd8d30a7f053ee2e4` | `1922b8b3d02f76e9e673ea6438b59ac9236707c21ddb2c032513888bdd709611` | a local path replaced by `<WORK>` and the path of the brief replaced by `<PATCH_DIR>` (1 place each) |
| `iterative_E/frozen/RULES_E_v1_0fdc3d66.md` | `iterative_E/FREEZE_E.txt` | `0fdc3d66b0aceb25c1a532dcd87a0a32407828daabfb94899f8f516e20ec3b15` | `776de80d10d3b9ff43cb41034db2e326558c614f51afb2b93e0bf37588194ed5` | a local path replaced by `<WORK>` and the path of the brief replaced by `<PATCH_DIR>` (1 place each) |

### Other files that differ from their source

| released file | source sha256 | released sha256 | change |
|---|---|---|---|
| `iterative_E/FREEZE_E.txt` | `7a4571adcde1d19882835ca11536b3923bd2fa9e799b2e82081deec2af784aa8` | `a13576845c9141dcafec139f86bd6f33fd621d8747a4827a86c0444a847dc791` | local paths replaced by `<WORK>`, `<MG_RUNS>`, `<HTB_RESTORE>` and `<DATA_VOLUME>` in comment lines and in the paths of checked lines (22 places); every hash is unchanged |
| `iterative_E/DECISIONS.md` | `69c85010bbbe4be735dbd9fa005124571c05a64c2d85805c7ae58f2ef60e3196` | `b71476375a97e61125c4427c3d02ee8141ceef5fcc3044e40087650388d85dd1` | local paths replaced by `<WORK>` and `<MG_RUNS>` (4 places) |
| `iterative_E/scripts/e_common.py` | `13e148f12993e5be14cb70a87773a919474c7d909f8902a294c8c47fe983b4de` | `af7529797878e9e1ecbd9edba8d724ad3b5cbfb1601b9104531ee6304f7f46b3` | absolute local paths replaced by paths anchored to the file (this folder, `../iterative/`, `../symmetric/` and `local_llm_benchmark/`) |
| `iterative_E/scripts/score_E.py` | `3b8c7a5ad508db11abde95e76a99ffa78dd73329e5c6169378cd18948bee0337` | `562fef17621943d8b2110c721c4890718e47684683d68265b52898f7e7fafe76` | the scorer entry point of `score_iterative` set to this package's `runners/evaluate_submission.py` (the packaged `score_iterative.py` holds a placeholder path); a guard added at the start of `main()` that stops if `raw/runs/` is absent, so the released copy cannot overwrite `records_E.csv` |
| `iterative_E/scripts/classify_E.py` | `4da8a7935d516ed96379f787fe52f81d6dcd79200d4cf517e57341c54252455a` | `7e22cc241956cf8e9c5c6e1f3fd97d824f6adde945e3234a7a4c46ada97b8a35` | a guard added at the start of `main()` that stops if `raw/runs/` is absent, so the released copy cannot overwrite `classes_E.csv` |
| `iterative_E/scripts/report_E.py` | `198e2ef183e6cfbcfa5104c4a9a6b7a542135bfd29e23eb6ce4668d955f318e4` | `f40b87501e430c8ba67ea558d425ac6138d787e47799ab3ee19594093e1bcfee` | inputs read from the package (`../stats/family_tests.py` and its output, the `../data/` main CSV, `../symmetric/symmetric_records.csv`, `../iterative/` records), which are byte-identical to the frozen analysis inputs of `FREEZE_E.txt`; the `infra_fail` call tries read from `infra_calls_E.csv` and `records_E.csv` instead of the local call logs; output written to `regenerated/` (or a given folder) instead of the run folder; the output guard checks a private-address pattern instead of a literal address prefix |

### New file, not a copy

- `iterative_E/infra_calls_E.csv` (sha256 `4e75a303fc16b2bdcc74162b0fb5aa756a0640f3f7b41b6677a8fb670ea6d0b9`) holds the failed call tries of the 10 `infra_fail` answers: model, task, answer, reason, call, failure mode, HTTP status, wall time, context size, CPU flag and UTC time. These are exported from the local call logs, which `report_E.py` read in the run, so the released script can regenerate the report without them.

The other 19 files of `iterative_E/` are identical to their source, except `README.md`, which was written for the package.
