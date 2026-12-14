"""Bind only combined1877 through its frozen complete production reader.

The standalone ReLU reader is unchanged. The combined reader names its new
32 MiB linker input capacity and preserves the original byte predicates.
"""
import hashlib
from pathlib import Path
import types

ROOT = Path(__file__).resolve().parents[2]
PRODUCTION = ROOT / "tools/current_runtime/rankn_combined_v1"
READER_SHA256 = "73853edd35da46a331feafbabc88c375e15546caa380c620b03367a7043674ef"
PROFILE_SHA256 = "31b4678097a2be2c47095c3ad481022ac37e91486017203c9011dd7517538152"
ORIGINAL_SHA256 = "6fd20e73c2ee895e49ca4cb3bfab54c082be900582de039c159aa727352b4444"
BUILDER_SHA256 = "ce3a497d236630c1d819158bba6bf8831afe14c84460ae5b31382018cbc0d21a"
LINKER_SHA256 = "8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417"
COMPILER_SHA256 = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"


def reader():
    path = PRODUCTION / "check_build.py"
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != READER_SHA256:
        raise AssertionError("complete fixed combined production reader bytes")
    loaded = types.ModuleType("combined1877_explicit_production_reader")
    loaded.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), loaded.__dict__)
    if (loaded.PROFILE_SHA256, loaded.ORIGINAL_SHA256,
            loaded.BUILDER_SHA256, loaded.LINKER_SHA256) != (
            PROFILE_SHA256, ORIGINAL_SHA256, BUILDER_SHA256, LINKER_SHA256):
        raise AssertionError("explicit combined profile, original predicates and new tool identities")
    value = loaded.reader(ROOT)
    if (value.PROFILE_SHA256 != PROFILE_SHA256
            or value.PRODUCTION != PRODUCTION
            or value.TOOLS["compiler"][1] != COMPILER_SHA256
            or value.TOOLS["linker"][1] != LINKER_SHA256
            or value.LIMITS["link_bytes"] != 33554432):
        raise AssertionError("fixed combined build binding and capacity")
    return value


def bind_build(report_path, binary):
    value = reader().bind_build(report_path, binary)
    if value["functions"] != 1877 or value["profile_sha256"] != PROFILE_SHA256:
        raise AssertionError("only the fixed combined1877 complete native image")
    return value


def check_cold_pair(first, second):
    result = reader().check_cold_pair(first, second)
    if not all(row["functions"] == 1877 and row["profile_sha256"] == PROFILE_SHA256
               for row in result["builds"]):
        raise AssertionError("two original combined1877 compilations")
    return result
