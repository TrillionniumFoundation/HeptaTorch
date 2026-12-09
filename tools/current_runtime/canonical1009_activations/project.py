#!/usr/bin/env python3
"""Combine the sealed Hard, Shrink and ELU layout repairs on complete1007.

This source projection grants no numerical qualification. Every changed body
has a complete inverse and both added bodies are exact component definitions.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
import sys

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parent
REPOSITORY = RUNTIME.parents[1]
ENVELOPE = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
PARENT = "1f49120febf66ea28b94efc14d451a6159d516e5d6d773e983305b6feb2756e8"
ANCESTOR972 = "4abdf7a55b1d9d29c07a1ce3551772b704a7136bc6f66eabf03200aaf502e464"
FIXED858 = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
FUNCTIONS = 1009
COMPONENTS = dict(parent="canonical1007_activations", shrink="shrink_layout_f32",
                  elu="parameterized_elu_layout_f32")
CHANGED = ("native_f32_shrink", "native_parameterized_elu_backward",
           "to_original_incoming_describe", "scalar_previous_incoming_mark_preserve_targets")
ADDED = ("native_shrink_output_layout", "native_parameterized_elu_incoming_layout")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("complete1009 source: " + message)


def read(path, expected=None):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path, "canonical physical input")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary single-link source")
    raw = path.read_bytes()
    after = path.lstat()
    identity = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(identity(before) == identity(after), "source changed during read")
    need(expected is None or sha(raw) == expected, "fixed source digest: " + str(path))
    return raw


def contract():
    need(__debug__ and not sys.flags.optimize, "source assertions remain enabled")
    value = json.loads(read(HERE / "source-contract.json"))
    need(value["schema"] == "heptatorch.canonical1009-activations.source-contract.v1"
         and value["parent_sha256"] == PARENT and value["parent_functions"] == 1007
         and value["functions"] == FUNCTIONS and value["changed_functions"] == list(CHANGED)
         and value["added_functions"] == list(ADDED)
         and value["numerical_qualification_transferred"] is False,
         "sealed complete integration contract")
    return value


def module(path, digest, role):
    raw = read(path, digest)
    spec = importlib.util.spec_from_file_location("canonical1009_" + role, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def component(name):
    path = RUNTIME / COMPONENTS[name] / "project.py"
    return module(path, contract()["repository_inputs"][path.relative_to(REPOSITORY).as_posix()], name)


def bodies(raw):
    matches = list(re.finditer(rb"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)\(", raw))
    need(matches and raw[:matches[0].start()] == ENVELOPE, "complete aggregate envelope")
    result = {}
    for i, match in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(raw)
        name = match[1].decode("ascii")
        need(name not in result and raw.find(b"\nend\n", match.start()) + 5 == end,
             "one complete function body: " + name)
        result[name] = raw[match.start():end]
    return result


def once(raw, before, after, label):
    need(before and raw.count(before) == 1, "unique full inverse anchor: " + label)
    return raw.replace(before, after, 1)


def verify_inputs(repository=REPOSITORY):
    need(repository == REPOSITORY, "the actual repository source root")
    locked = contract()
    values = {HERE / "source-contract.json": read(HERE / "source-contract.json")}
    for name in COMPONENTS:
        for path, raw in component(name).verify_inputs().items():
            need(path not in values or values[path] == raw, "consistent component input identity")
            values[path] = raw
    for relative, digest in locked["repository_inputs"].items():
        parsed = PurePosixPath(relative)
        need(not parsed.is_absolute() and str(parsed) == relative
             and parsed.parts and not {".", ".."} & set(parsed.parts), "repository-relative source pin")
        path = REPOSITORY / relative
        raw = read(path, digest)
        need(path not in values or values[path] == raw, "complete source input identity")
        values[path] = raw
    return values


def input_inventory():
    return {str(path): sha(raw) for path, raw in sorted(verify_inputs().items())}


def _assemble(parent):
    need(sha(parent) == PARENT and len(bodies(parent)) == 1007, "complete immutable1007 parent")
    old = bodies(parent)
    p, shrink, elu = (component(name) for name in ("parent", "shrink", "elu"))
    parent1006 = p.recover_parent(parent)
    ancestor = p.parent_module().recover_parent(parent1006)
    need(sha(ancestor) == ANCESTOR972 and p.apply_extension(parent1006) == parent,
         "exact actual1007-to1006-to972 ancestry")
    repaired_shrink = shrink.project(ancestor)
    original_elu = elu.original().apply_extension(ancestor)
    repaired_elu = elu.apply_extension(original_elu)
    shr, el, old_el = bodies(repaired_shrink), bodies(repaired_elu), bodies(original_elu)
    need(old[elu.TARGET] == old_el[elu.TARGET]
         and old[elu.RESERVE] == old_el[elu.RESERVE], "complete original ELU backward/reservation bodies")
    need(once(old[shrink.CHANGED], shrink.OLD_CALL, shrink.NEW_CALL, "Shrink layout") == shr[shrink.CHANGED],
         "the exact independently sealed Shrink forward repair")
    rows = dict(old)
    rows[shrink.CHANGED] = shr[shrink.CHANGED]
    rows[elu.TARGET] = el[elu.TARGET]
    rows[elu.DESCRIBE] = once(old[elu.DESCRIBE], elu.HOOK_BEFORE, elu.HOOK_AFTER, "ELU description")
    rows[elu.RESERVE] = once(old[elu.RESERVE], elu.RESERVE_BEFORE, elu.RESERVE_AFTER, "ELU reservation")
    need(rows[elu.RESERVE] == el[elu.RESERVE], "exact independently sealed owned-contribution reservation")
    rows[shrink.ADDED] = shr[shrink.ADDED]
    rows[elu.HELPER] = el[elu.HELPER]
    need(list(rows)[:-2] == list(old) and tuple(list(rows)[-2:]) == ADDED
         and len(rows) == FUNCTIONS and {name for name in old if old[name] != rows[name]} == set(CHANGED),
         "all1007 names/order and exactly four changed plus two added bodies")
    candidate = ENVELOPE + b"".join(rows.values())
    restored = dict(rows)
    for name in ADDED:
        del restored[name]
    for name in CHANGED:
        restored[name] = old[name]
    need(ENVELOPE + b"".join(restored.values()) == parent, "complete1009-to1007 byte inverse")
    calls = lambda raw: {m[1].decode() for m in re.finditer(rb'call\([^\n]*\) \{"function":"([A-Za-z_][A-Za-z_0-9]*)"\}', raw)}
    need(calls(candidate) - rows.keys() == calls(parent) - old.keys()
         and all(calls(rows[name]) <= rows.keys() for name in ADDED), "all added calls internal; external ABI unchanged")
    return candidate, dict(schema="heptatorch.canonical1009-activations.source.v1",
        status="SOURCE_CHECKED_NATIVE_NOT_RUN", source_sha256=sha(candidate), functions=FUNCTIONS,
        parent_sha256=PARENT, parent_functions=1007, unchanged_parent_functions=1003,
        changed_functions=list(CHANGED), added_functions=list(ADDED),
        changes={name: dict(before_sha256=sha(old[name]), after_sha256=sha(rows[name])) for name in CHANGED},
        additions={name: sha(rows[name]) for name in ADDED},
        shrink_component_sha256=sha(repaired_shrink), elu_component_sha256=sha(repaired_elu),
        original_elu_component_sha256=sha(original_elu),
        all_other_parent_bodies_byte_identical=True, whole_source_inverse_verified=True,
        elu_passthrough_restores_complete_parent_body=True, elu_graph_operation=66,
        native_execution_performed=False, numerical_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)


def recover_parent(candidate):
    locked = contract()
    need(isinstance(candidate, bytes) and sha(candidate) == locked["source_sha256"], "exact sealed1009 source")
    rows = bodies(candidate)
    need(len(rows) == FUNCTIONS and tuple(list(rows)[-2:]) == ADDED, "all1009 bodies and ordered suffix")
    shrink, elu = component("shrink"), component("elu")
    for name in ADDED:
        need(sha(rows[name]) == locked["additions"][name], "complete added body identity")
        del rows[name]
    for name in CHANGED:
        need(sha(rows[name]) == locked["changes"][name]["after_sha256"], "complete changed body identity")
    for name, before, after in (
        (shrink.CHANGED, shrink.OLD_CALL, shrink.NEW_CALL),
        (elu.TARGET, elu.BEFORE, elu.AFTER),
        (elu.DESCRIBE, elu.HOOK_BEFORE, elu.HOOK_AFTER),
        (elu.RESERVE, elu.RESERVE_BEFORE, elu.RESERVE_AFTER),
    ):
        rows[name] = once(rows[name], after, before, name)
        need(sha(rows[name]) == locked["changes"][name]["before_sha256"], "complete predecessor body recovered")
    parent = ENVELOPE + b"".join(rows.values())
    need(sha(parent) == PARENT and len(rows) == 1007, "every original1007 byte recovered")
    return parent


def recover972(candidate):
    parent = recover_parent(candidate)
    p = component("parent")
    original = p.parent_module().recover_parent(p.recover_parent(parent))
    need(sha(original) == ANCESTOR972, "exact complete972 source recovered")
    return original


def apply_extension(parent):
    watched = verify_inputs()
    candidate, proof = _assemble(parent)
    locked = contract()
    need(all(proof[name] == locked[name] for name in ("source_sha256", "changes", "additions")),
         "complete sealed successor and body identities")
    need(recover_parent(candidate) == parent, "public actual-source inverse")
    need(all(read(path) == raw for path, raw in watched.items()), "all source inputs unchanged")
    return candidate


def verify_parent(parent, candidate):
    need(candidate == apply_extension(parent), "complete actual1009 source projection")
    _, proof = _assemble(parent)
    proof.update(source_inputs=input_inventory(), source_contract_sha256=sha(read(HERE / "source-contract.json")))
    return proof


def project(fixed858):
    need(sha(fixed858) == FIXED858, "exact full fixed858 ancestor")
    return apply_extension(component("parent").project(fixed858))


def verify_complete(fixed858, candidate):
    parent = recover_parent(candidate)
    ancestry = component("parent").verify_complete(fixed858, parent)
    proof = verify_parent(parent, candidate)
    need(ancestry["complete_source_inverse_chain_verified"], "full original fixed858-to1007 chain")
    proof.update(inherited1007_source_proof=ancestry, complete_source_inverse_chain_verified=True)
    return proof


def verify(fixed858, candidate):
    return verify_complete(fixed858, candidate)


def predecessor(parent972):
    """Preserve the original Hard1044 actual972 refusal-source contract."""
    return component("parent").predecessor(parent972)


def verify_hard_gate(parent972, candidate):
    need(recover972(candidate) == parent972, "actual complete972 Hard-refusal predecessor")
    return verify_parent(recover_parent(candidate), candidate)


def verify_source(candidate, bind):
    """Successor-admission callback; actual candidate -> exact canonical800."""
    watched = verify_inputs()
    for path, raw in watched.items():
        need(bind(path, sha(raw)) == raw, "complete source binder bytes")
    proof = verify_parent(recover_parent(candidate), candidate)
    ancestry_path = RUNTIME / "portable_ancestry/runtime.py"
    digest = contract()["repository_inputs"][ancestry_path.relative_to(REPOSITORY).as_posix()]
    ancestry = module(ancestry_path, digest, "portable_ancestry")
    canonical, chain = ancestry.verify(recover972(candidate), bind)
    need(chain["whole_actual972_to_original800_source_chain_verified"]
         and chain["numerical_qualification_transferred"] is False, "complete source-only ancestry")
    for path, raw in watched.items():
        need(read(path) == bind(path, sha(raw)) == raw, "all source inputs physically reread")
    proof.update(complete_parent_source_ancestry=chain,
        whole_actual_to_original800_source_chain_verified=True,
        canonical800_source_sha256=sha(canonical), historical_native_PASS_transferred=False)
    return canonical, proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent-source", "fixed858-source", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    args = parser.parse_args()
    parent = read(args.parent_source.resolve(strict=True), PARENT)
    fixed = read(args.fixed858_source.resolve(strict=True), FIXED858)
    candidate = apply_extension(parent)
    proof = verify_complete(fixed, candidate)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(candidate)
    (args.output / "projection.json").write_text(json.dumps(proof, sort_keys=True, indent=2) + "\n")
    subprocess.run([sys.executable, "-I", "-S", "-B", str(RUNTIME / "partition.py"),
        "--runtime", str(args.output / "aggregate.hepta"), "--name", "canonical1009-activations",
        "--prefix", "act1009", "--output", str(args.output / "source")], check=True)
    print(json.dumps(dict(status=proof["status"], source_sha256=sha(candidate), functions=FUNCTIONS)), flush=True)


if __name__ == "__main__":
    main()
