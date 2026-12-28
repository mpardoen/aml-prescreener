# Local drafting models for a 12 GB GPU and for a 24-48 GB bank server

Research date: 2026-11-12. Desk research only, nothing was run on the test machine.

Labels: **[V]** = verified in the cited source. **[I]** = inferred or calculated by me, not stated by any source. **[E]** = a third-party estimate, not a measurement.

Method caveat: web pages were read through a summarising fetch tool. Model-card facts (licence, layers, KV heads) were cross-checked against the raw `config.json` and the Hugging Face API where I could. Ollama library pages show tag sizes but often no licence, so licences come from the Hugging Face cards.

---

## 1. Summary and shortlist

1. Two small open models fit 12 GB with a 32k context at 4-bit: **Gemma 4 12B** (`gemma4:12b`) and **Qwen3.5-9B** (`qwen3.5:9b`). gpt-oss-20b needs some CPU spill. Ministral 3 14B does not fit at 32k. All are Apache 2.0.
2. Swedish evidence: on EuroEval's Swedish leaderboard (lower is better) Gemma-4-12B-it scores 1.82, Qwen3.5-9B 2.01, gpt-oss-20b (medium) 2.03, Ministral-3-14B-Instruct 2.16 [V]. The tasks are short, so this says nothing direct about 25k-token Swedish legal drafting. The scores overlap within their error margins.
3. No source gave a measured tokens-per-second figure or 25k-token prompt time for any shortlisted model on this GPU. Speeds below are proxies or estimates. A hands-on test is required.
4. Ollama's `format` JSON-schema option is documented. Known problems with Qwen3.5 (format ignored when thinking is off, issue #14645) were closed in 2026-07, and "structured outputs on thinking models now apply in a single pass" shipped in v0.34.4. The current release is v0.40.16 (2026-11-09). Re-test on the installed version.
5. For a 24-48 GB server: **Gemma-4-31B**, **Qwen3.6-27B / Qwen3.8-27B** and **Gemma-4-26B-A4B** (MoE). On 24 GB the 27-31B dense models are tight at 32k; 48 GB is comfortable.

**Shortlist, 12 GB**
- **Gemma 4 12B Q4 (`gemma4:12b`)**: best Swedish score of the group, small KV cache from sliding-window attention (if Ollama allocates it that way, see section 2), 256K context, Apache 2.0. Weak point: new model, less field experience with Ollama.
- **Qwen3.5-9B Q4 (`qwen3.5:9b`)**: smallest memory footprint (about 1 GB KV cache at 32k) and the only candidate with published long-context scores (AA-LCR 63.0, LongBench v2 55.2). Swedish score is lower than Gemma 4 12B. Thinks by default, which interacts with JSON output.
- **Fallbacks:** Gemma-4-E4B (2.21) or Qwen3.5-4B (2.33) if speed is a problem. gpt-oss-20b is a possible third option if CPU-spill speed is acceptable.

**Shortlist, 24-48 GB**
- **Gemma-4-31B-it**: 1.62 on Swedish EuroEval, 19-20 GB in Ollama. Fits 48 GB comfortably, 24 GB barely.
- **Qwen3.6-27B** (1.55, best open model in the table I read) and **Qwen3.8-27B** (1.59). About 18 GB in Ollama; hybrid attention keeps KV small (about 2 GB at 32k).
- **Gemma-4-26B-A4B (MoE, 4B active)**: 1.79, 16-19 GB. Likely much faster per token than the dense models [I].

---

## 2. Comparison table

EuroEval = Swedish "generative" leaderboard rank score, lower is better (section 3.0). KV = KV cache for a 32,768-token context at f16, my calculation from `config.json` [I]. Weights = size shown on the Ollama library page [V].

| Model | Ollama tag | Params | Released | Weights (Ollama) | KV at 32k f16 [I] | Fits 12 GB at 32k? | Max ctx | Licence | EuroEval Swedish |
|---|---|---|---|---|---|---|---|---|---|
| Gemma 4 12B | `gemma4:12b` | 11.95B | 2026-05/06 (HF repo created 2026-05-23; EuroEval date 2026-06-03) | 7.7-8.0 GB | about 0.9 GB if the sliding-window cache is window-sized | Yes, about 9-10 GB total [I] | 256K | Apache 2.0 | 1.82 (rank 8) |
| Qwen3.5-9B | `qwen3.5:9b` | 9B (10B with vision) | 2026-02-27 | 6.6-7.6 GB | about 1.1 GB | Yes, about 8-9 GB [I] | 262K | Apache 2.0 | 2.01 (rank 9) |
| Ministral-3-14B | `ministral-3:14b` | 14B (13.5B LM + 0.4B vision) | 2025-12-02 | 9.1 GB | 5.4 GB | No (about 14.5 GB plus buffers) | 256K | Apache 2.0 | 2.16 (rank 12) |
| Ministral-3-8B | `ministral-3:8b` | 8B | 2025-12-02 | 6.0 GB | 4.6 GB | Marginal (about 10.6 GB plus buffers) [I] | 256K | Apache 2.0 | 2.18 (rank 12) |
| gpt-oss-20b | `gpt-oss:20b` | about 21B total, MoE | 2025-08 | 14 GB | about 0.8 GB | No: about 2+ GB of weights on CPU | 128K | Apache 2.0 | 2.03 (medium), 2.14 (low), 2.51 (high) |
| Gemma-4-E4B | `gemma4:e4b` | about 8B incl. embeddings | 2026-04-02 | 6.6-9.5 GB | not computed | Yes | 128K | Apache 2.0 | 2.21 |
| Qwen3.5-4B | `qwen3.5:4b` | 4.7B | 2026-02-27 | 3.3-4.0 GB | not computed | Yes | 262K | Apache 2.0 | 2.33 |
| Gemma-4-31B-it | `gemma4:31b` | 31B | 2026-03/04 | 19-20 GB | about 3.5 GB | No (24-48 GB class) | 256K | Apache 2.0 | 1.62 (rank 5) |
| Gemma-4-26B-A4B | `gemma4:26b` | 25.8B, 4B active | 2026-03/04 | 16-19 GB | about 0.9 GB | No (24-48 GB class) | 256K | Apache 2.0 | 1.79 (rank 7) |
| Qwen3.6-27B | `qwen3.6:27b` | 27.8B | 2026-04-22 | 18-19 GB | about 2.1 GB | No (24-48 GB class) | 262K | Apache 2.0 | 1.55 (rank 4) |
| Qwen3.8-27B | `qwen3.8:27b` | 27.8B | 2026-08-13 | 18 GB | about 2.1 GB | No (24-48 GB class) | 262K | Apache 2.0 | 1.59 (rank 5) |
| Qwen3.5-35B-A3B | `qwen3.5:35b` | 35B, 3B active | 2026-02-25 | 22 GB | about 0.7 GB | No (24 GB, tight) | 262K | Apache 2.0 | 1.67 (rank 6) |
| Nemotron-3-Nano-30B-A3B | `nemotron-3-nano:30b` | about 31B, 3B active | 2025-12-04 | not read | not computed | No | 262K | NVIDIA Open Model License (custom, terms not read) | 1.94-1.99 |

Rejected: Phi-4 14B (`phi4`), because EuroEval lists its context as 16,384 tokens [V], below the 25k prompt. Mistral-Small-3.2-24B (Apache 2.0, EuroEval 1.81, released 2025-06) is a possible 24 GB candidate; I did not compute its KV cache. Release dates marked by month ranges come from Hugging Face repo creation and EuroEval date fields, not from announcements.

**KV arithmetic [I].** Bytes per token per layer = KV heads x head_dim x 2 (K and V) x 2 bytes (f16). All layer, head and window values are from the `config.json` files linked in section 3.
- Qwen3.5-9B: 32 layers, every fourth is full attention = 8 layers, 4 KV heads, head_dim 256. 4x256x2x2 = 4,096 B x 8 = 32 KB/token, so 32,768 tokens = 1.07 GB. The other 24 layers are linear attention (Gated DeltaNet) with a fixed-size state.
- Gemma 4 12B: 48 layers, 8 full-attention (1 global KV head, head_dim 512) and 40 sliding (window 1,024; 8 KV heads, head_dim 256). Full layers: 8 x 32,768 x 2,048 B = 0.54 GB. Sliding layers if the cache is window-sized: 40 x 1,024 x 8,192 B = 0.34 GB. Total about 0.9 GB. If the engine instead allocates the full context for sliding layers, it is 40 x 32,768 x 8,192 B = 10.7 GB and the model would not fit. I could not verify how Ollama allocates this cache; measure with `ollama ps`. The config also sets `attention_k_eq_v: true`, which might halve the global-layer cache if exploited.
- Ministral-3-14B: 40 layers, 8 KV heads, head_dim 128, no sliding window: 40 x 4,096 B = 160 KB/token = 5.4 GB at 32k (2.7 GB with a q8_0 cache). 9.1 + 5.4 = 14.5 GB. Ministral-3-8B: 34 layers = 4.6 GB.
- gpt-oss-20b: 24 layers alternating sliding (window 128) and full; 8 KV heads, head_dim 64 = 2,048 B per layer-token. 12 full layers x 32,768 x 2,048 B = 0.8 GB.
- Gemma-4-31B: 60 layers; 10 full (4 global KV heads x 512) = 2.7 GB; 50 sliding (16 KV heads x 256, window 1,024) = 0.84 GB. Total about 3.5 GB.
- Qwen3.6-27B / 3.8-27B: 64 layers, 16 full-attention, 4 KV heads, head_dim 256 = 64 KB/token = 2.1 GB.
- Gemma-4-26B-A4B: 30 layers, 5 full (2 global KV heads x 512) = 0.67 GB; 25 sliding = 0.21 GB.
- Qwen3.5-35B-A3B: 40 layers, 10 full, 2 KV heads, head_dim 256 = 0.67 GB.
- On top of weights and KV, expect a compute buffer of a few hundred MB to 1+ GB [I]; no source measured it for these models.
- The embedding model (about 2.5 GB) uses the remaining headroom on 12 GB. Unload it (`keep_alive: 0`) before drafting, or run embeddings on CPU.

---

## 3. Per-model notes with sources

### 3.0 Swedish evidence: EuroEval (applies to all models)
- Source: EuroEval Swedish generative leaderboard, https://euroeval.com/leaderboards/Monolingual/swedish/ . The page is a JavaScript app; I read the table from its bundled data file (`https://euroeval.com/assets/swedish_generative-Bwu1d78D.js`, fetched 2026-11-12). The table has per-task columns (sentiment, NER, linguistic acceptability, reading comprehension, summarisation, knowledge, common-sense reasoning, European values). "Rank score" is the sort column and lower is better, judging by the table order; I did not find the formula [I].
- The evaluated models are the original Hugging Face weights (BF16/FP8), not Ollama 4-bit GGUF files. Quantisation loss is not measured here.
- These tasks are short-context. They do not test 25k-token faithfulness or legal text. I found no Swedish legal-domain benchmark.
- Values read from the table [V]: Qwen3.6-27B-FP8 1.55; Qwen3.8-27B 1.59; gemma-4-31B-it 1.62; Qwen3.5-35B-A3B-FP8 1.67; gemma-4-26B-A4B-it 1.79; Mistral-Small-3.2-24B 1.81; gemma-4-12B-it 1.82; gpt-oss-120b 1.86; gemma-3-27b-it 1.88; Nemotron-3-Nano-30B-A3B 1.94 (BF16) and 1.99 (FP8); Qwen3.5-9B 2.01; gpt-oss-20b medium 2.03; gemma-3-12b-it 2.03; Ministral-3-14B-Instruct 2.16; Ministral-3-8B-Instruct 2.18; Gemma-4-E4B-it 2.21; Qwen3.5-4B 2.33; Ministral-3-14B-Reasoning 2.41. Hosted references: gpt-5.4-mini (medium) 1.61, claude-haiku-4-5 2.04. The table shows plus/minus values of roughly 0.1-0.2, so Gemma-4-12B (1.82 +/- 0.12) and Qwen3.5-9B (2.01 +/- 0.20) overlap.
- Publisher language claims: Gemma 4 "Out-of-the-box support for 35+ languages, pre-trained on 140+ languages" (https://huggingface.co/google/gemma-4-12b-it) [V]. Qwen3.5 "Expanded support to 201 languages and dialects"; Swedish is not named (https://huggingface.co/Qwen/Qwen3.5-9B) [V]. The Ministral 3 card lists 11 languages and Swedish is not among them (https://huggingface.co/mistralai/Ministral-3-14B-Instruct-2512) [V], yet it scores 2.16-2.18 on Swedish EuroEval, so absence from the list does not mean failure.
- Long-context multilingual: ONERULER (https://arxiv.org/abs/2503.01996) covers 26 languages and reports "a widening performance gap between low- and high-resource languages as context length increases from 8K to 128K tokens" [V, abstract]. I could not confirm that Swedish is included or find scores for these models.

### 3.1 Gemma 4 12B (shortlist, 12 GB)
- Google DeepMind. Hugging Face repo created 2026-05-23; EuroEval lists 2026-06-03. 11.95B parameters, "encoder-free", 48 layers, sliding window 1,024, global layers with unified keys and values. https://huggingface.co/google/gemma-4-12b-it [V]. The repo class is named "Gemma4Unified" in `config.json`.
- Ollama: `gemma4:12b`, 7.7-8.0 GB, 256K context, text and image input. https://ollama.com/library/gemma4 [V]. The page does not say which quantisation the tag is [not verified]; Q4_K_M is the usual default.
- Context: 256K stated. Model-card long-context score, MRCR v2 8-needle at 128k: 12B 43.4%, 31B 66.4%, 26B-A4B 44.1%, E4B 25.4%, Gemma 3 27B 13.5% [V]. This is a retrieval test at 128k, not a 25k faithfulness test.
- Licence: the card says Apache 2.0 and links https://ai.google.dev/gemma/docs/gemma_4_license . That page is the Apache License, Version 2.0, with no field-of-use restrictions [V]. This differs from the custom licence of earlier Gemma versions; do not assume the old terms.
- Structured output: the Ollama page does not mention structured output, only native function calling [V]. A tutorial shows `gemma4:e4b` with the `format` JSON schema without reported problems (https://towardsdatascience.com/structured-output-with-local-llms) [secondary, snippet only]. Thinking is enabled by `<|think|>` at the start of the system prompt; with thinking off, models other than E2B/E4B still emit an empty thought block [V, Ollama page].
- Speed: no measurement found. willitrunai estimates about 34 tok/s on a 4070 SUPER with a 5.7 s time-to-first-token, but its page is inconsistent (it says Q4_K_M needs 15.6 GB while Ollama lists 7.7 GB) [E, low trust]: https://willitrunai.com/can-run/gemma-4-12b-on-rtx-4070-super-12gb . A dense 12B should land between the Qwen3 8B and 14B proxies in section 5 [I].

### 3.2 Qwen3.5-9B (shortlist, 12 GB)
- Alibaba Qwen, 2026-02-27 (HF created). 9B parameters (10B with vision encoder), 32 layers in a 3:1 mix of Gated DeltaNet (linear attention) and Gated Attention. Context 262,144 native, extensible to 1,010,000. Apache 2.0. https://huggingface.co/Qwen/Qwen3.5-9B [V]
- Ollama: `qwen3.5:9b` (also `latest`), 6.6-7.6 GB, 256K. https://ollama.com/library/qwen3.5 [V]
- Long context: the card reports AA-LCR 63.0 and LongBench v2 55.2 for the 9B [V]. These are the only long-context scores I found for a 12 GB-class candidate; I did not check what context lengths those benchmarks use. Whether Ollama's runtime handles the recurrent state efficiently (prompt caching, speed) is not verified.
- Thinking: on by default; `enable_thinking: false` via chat template kwargs turns it off; `/think` and `/nothink` are not supported [V]. The card's sampling advice contradicts itself for non-thinking reasoning tasks [V].
- Structured output: Ollama issue #14645 "format is ignored when think is disabled for qwen3.5 series" was reported against v0.17.6 with `qwen3.5:35b-a3b` and closed as completed 2026-07-07 [V, GitHub API]: https://github.com/ollama/ollama/issues/14645 . Issue #14493 (Qwen 3.5 27B tool calling non-functional, repetition penalties silently ignored) is still open [V]: https://github.com/ollama/ollama/issues/14493 . Tool calling is not needed here, but "penalties silently ignored" may matter if the card's presence_penalty advice is applied through Ollama [I]. A third-party report says `qwen3.5:9b` often returns only reasoning text (https://github.com/zeroclaw-labs/zeroclaw/issues/3079) [secondary, status unknown].
- Swedish: EuroEval 2.01 (9B), 2.33 (4B), 2.99 (0.8B) [V]. No Swedish-specific evidence beyond that.
- Speed: estimate of 73 tok/s decode and 2.6 s time-to-first-token at 32k on a 4070 SUPER, Q4_K_M, about 9.8 GB VRAM [E]: https://willitrunai.com/de/can-run/qwen-3.5-9b-on-rtx-4070-super-12gb . No measurement found.

### 3.3 Ministral 3 14B and 8B (considered, not shortlisted)
- Mistral AI. Paper listed 2026-01-13; models dated 2025-12-02 on EuroEval. 14B = 13.5B language model + 0.4B vision encoder. 256K context. Apache 2.0 (the card adds a "must not" clause about infringing third-party rights). https://huggingface.co/mistralai/Ministral-3-14B-Instruct-2512 [V]. Ollama `ministral-3:14b` 9.1 GB, `ministral-3:8b` 6.0 GB: https://ollama.com/library/ministral-3 [V].
- The 14B does not fit at 32k (KV arithmetic, section 2). The 8B is marginal. A full-attention dense architecture without sliding window gives the largest KV cache of the group.
- The card recommends a temperature below 0.1 for production and advertises "native function calling and JSON outputting" [V].
- EuroEval Swedish: 14B Instruct 2.16, 8B Instruct 2.18 [V], weaker than Gemma 4 12B.

### 3.4 gpt-oss-20b (considered, third option)
- OpenAI, released 2025-08-05 (HF created). Apache 2.0. Ollama `gpt-oss:20b` 14 GB, 128K context. https://ollama.com/library/gpt-oss [V]. 24 layers alternating sliding window 128 and full attention, 8 KV heads, head_dim 64: https://huggingface.co/openai/gpt-oss-20b/raw/main/config.json [V].
- 14 GB of weights exceed 12 GB, so Ollama will offload part of the model to CPU [I]. The KV cache is small. No source measured the speed with spill.
- Reasoning effort levels exist; EuroEval Swedish scores vary with level: 2.14 low, 2.03 medium, 2.51 high [V]. Higher reasoning scored worse.
- Structured output: the Ollama page lists structured outputs among capabilities [V]. A 2025 blog documents format-enforcement problems with gpt-oss in Ollama (https://www.glukhov.org/post/2025/10/ollama-gpt-oss-structured-output-issues/) [secondary, not re-tested, probably predates the v0.34.4 fix]. Issue #10929 (invalid JSON with thinking plus structured output) closed 2026-09-22 [V].

### 3.5 Smaller fallbacks and rejects
- Gemma-4-E4B (`gemma4:e4b`, 2026-04-02, Apache 2.0): EuroEval 2.21; MRCR 128k 25.4% [V]. Qwen3.5-4B (`qwen3.5:4b`): EuroEval 2.33 [V].
- Rejected: Phi-4 14B (context 16,384 in the EuroEval table), Llama 3.1 8B (2.39, old), OLMo-3 7B (2.94), Nemotron-3-Nano-4B (3.05) [V, EuroEval table].

### 3.6 Gemma-4-31B-it (shortlist, 24-48 GB)
- HF repo created 2026-03-11, EuroEval date 2026-04-02. 60 layers, 256K context, Apache 2.0 [V: https://huggingface.co/google/gemma-4-31B-it/raw/main/config.json and HF API]. Ollama `gemma4:31b` 19-20 GB [V].
- MRCR v2 8-needle at 128k: 66.4% [V, from the 12B card]. EuroEval Swedish 1.62 [V].
- Fit: 19-20 GB weights plus about 3.5 GB KV at 32k is 23-24 GB before compute buffers, too tight for 24 GB at 32k [I]. A 48 GB GPU holds it with room for longer context or parallel requests.
- Ollama's default context is 32k at 24-48 GiB VRAM [V, https://docs.ollama.com/context-length].

### 3.7 Qwen3.6-27B and Qwen3.8-27B (shortlist, 24-48 GB)
- Qwen3.6-27B: HF created 2026-04-21, Apache 2.0, `qwen3.6:27b` 18-19 GB, 256K. Qwen3.8-27B: HF created 2026-08-05, EuroEval date 2026-08-13, Apache 2.0, `qwen3.8:27b` 18 GB, 256K, thinking on by default. https://huggingface.co/Qwen/Qwen3.8-27B , https://ollama.com/library/qwen3.8 , https://ollama.com/library/qwen3.6 [V].
- Same hybrid architecture as Qwen3.5 (64 layers, 16 full-attention, 4 KV heads): about 2.1 GB KV at 32k, so about 20 GB in total. Fits 24 GB with modest headroom [I].
- EuroEval Swedish: 3.6 = 1.55 (rank 4, best open model in the table), 3.8 = 1.59 [V]. The Qwen3.8 card reports no long-context benchmarks [V].
- The Qwen3.5-family structured-output bugs in Ollama (section 3.2) may or may not apply identically; test.

### 3.8 MoE options: Gemma-4-26B-A4B, Qwen3.5-35B-A3B, Nemotron
- Gemma-4-26B-A4B: 128 experts, 8 per token, about 4B active; `gemma4:26b` 16-19 GB; EuroEval 1.79; MRCR 128k 44.1% [V]. About 0.9 GB KV at 32k [I]. Likely the best speed-per-quality choice on a 24 GB card [I, no measurement].
- Qwen3.5-35B-A3B: `qwen3.5:35b` 22 GB; EuroEval 1.67 (FP8) [V]. Little room on 24 GB.
- Nemotron-3-Nano-30B-A3B: EuroEval 1.94 / 1.99, 262K context. Licence is the custom "NVIDIA Open Model License" (https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-nemotron-open-model-license/). I did not read the terms; flag for legal review before any bank use [not verified].

### 3.9 Licence summary
Every shortlisted model is Apache 2.0 per the Hugging Face API (`license: apache-2.0`) and, for Gemma 4, per the licence page itself. Apache 2.0 allows commercial use, requires keeping the licence and notices on redistribution, and ends patent licences for someone who sues over patent infringement by the work [V: https://ai.google.dev/gemma/docs/gemma_4_license ; model cards above]. Among the models considered only Nemotron is custom. Mistral-Small-3.2, gpt-oss and Ministral 3 are also Apache 2.0 [V, HF API]. This is not legal advice; the bank's counsel should review.

---

## 4. Ollama notes

Latest release found: v0.40.16, published 2026-11-09 (https://api.github.com/repos/ollama/ollama/releases/latest). Docs read 2026-11-12.

- **Default context.** "< 24 GiB VRAM: 4k context", "24-48 GiB VRAM: 32k context", ">= 48 GiB VRAM: 256k context" [V, https://docs.ollama.com/context-length]. A 12 GB card therefore defaults to 4k, far below a 25k prompt.
- **Setting it.** Server-wide with `OLLAMA_CONTEXT_LENGTH` (the docs example uses 64000) or the app slider. Per request with `options: {"num_ctx": ...}` [V, https://docs.ollama.com/faq]. One third-party source says the OpenAI-compatible `/v1` endpoint ignores per-request `num_ctx` [secondary, not verified]; use native `/api/chat` or the server variable.
- **Memory scaling.** Larger context needs more memory; with parallel requests "Required RAM will scale by `OLLAMA_NUM_PARALLEL` * `OLLAMA_CONTEXT_LENGTH`" [V, FAQ]. Use `OLLAMA_NUM_PARALLEL=1` on the 12 GB machine [I].
- **Prompt longer than the context.** Neither the context page nor the FAQ says what happens [V: not documented]. Community reports say the prompt is truncated with no API error and the server logs "truncating input prompt" with `limit` and `prompt` values (e.g. https://community.crewai.com/t/ollama-and-max-tokens-etc/2310). The log level differs between reports (WARN in some, DEBUG in others), so the message may not show at default verbosity [secondary]. Practical consequence: check `prompt_eval_count` in each response and fail the run if it is at or near `num_ctx`.
- **Flash attention and KV cache type.** `OLLAMA_FLASH_ATTENTION=1` forces flash attention on. `OLLAMA_KV_CACHE_TYPE` defaults to `f16`; cache quantisation applies when flash attention is enabled and is global for all models [V, FAQ]. A q8_0 cache would roughly halve the KV figures above. No source measured its effect on JSON or long-context quality for these models.
- **Structured outputs.** Put a JSON schema object in `format` (not a string); `format: "json"` is plain JSON mode. The same works via the OpenAI-compatible API with `response_format`. The docs also recommend including the schema in the prompt and using a low temperature such as 0. "Ollama's cloud currently does not support structured outputs." [V, https://docs.ollama.com/capabilities/structured-outputs]. That page says nothing about thinking models.
- **Structured output plus thinking.** Issue #10929 "Ollama produces invalid JSON when using thinking mode with structured output" closed 2026-09-22. The v0.34.4 release note says "Structured outputs on thinking models now apply in a single pass, making them faster and more reliable." [V: https://api.github.com/repos/ollama/ollama/releases/tags/v0.34.4 and the issue API]. Issue #14645 (Qwen3.5, format ignored when thinking disabled) closed 2026-07-07 [V]. I did not check which release holds each fix; install the current one and re-test.
- **What schema constraints do and do not give.** Grammar-constrained decoding guarantees valid structure, not correct content. That is my reading of the mechanism, not a quote [I]. A citation id can be a valid string and still be wrong; check ids in code.
- **Unloading the embedding model.** `keep_alive` accepts durations, seconds or `0` ("unload the model immediately after generating a response"); the API parameter overrides `OLLAMA_KEEP_ALIVE` [V, FAQ].

---

## 5. What could not be established; what only a hands-on test shows

Not established from sources:
- Any measured decode speed or 25k-token prompt-processing time for Gemma 4 12B, Qwen3.5-9B or gpt-oss-20b on a 4070 SUPER under Ollama. Only proxies exist. Hardware Corner (updated March 2026, runtime not stated, 4070 SUPER, Q4_K GGUF), decode / prompt-processing tokens per second [V: https://www.hardware-corner.net/gpu-llm-benchmarks/rtx-4070-super/]: Qwen3 8B 75.4 / 4,321.7 at 4k, 56.2 / 2,525.8 at 16k, 42.2 / 1,595.7 at 32k. Qwen3 14B 45.5 / 2,522.2 at 4k, 37.2 / 1,578.1 at 16k, 32k not measured. A 25k prompt at about 1,600 tok/s would take roughly 15 s [I, estimate]; the shortlisted models may be faster or slower.
- How Ollama's Gemma 4 and Qwen3.5 runtimes allocate KV memory (sliding-window handling, recurrent state), so real VRAM at 32k is unknown. Use `ollama ps` and `nvidia-smi`.
- Quality loss from 4-bit quantisation. EuroEval used full-precision or FP8 weights.
- Faithfulness at 20k+ tokens for these small models. The only numbers are MRCR 128k retrieval (Gemma 4 card) and AA-LCR / LongBench v2 (Qwen3.5-9B card). General evidence is the RULER finding that "almost all models fall below the threshold before reaching the claimed context lengths" and that larger models degrade less (https://arxiv.org/html/2404.06654v3, older models, read from search-result abstract). No benchmark combining Swedish legal text, a long evidence pack and a JSON schema was found.
- Swedish legal-text comprehension. EuroEval measures general Swedish tasks only.
- Whether current Ollama handles `format` plus thinking correctly for Qwen3.5 and Gemma 4 on this prompt; fix versions not checked individually.
- Nemotron licence terms (not read); EuroEval rank-score formula and the meaning of its plus/minus values.

Only a hands-on test shows:
- Real VRAM at 32k, whether anything spills to CPU, speed, and time to first token on a 25k prompt.
- Whether constrained decoding truncates, loops or leaves empty fields, per model, with thinking on and off.
- Whether recommendations, scores and citations match the hosted model and a human reviewer on known cases; whether the model invents source ids or misses evidence in the middle of the prompt.
- Quality of Swedish quotes and paraphrases of provisions.

---

## 6. Suggested test order for the 12 GB machine

0. Update Ollama to the current release. Set `OLLAMA_CONTEXT_LENGTH=32768`, `OLLAMA_NUM_PARALLEL=1`, `OLLAMA_FLASH_ATTENTION=1`. Unload the embedding model before each run. For every run, log `prompt_eval_count`, `eval_count`, timings, `ollama ps` and peak `nvidia-smi`.
1. `gemma4:12b`, thinking off, `format` set to the project schema, temperature 0, one 25k-token prompt. Check VRAM fit, no truncation (`prompt_eval_count` about 25k), valid JSON, speed.
2. `qwen3.5:9b`, thinking off, same prompt. Then thinking on with `format` (the known problem area). Compare JSON validity and time.
3. Run both on the same 20-30 existing evaluation alerts; compare against the hosted model's output with the project's own scoring and citation checks.
4. If either spills to CPU or is too slow, try `OLLAMA_KV_CACHE_TYPE=q8_0` and re-check quality; then fall back to `gemma4:e4b` or `qwen3.5:4b`.
5. Only then try `gpt-oss:20b` (spill expected; low then medium reasoning) and `ministral-3:8b` for comparison. Skip `ministral-3:14b` unless a CPU-spill run is acceptable.
6. For the bank-side server, repeat steps 1-3 with `gemma4:31b`, `qwen3.6:27b` or `qwen3.8:27b`, and `gemma4:26b` on a 24 GB or 48 GB card, with `num_ctx` 32768 and 65536.

## Source list (main)
- Ollama docs: https://docs.ollama.com/context-length , https://docs.ollama.com/faq , https://docs.ollama.com/capabilities/structured-outputs
- Ollama library: https://ollama.com/library/gemma4 , https://ollama.com/library/qwen3.5 , https://ollama.com/library/qwen3.6 , https://ollama.com/library/qwen3.8 , https://ollama.com/library/ministral-3 , https://ollama.com/library/gpt-oss
- Ollama releases and issues: https://api.github.com/repos/ollama/ollama/releases/latest , https://api.github.com/repos/ollama/ollama/releases/tags/v0.34.4 , https://github.com/ollama/ollama/issues/14645 , https://github.com/ollama/ollama/issues/14493 , https://github.com/ollama/ollama/issues/10929
- Model cards and configs: https://huggingface.co/google/gemma-4-12b-it , https://huggingface.co/google/gemma-4-31B-it , https://huggingface.co/google/gemma-4-26B-A4B-it , https://huggingface.co/Qwen/Qwen3.5-9B , https://huggingface.co/Qwen/Qwen3.6-27B , https://huggingface.co/Qwen/Qwen3.8-27B , https://huggingface.co/Qwen/Qwen3.5-35B-A3B , https://huggingface.co/mistralai/Ministral-3-14B-Instruct-2512 , https://huggingface.co/mistralai/Ministral-3-8B-Instruct-2512 , https://huggingface.co/openai/gpt-oss-20b , https://huggingface.co/nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-BF16
- Licence: https://ai.google.dev/gemma/docs/gemma_4_license
- EuroEval Swedish: https://euroeval.com/leaderboards/Monolingual/swedish/
- Speed proxies: https://www.hardware-corner.net/gpu-llm-benchmarks/rtx-4070-super/ , https://willitrunai.com/can-run/gemma-4-12b-on-rtx-4070-super-12gb , https://willitrunai.com/de/can-run/qwen-3.5-9b-on-rtx-4070-super-12gb
- Long context: https://arxiv.org/abs/2503.01996 (ONERULER), https://arxiv.org/html/2404.06654v3 (RULER)
