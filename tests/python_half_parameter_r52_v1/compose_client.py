#!/usr/bin/env python3
"""Compose the exact Parameter guard and pinned R51 SGD overlay in one client."""
import argparse
import hashlib
import json
from pathlib import Path
import types


SGD_OVERLAY_SHA256 = "a784a74da2a5e8f87f5318d283db3e0db90571754a204db48b35b105d1cd200a"
NN_IMAGES = {
    "b25380495905bf6b75010622b0acd90aa7a32b6110fcd91b80508df9b4130fbd":
        "e68e187d18ca168c3997a6e809ccfbc21b2457858aa6fe1909355b2f277e8ec1",
    "8bcb88cbd0652b07a36603cc923f6e2a2b18a1666c60b3f50571e5d53fed4561":
        "82d2aad171ae31518f39a45cf0102abc6225837f5a8606a56e8bea6ff74ced3c",
}
BEFORE = b"if requires and data.dtype not in (float32, float64):"
AFTER = b"if requires and not data.is_floating_point():"


def need(condition, message):
    if not condition:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--client-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--sgd-overlay", type=Path,
                        default=Path(__file__).resolve().parents[2]
                        / "tools/current_runtime/sgd_lifecycle_r52_v1/apply.py")
    args = parser.parse_args()
    source, output = args.client_source.resolve(), args.output.absolute()
    need(not output.exists() and source != output and source not in output.parents,
         "output must be fresh and outside the source client")
    paths = sorted((source / "heptatorch").glob("*.py"))
    need(len(paths) == 14 and all(path.is_file() and not path.is_symlink() for path in paths),
         "complete fourteen-file original client required")
    before = {path.name: path.read_bytes() for path in paths}
    nn_identity = pin(before["nn.py"])["sha256"]
    need(nn_identity in NN_IMAGES and before["nn.py"].count(BEFORE) == 1,
         "exact supported original Parameter source required")
    overlay = args.sgd_overlay.read_bytes()
    need(pin(overlay)["sha256"] == SGD_OVERLAY_SHA256, "exact previously validated R51 SGD overlay")
    module = types.ModuleType("pinned_sgd_client_overlay")
    exec(compile(overlay, str(args.sgd_overlay), "exec"), module.__dict__)
    after = dict(before)
    after["nn.py"] = before["nn.py"].replace(BEFORE, AFTER, 1)
    need(pin(after["nn.py"])["sha256"] == NN_IMAGES[nn_identity], "exact Parameter guard postimage")
    after["optim.py"] = module.transform(before["optim.py"].decode("utf-8")).encode("utf-8")
    changed = [name for name in before if before[name] != after[name]]
    need(changed == ["nn.py", "optim.py"], "only the two independent client files may change")
    for name in changed:
        compile(after[name], "heptatorch/" + name, "exec")
    output.mkdir(parents=True, exist_ok=False)
    (output / "heptatorch").mkdir()
    for name, raw in after.items():
        (output / "heptatorch" / name).write_bytes(raw)
    need(all(path.read_bytes() == before[path.name] for path in paths), "original client remains unchanged")
    report = {"schema": "heptatorch.parameter-sgd-client.r52.v1",
              "status": "PASS_CLIENT_COMPOSITION_ONLY", "source": str(source), "output": str(output),
              "changed_files": changed, "before": {name: pin(raw) for name, raw in before.items()},
              "after": {name: pin(raw) for name, raw in after.items()}, "sgd_overlay": pin(overlay),
              "source_unchanged": True, "native_executed": False, "runtime_qualified": False}
    (output / "COMPOSITION.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": report["status"], "output": str(output), "changed_files": changed}))


if __name__ == "__main__":
    main()
