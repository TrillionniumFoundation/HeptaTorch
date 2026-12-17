"""Reversibly consume the complete2831 state-checker relation in original35."""
import ast
import hashlib
from pathlib import Path

RELATIVE = "tests/current_runtime_original35/observer.py"
DOMAIN = "d5886c67acdbc2451a2c4b1534749a353f32795b64a25d135a1d85aba5dd3b2c"
BEFORE = '    state = source_tag(bodies, "init_state", "state_header")\n'
AFTER = '''    actual_owner_tag_path = ROOT / "tools/current_runtime/successor_image16_v1/owner_tag_domain.py"
    inputs.bind(actual_owner_tag_path, "d5886c67acdbc2451a2c4b1534749a353f32795b64a25d135a1d85aba5dd3b2c")
    actual_owner_tag = load(actual_owner_tag_path, "original35_actual2831_owner_tag_relation")
    for dependency in actual_owner_tag.source_paths():
        inputs.bind(dependency)
    owner_tag_proof = actual_owner_tag.prove(
        bodies, inputs.bind(directory / "runtime.hepta", build["source_sha256"]),
        inputs.bind(ROOT / "tools/current_runtime/source/runtime.hepta",
                    "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"),
        inputs.bind)
    require(owner_tag_proof["status"] == "PASS_COMPLETE_SOURCE_TAG_CHECKER_RELATION_ONLY"
            and owner_tag_proof["actual_source_sha256"] == build["source_sha256"]
            and owner_tag_proof["all_original_checker_failures_retained"] is True
            and owner_tag_proof["family_runtime_condition_qualified"] is False
            and owner_tag_proof["original35_qualified"] is False,
            "entire retained tag checker and all actual wrapper paths are explicitly admitted")
    state = source_tag(bodies, "init_state", "ua2019_state_header")
    viewinfo["actual_source_format_checker_relation"] = owner_tag_proof
'''
DEPENDENCY_BEFORE = '                "current_actual_build": directory / "build.json"}\n'
DEPENDENCY_AFTER = '''                "current_actual_build": directory / "build.json",
                "actual_owner_tag_domain": actual_owner_tag_path,
                "actual_owner_tag_guard_interpreter": actual_owner_tag_path.with_name("bounded_guard.py")}\n'''


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("original35 explicit owner tag integration: " + message)


def source_paths():
    return [Path(__file__).absolute(), Path(__file__).with_name("owner_tag_domain.py").absolute(),
            Path(__file__).with_name("bounded_guard.py").absolute()]


def definitions(raw):
    lines = raw.splitlines(keepends=True)
    return {node.name:b"".join(lines[node.lineno-1:node.end_lineno])
            for node in ast.parse(raw).body if isinstance(node, (ast.FunctionDef,ast.ClassDef))}


def derive_observer(raw, rewrite):
    edits = [dict(label="complete retained state-header checker and exhaustive added wrapper relation",
                  before=BEFORE, after=AFTER, count=1),
             dict(label="complete actual tag proof source dependencies", before=DEPENDENCY_BEFORE,
                  after=DEPENDENCY_AFTER, count=1)]
    derived, proof = rewrite.derive(raw, edits, ["configure", "configure.dependency_paths"])
    old,new = definitions(raw), definitions(derived)
    need(old.keys() == new.keys() and {name for name in old if old[name] != new[name]} == {"configure"},
         "only configure changes; every other complete observer body remains identical")
    need(old["source_tag"] == new["source_tag"], "the original producer/checker tag predicate stays byte-identical")
    recovered = derived
    for edit in reversed(edits):
        a,b=edit["after"].encode(),edit["before"].encode()
        need(recovered.count(a)==1, "one complete explicit inverse")
        recovered=recovered.replace(a,b,1)
    need(recovered == raw, "entire prior observer restored with all original Owner and numerical assertions")
    return derived, proof
