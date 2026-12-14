"""Reuse the complete cold-build reader for explicitly registered successors.

Only profile selection is delegated. The original reader still checks every
source partition, compiler/linker stream, object, stack budget and image byte.
Reading retained bytes does not execute a build or confer runtime acceptance.
"""
import hashlib
import importlib.util
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
REGISTRY = ROOT / "tools/current_runtime/rankn_current/build.py"
READER = ROOT / "tests/rankn_float_arithmetic_v1/check_build.py"
READER_SHA256 = "6fd20e73c2ee895e49ca4cb3bfab54c082be900582de039c159aa727352b4444"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name, raw):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module


def reader_for(profile_name):
    reader_raw = READER.read_bytes()
    if sha(reader_raw) != READER_SHA256:
        raise ValueError("complete original cold-build reader changed")
    registry_raw = REGISTRY.read_bytes()
    registry_sha = sha(registry_raw)
    registry = load(REGISTRY, "frozen_float_profile_registry", registry_raw)
    if profile_name not in registry.PROFILES:
        raise ValueError("unregistered complete source profile: " + profile_name)
    selected = dict(registry.PROFILES[profile_name])
    if "profile_file" not in selected:
        raise ValueError("a frozen standalone profile is required")
    reader = load(READER, "unchanged_complete_build_reader", reader_raw)
    # The original reader includes this identity in its returned receipt.
    reader.PROFILE_SHA256 = selected["profile_sha256"]
    reader.PRODUCTION = (ROOT / selected["profile_file"]).parent

    def profile(inputs):
        inputs.bind(READER, READER_SHA256)
        inputs.bind(REGISTRY, registry_sha)
        path = ROOT / selected["profile_file"]
        fixed = reader.document(inputs.bind(path, selected["profile_sha256"]))
        reader.need(fixed["schema"] == selected["profile_schema"], "selected production schema")
        for field in ("composer_sha256", "source_sha256", "manifest_sha256",
                      "native_sha256", "functions", "units", "name", "prefix"):
            reader.need(fixed[field] == selected[field], "registered complete identity: " + field)
        reader.need(fixed["runtime_qualified"] is False
                    and fixed["full_pytorch_rewrite_complete"] is False,
                    "build profile must not claim numerical or full-system acceptance")
        inputs.bind(ROOT / selected["composer"], fixed["composer_sha256"])
        if "parents_sha256" in fixed:
            inputs.bind(path.parent / "parents.json", fixed["parents_sha256"])
        inputs.bind(ROOT / reader.BUILDER, reader.BUILDER_SHA256)
        inputs.bind(ROOT / reader.INSPECTOR, reader.INSPECTOR_SHA256)
        return fixed

    reader.profile = profile
    return reader


def bind_build(profile_name, report_path, binary):
    reader = reader_for(profile_name)
    result = reader.bind_build(Path(report_path).resolve(strict=True),
                               Path(binary).resolve(strict=True))
    result.update(registered_profile=profile_name,
                  complete_reader_sha256=READER_SHA256,
                  profile_selection_only_delegated=True)
    return result


def check_cold_pair(profile_name, first, second):
    reader = reader_for(profile_name)
    result = reader.check_cold_pair(Path(first).resolve(strict=True),
                                   Path(second).resolve(strict=True))
    result.update(registered_profile=profile_name,
                  complete_reader_sha256=READER_SHA256,
                  profile_selection_only_delegated=True)
    return result
