"""Bind a fresh signed-remainder gcd/lcm cold image through the complete original artifact reader."""
import hashlib
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
COMPOSER_SHA = "693c466a809a995fee0e68538bfea73d0fc31b5f545fe0524a8e7791e01c63a8"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def bind_build(report_path, binary):
    report_path, binary = Path(report_path).resolve(), Path(binary).resolve()
    build_root = report_path.parent.parent
    top_raw = (build_root / "build.json").read_bytes()
    top = json.loads(top_raw)
    native_raw = report_path.read_bytes()
    native = json.loads(native_raw)
    assert top["status"] == "PASS_COMPLETE_NATIVE_BUILD_ONLY" and top["functions"] == 2719
    assert top["native_build"]["sha256"] == sha(native_raw)
    composer_path = ROOT / "tools/current_runtime/rankn_i64_gcd_lcm_v1/compose.py"
    assert sha(composer_path.read_bytes()) == COMPOSER_SHA
    composer = load(composer_path, "gcd_lcm_signed_complete_source_composer")
    source, admission = composer.compose(Path(top["parent"]["path"]))
    assert admission["functions"] == 2719 and admission["complete_parent_inverse"]
    assert admission["opcode"] == 60040 and admission["complete_old_dispatcher_preserved"]
    assert source == (build_root / "aggregate.hepta").read_bytes()
    assert admission == json.loads((build_root / "source-admission.json").read_bytes())
    assert sha(source) == top["source"]["sha256"] == native["source_sha256"]
    assert binary == report_path.parent / "heptatorch"
    image_sha = sha(binary.read_bytes())
    assert image_sha == top["native"]["sha256"] == native["native_sha256"]
    assert native["functions"] == 2719 and 1 <= native["units_planned"] <= 64
    helper = ROOT / "tools/current_runtime/linker_image16_v1/application_reader.py"
    assert sha(helper.read_bytes()) == "f91c93b10c2456c5d48a1d82a5aaa09617f0da1e92c9a3a4a0bbfd80d4c6b6a2"
    reader = load(helper, "gcd_lcm_signed_complete_native_artifact_reader")
    name = "i64_signed_gcd_lcm2719"
    profile = dict(functions=2719, units=native["units_planned"], prefix="hiagcd",
        source=sha(source), native=image_sha,
        linker="63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68")
    reader.PROFILES[name] = profile
    result = reader.bind(report_path.parent, name)
    assert report_path.read_bytes() == native_raw and (build_root / "build.json").read_bytes() == top_raw
    assert sha(composer_path.read_bytes()) == COMPOSER_SHA
    return dict(result, functions=2719, native_sha256=image_sha, source_sha256=sha(source),
                exact_full_artifact_reader=True, exact_source_reconstructed=True,
                signed_boundary_candidate=True)
