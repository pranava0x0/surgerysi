# Local scoring on Apple silicon

These models score text only. There is no listener, daemon or model server. The [C++ process](score.cpp) loads one verified file, uses its tokenizer, scores only allowed next-letter tokens, and clears the context before every prompt. The [Python runner](local_eval.py) uses the embedded chat template, disables thinking and repeats the first item as a consistency check. The runner skips completed model-item-condition triples on a restart. Do not mix checkpoints or prompts in one working directory.

| Publisher and model | GGUF text weights | SHA-256 |
|---|---|---|
| [NVIDIA Nemotron 3 Nano 4B](https://huggingface.co/nvidia/NVIDIA-Nemotron-3-Nano-4B-GGUF/tree/ba223d14e45525f7fae81db77ea8cabeb2fc6c25) | NVIDIA-Nemotron3-Nano-4B-Q4_K_M.gguf | `be5d9a656a51922f24f1f09a759cebb694e1f5d9728bf0ef9f8c972c5a0b5ef2` |
| [Google Gemma 4 E4B](https://huggingface.co/google/gemma-4-E4B-it-qat-q4_0-gguf/tree/4b4a2c1d584be7264f87aac328a1bc739ce81b6c) | gemma-4-E4B_q4_0-it.gguf | `676c35070db6dbe52f93e9c864ee0fba4eddea94b9c875d9cb10daff453fbaee` |

E4B is Google's effective-size designation. The two architectures and quantization methods differ. The 12B model is a separate checkpoint. We excluded the optional visual projector.

The 29-summary quiz defaults to the shortened public examples. For a historical replication, first follow the [original quiz extraction steps](models.md#reproduce) through the digest check and keep `AISURGERY_ORIGINAL_QUIZ` set for the local run. Original responses use `-alarms.jsonl`. Shortened examples use `-alarms-short.jsonl` and have no published scores. The later FDA descriptions are a separate input.

## One command

On Apple silicon with the Xcode command line tools, Python 3.11, NumPy and Jinja2, run `python3 -B reports/screening/replay.py /tmp/ss-replication --later` from the repository root with a new output path. The [runner](replay.py) downloads the two publisher files and the pinned llama.cpp arm64 package and headers, verifies checksums and compiles the local scorer. The optional `--later` adds all 23 FDA reports. The [22-item sensitivity analysis](later.md) uses the last column of the output. Other columns retain the broader 23-item reference. No model service or network inference runs. After the job, run `python3 -B reports/screening/later.py /tmp/ss-replication` to print those scores. Keep the scratch directory private. Delete it after reviewing the aggregates if no longer needed.

## Manual preparation

Use the same `work` directory as [the comparison](models.md). Download the two named files under the publishers’ terms into it as `nvidia.gguf` and `google.gguf`. Verify each digest with `shasum -a 256`. Both files together occupy 7.99 GB. Only one model is loaded at a time. Use Python 3.11 with Jinja2 and NumPy. From the project root, compile against [llama.cpp b13718](https://github.com/ggml-org/llama.cpp/releases/tag/b13718). Our macOS arm64 tarball SHA-256 was `51e7cdb802fd2cf885bee0ef85ae0af97c4d39527b25d0cc19825ac86fbfd852`. Extract it outside the repository. Set `lib` to the absolute directory containing libllama.dylib and `src` to the matching source checkout.

~~~sh
clang++ -O2 -std=c++17 -I"$src/include" -I"$src/ggml/include" -L"$lib" -Wl,-rpath,"$lib" reports/screening/score.cpp -lllama -o "$work/score"
export PYTHONPATH=research
for m in nvidia google
do
  for phase in scene other
  do
    for condition in question choices
    do
      python3 -B reports/screening/local_eval.py "$work" "$m" "$phase" "$condition" || exit 1
    done
  done
  python3 -B reports/screening/local_eval.py "$work" "$m" alarms question || exit 1
done
~~~

The scene phase covers 111 generated scene items. The other phase covers the remaining 121. The alarms phase covers 29 short device examples with three answer positions each. Each model has its own output. The `--limit` switch permits a small check before a full local run.
