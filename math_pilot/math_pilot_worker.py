"""P11 MATH pilot, GPU worker. One role per process, so vLLM's GPU memory is released when it exits.

    python math_pilot_worker.py <role> <workdir>

Producer settings are the ones recorded in the SVAMP/GSM8K/GSM-Hard files (Qwen stops at 512 new
tokens, translators at 768; greedy; max_model_len 4096; bfloat16; eager; no prefix caching; seed 1234).
Before the MATH problems, each role re-runs 5 SVAMP problems from the original run files: the prompt
must tokenize to the recorded length (else the role stops), and the outputs are compared with the
recorded ones (reported, not blocking: greedy kernels can differ across GPUs and vLLM versions).
"""
import datetime as dt
import hashlib
import importlib.util
import json
import os
import sys
import time
from pathlib import Path

ROLES = {
    "gen": dict(model="Qwen/Qwen2.5-7B-Instruct", kind="generator", max_tokens=512),
    "t1": dict(model="deepseek-ai/DeepSeek-Coder-V2-Lite-Instruct", kind="translator", max_tokens=768,
               vram_headroom=1.5),
    "t2": dict(model="zai-org/GLM-4-9B-0414", kind="translator", max_tokens=768),
    "t3": dict(model="Qwen/Qwen2.5-Coder-7B-Instruct", kind="translator", max_tokens=768),
    "t6": dict(model="deepseek-ai/deepseek-coder-6.7b-instruct", kind="translator", max_tokens=768),
}
SETTINGS = dict(temperature=0.0, top_p=1.0, n=1, max_model_len=4096, dtype="bfloat16", enforce_eager=True,
                enable_prefix_caching=False, seed=1234)
VRAM_HEADROOM_GB, UTIL_CEILING = 2.5, 0.96
SHA = {"math50.jsonl": "284297eb906e46cd0bf41b759c968809cdc7bb89bd32497d03e0d480d168ff20",
       "parity_reference.json": "4d49644a937c90f132e315be1a4d0a4b910550051c46376ada0d7e66dcc40918",
       "stage1_lib.py": "d10ca9537839f5be184e11df1f9675b5526339e37e8f9d83f5dc213344f5f88a"}   # LF-normalised


def lf_sha(path):
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def now():
    return dt.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")


def say(*a):
    print(*a, flush=True)


def main(role, work):
    work = Path(work)
    cfg = ROLES[role]
    for f, want in SHA.items():
        got = lf_sha(work / f)
        if got != want:
            raise SystemExit(f"BLOCKED: {f} is not the registered file (sha256 {got[:16]}..., want {want[:16]}...)")
    spec = importlib.util.spec_from_file_location("stage1_lib", work / "stage1_lib.py")
    L1 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(L1)
    assert L1.PROMPT_VERSION == "p1-v1", L1.PROMPT_VERSION
    build = L1.build_gen_messages if cfg["kind"] == "generator" else L1.build_trans_messages
    problems = [json.loads(l) for l in (work / "math50.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    ref = json.loads((work / "parity_reference.json").read_text(encoding="utf-8"))[role]
    assert ref["model"] == cfg["model"], (ref["model"], cfg["model"])
    raw_path = work / "out" / f"raw_{role}_math50.jsonl"
    par_path = work / "out" / f"parity_{role}_math50.json"
    raw_path.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if raw_path.exists():
        for line in raw_path.read_text(encoding="utf-8").splitlines():
            try:
                done.add(json.loads(line)["pid"])
            except Exception:
                pass
    todo = [p for p in problems if p["pid"] not in done]
    say(f"=== {role}: {cfg['model']} | {len(done)} done, {len(todo)} to generate")
    if not todo and par_path.exists() and "output_exact_match" in json.loads(par_path.read_text(encoding="utf-8")):
        say("  nothing to do")
        return

    # ---- 1. prompt rendering: find the mode that reproduces the recorded prompt lengths (CPU) ----
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(cfg["model"], trust_remote_code=True)

    def ids_for(question, mode):
        msgs = build(question)
        if mode == "template_ids":
            ids = tok.apply_chat_template(msgs, add_generation_prompt=True, tokenize=True)
            return list(ids["input_ids"] if isinstance(ids, dict) or hasattr(ids, "keys") else ids)
        text = tok.apply_chat_template(msgs, add_generation_prompt=True, tokenize=False)
        return list(tok(text, add_special_tokens=(mode == "text_plus_special"))["input_ids"])

    modes = ["template_ids", "text_plus_special", "text_only"]
    lengths = {m: [len(ids_for(it["question"], m)) for it in ref["items"]] for m in modes}
    want = [it["prompt_tokens"] for it in ref["items"]]
    match = [m for m in modes if lengths[m] == want]
    parity = {"role": role, "model": cfg["model"], "recorded_prompt_tokens": want, "lengths_by_mode": lengths,
              "mode": match[0] if match else None, "settings": SETTINGS, "max_tokens": cfg["max_tokens"], "ts": now()}
    if not match:
        par_path.write_text(json.dumps(parity, indent=1), encoding="utf-8")
        raise SystemExit(f"BLOCKED: no rendering reproduces the recorded SVAMP prompt lengths {want}: {lengths}")
    mode = match[0]
    say(f"  prompt parity: mode {mode} reproduces the recorded lengths {want}")

    # ---- 2. engine ----
    import torch
    from vllm import LLM, SamplingParams
    import vllm
    try:
        from vllm.inputs import TokensPrompt
    except Exception:
        TokensPrompt = dict
    free, total = (x / 2 ** 30 for x in torch.cuda.mem_get_info())
    if free < 0.85 * total:
        raise SystemExit(f"BLOCKED: only {free:.1f} of {total:.1f} GB free; another process holds the GPU")
    util = max(0.55, min(UTIL_CEILING, (free - cfg.get("vram_headroom", VRAM_HEADROOM_GB)) / total))
    desired = dict(model=cfg["model"], dtype=SETTINGS["dtype"], seed=SETTINGS["seed"], gpu_memory_utilization=util,
                   max_model_len=SETTINGS["max_model_len"], enforce_eager=SETTINGS["enforce_eager"],
                   enable_prefix_caching=SETTINGS["enable_prefix_caching"], trust_remote_code=True,
                   disable_log_stats=True)
    try:
        import dataclasses
        from vllm.engine.arg_utils import EngineArgs
        valid = {f.name for f in dataclasses.fields(EngineArgs)}
        dropped = sorted(set(desired) - valid)
        if dropped:
            say(f"  note: this vLLM has no {dropped}; dropped")
        desired = {k: v for k, v in desired.items() if k in valid}
    except Exception:
        pass
    t0 = time.time()
    say(f"  downloading {cfg['model']} if needed (t1 is about 31 GB, the others 13-19 GB; quiet while it runs)")
    from huggingface_hub import snapshot_download
    snapshot_download(cfg["model"], ignore_patterns=["*.pth", "*.msgpack", "*.h5", "original/*", "*.gguf"])
    say(f"  weights ready after {time.time() - t0:.0f}s; starting the engine")
    t0 = time.time()
    llm = LLM(**desired)
    try:
        achieved = llm.llm_engine.model_config.max_model_len
    except Exception:
        achieved = None
    if achieved is not None and achieved != SETTINGS["max_model_len"]:
        raise SystemExit(f"BLOCKED: max_model_len came up as {achieved}, not {SETTINGS['max_model_len']}")
    say(f"  engine up in {time.time() - t0:.0f}s: vLLM {vllm.__version__}, util {util:.3f}, max_model_len {achieved}")
    sp = SamplingParams(temperature=SETTINGS["temperature"], top_p=SETTINGS["top_p"], n=SETTINGS["n"],
                        max_tokens=cfg["max_tokens"], seed=SETTINGS["seed"])

    def gen(questions):
        prompts = [TokensPrompt(prompt_token_ids=ids_for(q, mode)) for q in questions]
        return llm.generate(prompts, sp, use_tqdm=False)

    # ---- 3. output parity on the 5 SVAMP problems (reported, not blocking) ----
    outs = gen([it["question"] for it in ref["items"]])
    same = [o.outputs[0].text == it["output"] for o, it in zip(outs, ref["items"])]
    parity.update(output_exact_match=sum(same), output_match_by_pid={it["pid"]: s for it, s in zip(ref["items"], same)},
                  vllm=vllm.__version__, torch=torch.__version__, gpu=torch.cuda.get_device_name(0),
                  gpu_memory_utilization=util, achieved_max_model_len=achieved)
    say(f"  output parity: {sum(same)} of {len(same)} SVAMP outputs identical to the July run")

    # ---- 4. the 50 MATH problems ----
    if todo:
        outs = gen([p["question"] for p in todo])
        with open(raw_path, "a", encoding="utf-8", newline="\n") as fh:
            for p, o in zip(todo, outs):
                c = o.outputs[0]
                row = {"pid": p["pid"], "role": role, "model": cfg["model"], "prompt_version": L1.PROMPT_VERSION,
                       "question": p["question"], "gold": p["gold"],
                       "meta": dict(p["meta"], unique_id=p["unique_id"], answer_latex=p["answer_latex"]),
                       "outputs": [c.text], "out_tokens": [len(c.token_ids)], "finish": [c.finish_reason],
                       "prompt_tokens": len(o.prompt_token_ids), "render_mode": mode,
                       "max_model_len": achieved, "vllm": vllm.__version__, "ts": now()}
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")
            fh.flush()
            os.fsync(fh.fileno())
    rows = [json.loads(l) for l in raw_path.read_text(encoding="utf-8").splitlines() if l.strip()]
    parity.update(rows=len(rows), length_stops=sum(r["finish"][0] == "length" for r in rows), finished=now())
    par_path.write_text(json.dumps(parity, indent=1), encoding="utf-8")
    say(f"  wrote {raw_path.name}: {len(rows)} rows, {parity['length_stops']} stopped at {cfg['max_tokens']} tokens")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
