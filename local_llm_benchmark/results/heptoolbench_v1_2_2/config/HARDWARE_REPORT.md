# Hardware actually used for the canonical local runs (Brief C, Part 2)

Prepared 2026-12-26.

**What was used.** Everything below comes from:
- the archived run records;
- read-only commands on this computer;
- read-only commands over SSH on host B (`/proc`, `lscpu`, `lspci`, `nvidia-smi`, DMI, os-release, `journalctl`, Ollama `/api/version`, `/api/tags`, `/api/show`).

Nothing was restarted, and no model was called.

**Address labels.** `host A` is the Ollama address written in the run records. `host B` is the address the Ollama machine has now. `runner` is this computer, which ran the harness and sent the requests.

## 1. Answer

The canonical local runs of 2026-07-29 to 2026-08-04 were served by **one machine: the Ollama server now reachable as host B, which then had the host A address.**

- **Machine:** Dell OptiPlex 7090, Intel Core i7-11700 (8 cores / 16 threads).
- **Memory:** 78.3 GiB RAM at the time (now 94 GiB).
- **GPUs:** Intel UHD 750 integrated graphics; NVIDIA Quadro P1000 (4 GiB, 3.9 GiB usable by CUDA).
- **Software:** Manjaro Linux (kernel 6.12.95-1-MANJARO), Ollama **0.31.1**.

This is established from records, not inferred:
1. **Every local record matches a logged request.**
   - All 930 local v1.2.1 records match, to the second, a `200 POST /api/generate` line in host B's own Ollama service journal: 927 at the same second as the record's `created_at`, 3 one second later.
   - All of these lines were logged by one server process (pid 1463). It started on 2026-07-22 at 14:59:47 IST, announcing `Listening on [::]:11434 (version 0.31.1)`, and ran until the reboot on 2026-08-05.
   - Every request came from the runner (this computer).
   - The extract is `config/hostb_gin_20260729_20260805.txt`, which contains timestamps, status codes and latencies only, with addresses redacted.
2. **Host B held the host A address.** Host B's system journal shows:
   - sshd logging connections to the host A address up to 2026-08-15 17:42 IST;
   - at the reboot of 2026-08-15 20:29 IST, NetworkManager reporting that the host A address "cannot be configured because it is already in use in the network";
   - sshd logging connections to the host B address on 2026-08-30 and 2026-08-31, the first mentions found.

   The SSH `known_hosts` entries for host A and host B also carry the same ed25519 host key.
3. **Same model store.** Host B serves all 31 tags used in the runs with:
   - the same digests;
   - the same `modified_at` timestamps to the nanosecond, including the tag `gemma4-31b-cpu:repair` that was created during the repair runs on 2026-08-03 16:43 IST;
   - the same template hashes as the run records.
4. **Hardware at the time.** Host B's kernel and Ollama logs for the boot that spans the canonical runs (2026-07-22 14:59 → 2026-08-05 16:05 IST) record:
   - DMI `Dell Inc. OptiPlex 7090`;
   - CPU `11th Gen Intel(R) Core(TM) i7-11700 @ 2.50GHz`;
   - kernel `6.12.95-1-MANJARO`;
   - Ollama `system memory total="78.3 GiB"` (83 log lines in the run window, all 78.3 GiB) and kernel `Memory: …/83604548K`;
   - CUDA device `Quadro P1000`, compute 6.1, `total="3.9 GiB"`.

**The manuscript sentence mixes two machines.**
- The inference server matches every component except the chassis model: it is an **OptiPlex 7090**, not a 7080.
- The **OptiPlex 7080** is this computer (i7-10700, UHD 630, Quadro K620). It did no canonical inference.
  - Host B's request log shows that every canonical request came from the address this computer has now.
  - The July captures of the runner record the same CPU model but 15 GiB and no NVIDIA tool. So whether the July runner is exactly this machine in its current configuration is not established (section 2.2).
- The 78 GiB figure is correct for the server at the time of the runs. Its RAM was later increased to 94 GiB (first seen at the boot of 2026-08-15 20:29 IST).

## 2. Table: claimed, recorded, measured now

"Recorded in the runs" means the archived run files: manifests, per-record metadata, and the July metadata captures. "Recorded at the time on the server" means host B's own logs for the boot of 2026-07-22 → 2026-08-05, read now.

### 2.1 Inference server (host A at the time = host B now)

| item | claimed in manuscript | recorded in the runs | recorded at the time on the server (host B journal) | measured now on host B |
|---|---|---|---|---|
| address | — | canonical core10, remaining20 and repair runs: `http://host A:11434`; qwen3.5 runs: loopback proxy on the runner → host A | sshd connections to the host A address up to 2026-08-15 17:42; host A address "already in use" at the 2026-08-15 20:29 boot; host B address first seen 2026-08-30 | host B |
| chassis | Dell OptiPlex 7080 | not recorded | DMI `Dell Inc. OptiPlex 7090/0P9XHK, BIOS 1.34.1` | Dell OptiPlex 7090 |
| CPU | Intel Core i7-11700 | not recorded | `11th Gen Intel(R) Core(TM) i7-11700 @ 2.50GHz` | 11th Gen Intel Core i7-11700 @ 2.50GHz |
| cores / threads | 8 / 16 | not recorded | (same CPU) | 8 cores / 16 threads (lscpu) |
| RAM | 78 GiB | not recorded | Ollama `system memory total="78.3 GiB"`; kernel total 83604548K | MemTotal 98593068 kB = 94.0 GiB (kernel total 100381764K since the 2026-08-15 20:29 boot) |
| integrated GPU | Intel UHD 750 | not recorded | not logged | Intel RocketLake-S GT1 [UHD Graphics 750] (lspci) |
| discrete GPU / VRAM | NVIDIA Quadro P1000, 4 GiB | indirect only: gemma4:31b failed with `deferred_infrastructure_cuda_oom` in remaining20, so a CUDA GPU was present | CUDA0 `Quadro P1000`, compute 6.1, total 3.9 GiB, CUDA driver API 13.0 | Quadro P1000, 4096 MiB, driver 580.173.02 (nvidia-smi) |
| OS | Manjaro Linux | not recorded | kernel `6.12.95-1-MANJARO` | Manjaro Linux (os-release), kernel 6.12.95-1-MANJARO |
| Ollama version | 0.31.1 | canonical manifests: not recorded; July 11–15 runs: `ollama --version` with `OLLAMA_HOST=host A` printed `ollama version is 0.31.1` | `Listening on [::]:11434 (version 0.31.1)` for the server process that logged every canonical request; 0.32.13 from 2026-08-15 10:44 IST | 0.32.13 (`/api/version`) |
| model store | — | 31 tags: digest, `modified_at`, template sha256 | — | identical for all 31 tags |

**Host A address now.** `/api/version` at host A is unreachable. That is consistent with the machine having moved to the host B address.

### 2.2 Runner: the client that sent the canonical requests (now this computer's address); no inference

| item | claimed in manuscript | recorded in the runs (July 11–15 metadata captures, runner side) | measured now |
|---|---|---|---|
| chassis | (OptiPlex 7080 appears in the manuscript sentence) | not recorded | Dell OptiPlex 7080 (hostnamectl, DMI) |
| CPU | — | `Intel(R) Core(TM) i7-10700 CPU @ 2.90GHz`, 8 cores / 16 threads (15 captures) | i7-10700 @ 2.90GHz, 8 cores / 16 threads |
| RAM | — | `free`: 15Gi (15 captures) | MemTotal 65551360 kB = 62.5 GiB |
| GPU | — | `nvidia-smi: command not found` | Intel UHD 630 + NVIDIA Quadro K620, 2048 MiB, driver 580.196.07 |
| OS | — | Python 3.12.3 recorded; OS not recorded | Ubuntu 24.04.4 LTS, kernel 6.8.0-151-generic |
| Ollama | — | `ollama --version` with `OLLAMA_HOST=host A` printed `ollama version is 0.31.1` (the server's version); the client's own version was not separately recorded | local Ollama 0.31.1 on 127.0.0.1 (not used by the canonical runs) |

**Runner caveats.**
- The July captures come from earlier runs (2026-07-11 to 2026-07-15) with the same user and working-directory layout. The canonical runs of 2026-07-29 to 2026-08-04 made no hardware capture on the runner.
- Host B's request log shows that all canonical requests came from the address this computer has now.
- The records do not establish whether the 15 GiB → 62.5 GiB and "no nvidia-smi" → "Quadro K620" differences mean this computer was upgraded or that the July captures came from another machine. This computer's journal keeps only the current boot.
- These differences do not affect inference, which ran on the server.

## 3. What is not established

- **Integrated GPU at the time.** It is not in any log of the run period. The i7-11700 contains UHD 750 graphics, and lspci shows it now.
- **Exact DIMM layout** at the time of the runs (`dmidecode` needs root). Only the totals above are known.
- **GPU/CPU layer placement per model.** It was not extracted (the P1000 has 3.9 GiB usable). It is in the server journal if needed.
- **gemma4:31b repair runs.** These 15 records ran CPU-only (`num_gpu 0`) on the same server (see `deployment_config_notes.md` §2.2).

## 4. Suggested manuscript wording

> Local inference was served by Ollama 0.31.1 on a Dell OptiPlex 7090 with an Intel Core i7-11700 (8 cores/16 threads), 78 GiB RAM, Intel UHD 750 graphics and an NVIDIA Quadro P1000 (4 GiB), running Manjaro Linux. The benchmark harness ran on a separate workstation, which sent the requests over the local network.

If the manuscript also names the client workstation, it should first be confirmed that the July runner is the current OptiPlex 7080 (see section 2.2).

## 5. Evidence files (kept locally with the configuration build; not part of this release)

- `hostb_gin_20260729_20260805.txt`: host B's Ollama request-log lines for `/api/generate`, 2026-07-29 → 2026-08-05 (pid, date, time, status, latency, client label).
- `hostb_show/`: host B's `/api/tags`, `/api/version` and per-tag `/api/show` (tensors dropped).
- `templates/`: the 18 distinct templates, by sha256[:12].
- `scratch/o*.txt`: raw outputs of the read-only checks, with private addresses replaced by labels. The main ones are:
  - `o9`–`o11`: July captures, this computer, host B now, `known_hosts`;
  - `o56`, `o57`, `o61`, `o62`: host B journal (addresses, boots, Ollama versions, GPU, memory);
  - `o64`: the 930-record match.
