"""Use the unchanged complete cold-build reader with the classification profile."""
import hashlib
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PRODUCTION = ROOT / "tools/current_runtime/rankn_float_classify_v1"
PROFILE_SHA256 = "f0dd4622d071d6caece30537f1a55d592c5cc33c785eaa28e1a21c0fa3448e12"
SHARED = ROOT / "tests/rankn_float_arithmetic_v1/check_build.py"
SHARED_SHA256 = "6fd20e73c2ee895e49ca4cb3bfab54c082be900582de039c159aa727352b4444"
assert hashlib.sha256(SHARED.read_bytes()).hexdigest() == SHARED_SHA256
spec = importlib.util.spec_from_file_location("float_compare_unchanged_complete_build_reader", SHARED)
shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)


def profile(inputs):
    value = shared.document(inputs.bind(PRODUCTION / "profile.json", PROFILE_SHA256))
    shared.need(value["schema"] == "heptatorch.rankn-float-classify.profile.v1"
        and value["functions"] == 1593 and value["units"] == 30
        and value["complete_parent_inverse"] is True
        and value["runtime_qualified"] is False and value["full_pytorch_rewrite_complete"] is False,
        "fixed classification profile with explicit finite scope")
    inputs.bind(PRODUCTION / "compose.py", value["composer_sha256"])
    inputs.bind(PRODUCTION / "derive.py", value["derivation_sha256"])
    for name, digest in value["hia_sources"].items():
        inputs.bind(PRODUCTION / name, digest)
    inputs.bind(ROOT / shared.BUILDER, shared.BUILDER_SHA256)
    inputs.bind(ROOT / shared.INSPECTOR, shared.INSPECTOR_SHA256)
    inputs.bind(SHARED, SHARED_SHA256)
    return value


shared.profile = profile
shared.PROFILE_SHA256 = PROFILE_SHA256
shared.PRODUCTION = PRODUCTION
bind_build = shared.bind_build
check_cold_pair = shared.check_cold_pair
