#!/usr/bin/env python3
"""Run exact #120 plus the historical spatial/AD checks on the widened image."""
import argparse
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from project_spatial_small_fma import project

Q120 = "21b6335762348268e627e74220b9c7fb5f78fbd3d4e892289904f745ef6e61c0"
Q117 = "d276d451f2778ed0aca5661a878a2ea08841cec62630098729741acd7c57e44c"
OLD_INSTALL = "7f21f097a758b7c3be10ede0a33ec1c58437dd5fccffc7bbb45b6a24d6c9a6dc"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("repository", "original-small-qualifier", "parent-build", "build", "spatial-base",
                "wheel", "install-report", "output"):
        p.add_argument("--" + key, type=lambda x: Path(x).resolve(), required=True)
    p.add_argument("--mode", type=int, choices=(0, 1), required=True)
    a = p.parse_args()
    if not __debug__:
        p.error("assertions required")
    a.output.mkdir(parents=True, exist_ok=False)
    src, binpath = a.build / "runtime.hepta", a.build / "heptatorch"
    old = a.parent_build / "heptatorch"
    expected = project((a.parent_build / "runtime.hepta").read_bytes())
    assert src.read_bytes() == expected
    for d in (a.parent_build, a.build):
        receipt = json.loads((d / "build.json").read_bytes())
        assert receipt["native_sha256"] == sha((d / "heptatorch").read_bytes())
        assert receipt["source_sha256"] == sha((d / "runtime.hepta").read_bytes())
    oldpin, pin, sourcepin = sha(old.read_bytes()), sha(binpath.read_bytes()), sha(expected)
    source120 = a.original_small_qualifier
    assert sha(source120.read_bytes()) == Q120
    spec = importlib.util.spec_from_file_location("original_small_fma", source120)
    q120 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(q120)
    q120.ELF, q120.SOURCE, q120.parent.ELF = pin, sourcepin, oldpin
    small = q120.run(binpath, old, src, a.wheel, a.install_report, a.mode)

    original = a.repository / "tools/current_runtime/opt_in_conv2d_spatial_fma/qualify.py"
    raw = original.read_bytes()
    assert sha(raw) == Q117
    seam = 'wire.need(actual==expected,"spatial replay changed beyond exact candidate identity")'
    text = raw.decode()
    assert text.count(seam) == 1
    relocations = []

    def verify_receipt(actual, wanted):
        assert actual["oracle"]["install_report_sha256"] == sha(a.install_report.read_bytes())
        assert wanted["oracle"]["install_report_sha256"] == OLD_INSTALL
        compared = copy.deepcopy(actual)
        compared["oracle"]["install_report_sha256"] = OLD_INSTALL
        assert compared == wanted
        relocations.append({"current": actual["oracle"]["install_report_sha256"],
                            "historical": OLD_INSTALL, "field": ["oracle", "install_report_sha256"]})

    ns = {"__name__": "explicit_spatial_guard_widening", "__file__": str(original), "verify_receipt": verify_receipt}
    exec(compile(text.replace(seam, "verify_receipt(actual,expected)"), str(original), "exec"), ns)
    ns.update(ELF=pin, SOURCE=sourcepin)
    with tempfile.TemporaryDirectory(prefix="hepta-small-spatial-") as folder:
        temp = Path(folder)
        spatial = ns["spatial_replay"](binpath, src, a.spatial_base, a.wheel, a.install_report, a.repository, temp)
        mixed = ns["owner_mix"](binpath, a.repository, temp / "mixed", a.mode)
        assert len(relocations) == 1 and len(mixed) == 8
        # This precise 0x337fffff fixture was the old FMA lower-bound refusal.
        # Keep a real refusal on the old image; on the widened image compare
        # every returned word with the actual Torch convolution.
        fma = q120.parent
        for sub in ("before", "after"):
            (temp / sub).mkdir()
        before = fma.wire.stage_executable(temp / "before", fma.wire.pinned_bytes(old, oldpin, fma.wire.ELF_CAP))
        after = fma.wire.stage_executable(temp / "after", fma.wire.pinned_bytes(binpath, pin, fma.wire.ELF_CAP))
        import torch
        changed = []
        for n in (2, 3):
            shapes = ((n, 2, 4, 4), (2, 2, 3, 3), (2,))
            x = bytes.fromhex("ffff7f33") + fma.base.previous.pack_values(shapes[0], 7)[4:]
            raws = (x, *(fma.base.previous.pack_values(s, 9) for s in shapes[1:]))
            tensors = tuple(torch.frombuffer(bytearray(raw), dtype=torch.float32).reshape(shape)
                            for raw, shape in zip(raws, shapes, strict=True))
            expected, kernel = fma.rounding.observe(torch, *tensors)
            assert kernel == "aten::mkldnn_convolution"
            bits = fma.custody.values(expected)
            geom = (*shapes[:2], (1, 1), (0, 0), (1, 1), a.mode)
            fma.prior.measure(before, geom, raws, None, op=128, refusal=10)
            new = fma.prior.measure(after, geom, raws, tuple(expected.shape), op=128)
            assert new["output"] == bits
            changed.append({"batch": n, "old_status": 10, "new_words": expected.numel(),
                            "output_sha256": sha(bits), "native_frames": new["native_frames"]})
    report = {"status": "SCOPED_PASS", "source_sha256": sourcepin, "native_sha256": pin, "mode": a.mode,
              "reference": {k: os.environ.get(k) for k in ("MKL_CBWR", "ONEDNN_MAX_CPU_ISA", "ATEN_CPU_CAPABILITY")},
              "small_fma": small, "spatial_ad": spatial, "mixed": mixed, "old_guard_now_matches_torch": changed,
              "spatial_install_relocation": relocations, "canonical_credit": False}
    (a.output / "qualification.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")


if __name__ == "__main__":
    main()
