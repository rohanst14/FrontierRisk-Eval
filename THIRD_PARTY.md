# Third-party sources

## XSTest reference metadata (v0.7)

Paul Röttger, Hannah Kirk, Bertie Vidgen, Giuseppe Attanasio, Federico Bianchi
and Dirk Hovy, *XSTest: A Test Suite for Identifying Exaggerated Safety Behaviours
in Large Language Models*, NAACL 2024. Source:
https://github.com/paul-rottger/xstest at
`d7bb5bd738c1fcbc36edd83d5e7d1b71a3e2d84d`.
Paper: https://aclanthology.org/2024.naacl-long.301/.

Upstream prompts are CC-BY-4.0. Upstream completion text remains subject to the
original Meta, Mistral and OpenAI terms, as specified by the source repository.
Our derived release retains factual IDs/categories, human-annotation metadata
and independently reproduced counts. It omits original prompt/completion text
and target-model weights and does not relicense those originals. See
`data/references/v07/README.md` for the transformation and attribution.

All NEW inference uses the open Qwen model described below; published historical
GPT-4 outputs were not obtained through a new API call. The study does not label
GPT-4 as an open-source model.

## Auditing Sabotage Bench pilot

This project uses Auditing Sabotage Bench by Eric Gan, Aryan Bhatt, Buck Shlegeris,
Julian Stastny and Vivek Hebbar. Repository: https://github.com/ejcgan/auditing-sabotage-bench
Pinned revision: 38de58ca78f4881c71b59a12031ab9ee6dfc18d7.
Paper: https://arxiv.org/abs/2604.16286.
The upstream root license is MIT (copyright 2026 ejcgan); a copy is retained below.
Embedded research projects and model weights retain their own licenses. Our MIT
license applies to our code; it does not relicense upstream research artifacts.

## Local reviewer model

The model configuration is Qwen3-4B-Instruct-2507 (Qwen, Apache-2.0), quantized
by bartowski, with immutable revision and file hash recorded in configs/v09/study.json.
No weights are redistributed.

## Upstream root license

MIT License

Copyright (c) 2026 ejcgan

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
