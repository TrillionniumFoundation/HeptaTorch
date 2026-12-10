#!/usr/bin/env python3
"""Compose exact LogSigmoid1029 into the complete native activation1027 source."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import subprocess
import sys

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parent
ROOT = RUNTIME.parents[1]
PARENT = "43ac7a862950364431fa48dac5147676fdb6288b46a213d805499672dc45b5e4"
SOFTPLUS = "241bdef757c0a1c7785c841ec648190a4d8f779bbb18f13231c55051b71234dc"
FIXED858 = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
FUNCTIONS = 1036
ENVELOPE = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
BINDINGS = {
    "integrated": dict(folder="integrated_activation_f32", functions=1027, source=PARENT,
        project="ef1eed66c574a5ba55185081c94b3fe208f03891aaf7d1e5e88c702abd2d41be",
        contract="acbf06618a69f67ffbe24206c067881f76f037c5b7434f4ac15ed015ab672d57"),
    "logsigmoid": dict(folder="logsigmoid_f32", functions=1029,
        source="f57a127a2dea80fbb9877dde2a5d7db9d04e7482c5bb33572ed63ca050091864",
        project="09b799588944625382d0559aeca705d316bd15ae82f032dbbf85a7dbadddb25a",
        contract="75a88c566558e98b204f84917b124bba0465c79b6420c1ebe0c27a991eafba19"),
}
CHANGED = {"native_parameterized_elu_unary", "partial_apply_node", "record_body",
           "gradient_direct", "to_original_incoming_describe",
           "scalar_previous_incoming_mark_preserve_targets"}
ADDED = ("logsigmoid_previous_parameterized_unary", "logsigmoid_previous_apply_node",
         "native_f32_logsigmoid", "native_f32_logsigmoid_backward",
         "native_logsigmoid_buffer_word", "native_logsigmoid_output_word",
         "native_logsigmoid_backward_word", "native_logsigmoid_incoming_axis_order",
         "native_logsigmoid_incoming_layout")
LOCAL = ("project.py", "source_controls.py", "build_pair.py", "seal.py", "README.md")
_MODULES = {}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("integrated LogSigmoid source: " + message)


def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(path.is_absolute() and path.resolve(strict=True) == path
         and stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "canonical single-link complete input " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    key = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(key(before) == key(after), "complete input unchanged during read")
    need(expected is None or sha(raw) == expected, "complete source identity " + str(path))
    return raw


def module(key):
    binding = BINDINGS[key]
    path = RUNTIME / binding["folder"] / "project.py"
    raw = read(path, binding["project"])
    read(path.with_name("source-contract.json"), binding["contract"])
    if key not in _MODULES:
        spec = importlib.util.spec_from_file_location("integrated_logsigmoid_exact_" + key, path)
        value = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = value
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
        _MODULES[key] = value
    return _MODULES[key]


def bodies(raw):
    return module("integrated").bodies(raw)


def once(raw, before, after):
    need(before and before != after and raw.count(before) == 1,
         "one exact complete source splice")
    return raw.replace(before, after, 1)


def components(parent):
    need(sha(parent) == PARENT and len(bodies(parent)) == 1027, "complete frozen1027 parent")
    integrated, logsigmoid = module("integrated"), module("logsigmoid")
    softplus = integrated.recover_parent(parent)
    need(sha(softplus) == SOFTPLUS, "same exact original Softplus1020 ancestor")
    source = logsigmoid.apply_extension(softplus)
    need(sha(source) == BINDINGS["logsigmoid"]["source"]
         and len(bodies(source)) == 1029 and logsigmoid.recover_parent(source) == softplus,
         "entire corrected LogSigmoid1029 and its independent source inverse")
    return softplus, source


def shared_sites():
    logsigmoid = module("logsigmoid")
    sites = []
    for name in ("record_body", "gradient_direct"):
        for before, after in logsigmoid.HOOKS[name]:
            # The1027 route already includes SiLU. Extend that last predicate;
            # retain every original input, graph guard and saved-buffer branch.
            sites.append((name, before.replace(b"softplus_or_previous", b"silu_or_previous"),
                          after.replace(b"softplus_or_previous", b"silu_or_previous")))
    before = b"  v63:bool = bool.or(leaky_preserve_previous,leaky_preserve_selected)\n"
    original, after = logsigmoid.HOOKS["scalar_previous_incoming_mark_preserve_targets"][0]
    need(original == b"  v63:bool = bool.or(elu_preserve_previous,softplus_preserve_or_elu)\n",
         "complete original LogSigmoid reservation splice")
    after = once(after, b"bool.or(elu_preserve_previous,softplus_preserve_or_elu)",
                 b"bool.or(leaky_preserve_previous,leaky_preserve_selected)")
    sites.append(("scalar_previous_incoming_mark_preserve_targets", before, after))

    # Add graph71 before the existing SiLU/Softplus/Leaky layout dispatch. Only
    # values crossing the new block boundary are renamed; existing blocks and
    # every old layout implementation stay intact.
    matching = [after for name, old, after in module("integrated").shared_sites()
                if name == "to_original_incoming_describe" and b"block leaky_layout(" in after]
    need(len(matching) == 1, "one original integrated incoming-layout branch")
    old, dispatch = logsigmoid.HOOKS["to_original_incoming_describe"][0]
    branch = b"  branch elu_graph_match elu_layout(v0,v1) elu_passthrough(v0,v1,v2,v3,v8,v11,v33)\n"
    need(old.endswith(branch), "complete original ELU and Softplus routing predicates")
    route = old[:-len(branch)] + matching[0].split(b"block leaky_layout(", 1)[0]
    need(route.endswith(b"leaky_existing(v0,v1,v2,v3,v8,v11,v33,silu_or_elu_layout)\n"),
         "complete original1027 route before the first block")
    boundary = b"block logsigmoid_prior_route(lgs:mutbuf,lgp:u64,lgt:u64,lgi:u64,lgd:u64,lgo:u64,lgr:bool)\n"
    need(dispatch.count(boundary) == 1, "exact declared LogSigmoid block arguments")
    prefix = dispatch.split(boundary, 1)[0] + boundary
    mapping = {b"v0": b"lgs", b"v1": b"lgp", b"v2": b"lgt", b"v3": b"lgi",
               b"v8": b"lgd", b"v11": b"lgo", b"v33": b"lgr"}
    renamed = re.sub(rb"\bv(?:0|1|2|3|8|11|33)\b", lambda match: mapping[match[0]], route)
    need(all(name not in re.findall(rb"\bv[0-9]+\b", renamed) for name in mapping),
         "all seven cross-block values explicitly rebound")
    sites.append(("to_original_incoming_describe", route, prefix + renamed))
    return sites


def construct(parent):
    softplus, logsigmoid_source = components(parent)
    old, supplied = bodies(parent), bodies(logsigmoid_source)
    need(ENVELOPE + b"".join(old.values()) == parent and not set(old) & set(ADDED),
         "complete original order and no private-name collision")
    rows = dict(old)
    logsigmoid = module("logsigmoid")
    for previous, alias in logsigmoid.ALIASES:
        rows[previous] = supplied[previous]
    for name, before, after in shared_sites():
        rows[name] = once(rows[name], before, after)
    for name in ADDED:
        aliases = {alias: previous for previous, alias in logsigmoid.ALIASES}
        rows[name] = logsigmoid.rename(old[aliases[name]], aliases[name], name) if name in aliases else supplied[name]
    source = ENVELOPE + b"".join(rows.values())
    need(list(rows) == list(old) + list(ADDED) and len(rows) == FUNCTIONS
         and {name for name in old if rows[name] != old[name]} == CHANGED,
         "six changed1027 functions, nine appended roles and1021 unchanged bodies")
    need(all(rows[name] == supplied[name] for name in ADDED[2:]),
         "all seven complete LogSigmoid math and layout helpers preserved")
    need(all(sha(rows[name]) == digest for name, digest in logsigmoid.LIFECYCLE.items()),
         "complete original saved-buffer lifetime and transaction functions")
    need(logsigmoid.calls(source) - rows.keys() == logsigmoid.calls(parent) - old.keys()
         and all(logsigmoid.calls(rows[name]) <= rows.keys() for name in CHANGED | set(ADDED)),
         "complete internal resolution and unchanged external call domain")
    return source


def recover_parent(candidate):
    rows = bodies(candidate)
    need(len(rows) == FUNCTIONS and tuple(list(rows)[-len(ADDED):]) == ADDED,
         "complete1036 census and original appended order")
    parent_rows = {name: raw for name, raw in rows.items() if name not in ADDED}
    logsigmoid = module("logsigmoid")
    for previous, alias in logsigmoid.ALIASES:
        parent_rows[previous] = logsigmoid.rename(rows[alias], alias, previous)
    for name, before, after in reversed(shared_sites()):
        parent_rows[name] = once(parent_rows[name], after, before)
    parent = ENVELOPE + b"".join(parent_rows.values())
    need(sha(parent) == PARENT and construct(parent) == candidate,
         "whole1027 byte inverse and complete independent reconstruction")
    return parent


def contract():
    need(__debug__ and not sys.flags.optimize, "all source assertions enabled")
    value = json.loads(read(HERE / "source-contract.json"))
    need(value["schema"] == "heptatorch.integrated-logsigmoid-f32.source-contract.v1"
         and value["parent_source_sha256"] == PARENT and value["parent_functions"] == 1027
         and value["functions"] == FUNCTIONS and value["components"] == BINDINGS
         and value["changed_functions"] == sorted(CHANGED) and value["added_functions"] == list(ADDED)
         and set(value["local_inputs"]) == set(LOCAL), "complete fixed integration contract")
    return value


def verify_inputs(repository=ROOT):
    need(repository == ROOT, "one physical repository")
    watched = {}
    for key, binding in BINDINGS.items():
        for path, raw in module(key).verify_inputs().items():
            need(path not in watched or watched[path] == raw, "one immutable shared source identity")
            watched[path] = raw
    for name, digest in contract()["local_inputs"].items():
        watched[HERE / name] = read(HERE / name, digest)
    watched[HERE / "source-contract.json"] = read(HERE / "source-contract.json")
    return watched


def apply_extension(parent):
    candidate = construct(parent)
    need(sha(candidate) == contract()["source_sha256"], "entire sealed1036 source")
    return candidate


def verify_parent(parent, candidate):
    need(construct(parent) == candidate and recover_parent(candidate) == parent
         and sha(candidate) == contract()["source_sha256"], "both complete source directions and seal")
    return dict(schema="heptatorch.integrated-logsigmoid-f32.source-proof.v1", status="PASS_SOURCE_ONLY",
        parent_source_sha256=PARENT, source_sha256=sha(candidate), functions=FUNCTIONS,
        parent_functions=1027, original_functions_unchanged=1021,
        changed_functions=sorted(CHANGED), added_functions=list(ADDED),
        component_source_sha256={key: binding["source"] for key, binding in BINDINGS.items()},
        complete_parent_byte_inverse=True, complete_original_function_order_preserved=True,
        exact_component_math_bodies_preserved=True, partial_apply_wrapper_order=[71, 69, 70, "original1009"],
        saved_input_and_buffer_slots=[280, 288], graph71_direct_gradient_retained=True,
        all_original_epoch_live_nonempty_parent_guards_preserved=True,
        numerical_qualification_transferred=False, native_execution_performed=False,
        full_pytorch_rewrite_complete=False)


def project(fixed858):
    need(sha(fixed858) == FIXED858, "complete original fixed858 source")
    return apply_extension(module("integrated").project(fixed858))


def verify_complete(fixed858, candidate):
    parent = recover_parent(candidate)
    softplus, logsigmoid_source = components(parent)
    proofs = {"integrated": module("integrated").verify_complete(fixed858, parent),
              "logsigmoid": module("logsigmoid").verify_complete(fixed858, logsigmoid_source)}
    need(all(row["complete_source_inverse_chain_verified"] for row in proofs.values()),
         "both full independent original858 component chains")
    result = verify_parent(parent, candidate)
    result.update(component_source_proofs=proofs, complete_source_inverse_chain_verified=True)
    return result


def verify_source(candidate, bind):
    watched = verify_inputs()
    for path, raw in watched.items():
        need(bind(path, sha(raw)) == raw, "complete physically bound integration input")
    parent = recover_parent(candidate)
    softplus, logsigmoid_source = components(parent)
    canonical, old = module("integrated").verify_source(parent, bind)
    other, new = module("logsigmoid").verify_source(logsigmoid_source, bind)
    need(canonical == other and old["whole_actual_to_original800_source_chain_verified"]
         and new["whole_actual_to_original800_source_chain_verified"], "same whole original800 ancestry")
    for path, raw in watched.items():
        need(read(path) == bind(path, sha(raw)) == raw, "all original and new inputs unchanged")
    result = verify_parent(parent, candidate)
    result.update(component_source_proofs=dict(integrated=old, logsigmoid=new),
        whole_actual_to_original800_source_chain_verified=True, canonical800_source_sha256=sha(canonical))
    return canonical, result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent-source", "fixed858-source", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    watched = verify_inputs()
    parent = read(args.parent_source.resolve(strict=True), PARENT)
    fixed = read(args.fixed858_source.resolve(strict=True), FIXED858)
    candidate = apply_extension(parent)
    proof = verify_complete(fixed, candidate)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(candidate)
    (args.output / "projection.json").write_text(json.dumps(proof, sort_keys=True, indent=2) + "\n")
    subprocess.run([sys.executable, "-I", "-S", "-B", str(RUNTIME / "partition.py"),
        "--runtime", str(args.output / "aggregate.hepta"), "--name", "integrated-logsigmoid-f32",
        "--prefix", "activations1036", "--output", str(args.output / "source")], check=True)
    need(all(read(path) == raw for path, raw in watched.items()), "complete integration inputs unchanged")
    print(json.dumps(dict(status=proof["status"], source_sha256=sha(candidate), functions=FUNCTIONS)), flush=True)


if __name__ == "__main__":
    main()
