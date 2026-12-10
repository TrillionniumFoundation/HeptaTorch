#!/usr/bin/env python3
"""Compose fixed LogSigmoid, Softsign and Tanhshrink bodies over actual1027."""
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
FIXED858 = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
ENVELOPE = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
BINDINGS = {
    "parent": dict(folder="integrated_activation_f32",
        project="ef1eed66c574a5ba55185081c94b3fe208f03891aaf7d1e5e88c702abd2d41be",
        contract="acbf06618a69f67ffbe24206c067881f76f037c5b7434f4ac15ed015ab672d57",
        source=PARENT, functions=1027),
    "logsigmoid": dict(folder="logsigmoid_f32",
        project="09b799588944625382d0559aeca705d316bd15ae82f032dbbf85a7dbadddb25a",
        contract="75a88c566558e98b204f84917b124bba0465c79b6420c1ebe0c27a991eafba19",
        source="f57a127a2dea80fbb9877dde2a5d7db9d04e7482c5bb33572ed63ca050091864", functions=1029),
    "softsign": dict(folder="softsign_f32",
        project="49e31c2cf6890058f7e2f3173441467dd95e0768d43394bb584c72eb054d67f2",
        contract="663b1efd4b58ff575f040f3bcb6436f22f2772933feb7e8679a6d61c9be10dc9",
        source="d0ed4f25f5ad81f92d6547c53693b2ee44a749fc2e032bf694030cc470ec6793", functions=1034),
    "tanhshrink": dict(folder="tanhshrink_f32",
        project="c465a3ddacfdd27bf203cb6ae4eeffb7bbbb66729b7d2aa82292cbfba223f5f5",
        contract="fa9b743b4eaafdc8e42cec4d67008644c3b305c5819132c99913820f62f7ca67",
        source="01a33335b9fc72a324cba39b204b79ed4f0d588efde0ec27d1af65292f0db3bf", functions=1036),
}
OPERATIONS = ("logsigmoid", "softsign", "tanhshrink")
CHANGED = {"unary", "native_parameterized_elu_unary", "partial_apply_node", "record_body",
           "gradient_direct", "incoming_merge_edge", "to_original_incoming_describe",
           "scalar_previous_incoming_mark_preserve_targets"}
LOCAL = ("project.py", "source_controls.py", "seal.py", "build_pair.py",
         "build-driver-derivation.json", "oracle-contract.json", "component-observers.json",
         "derive_components.py", "observer_controls.py", "freeze_qualification.py",
         "make_specs.py", "run_qualification.py", "probe_negative_fixture.py", "admission.py")
BUILD_DRIVER_PARENT = "313367aaaf4ed6a7b6bd4932cb5eba805c064b9d7d6d3655a98c18e67b2764d3"
_MODULES = {}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("integrated activation source: " + message)


def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(path.is_absolute() and path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode)
         and before.st_nlink == 1, "canonical complete single-link input: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    identity = lambda row: (row.st_dev, row.st_ino, row.st_mode, row.st_size, row.st_mtime_ns, row.st_ctime_ns)
    need(identity(before) == identity(after), "complete input unchanged during read")
    need(expected is None or sha(raw) == expected, "entire input identity: " + str(path))
    return raw


def module(key):
    binding = BINDINGS[key]
    path = RUNTIME / binding["folder"] / "project.py"
    raw = read(path, binding["project"])
    read(path.with_name("source-contract.json"), binding["contract"])
    if key not in _MODULES:
        spec = importlib.util.spec_from_file_location("integrated1052_fixed_" + key, path)
        value = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = value
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
        _MODULES[key] = value
    return _MODULES[key]


def bodies(raw):
    return module("parent").bodies(raw)


def once(raw, before, after):
    need(before and before != after and raw.count(before) == 1, "one complete declared source splice")
    return raw.replace(before, after, 1)


def rename(raw, previous, current):
    before = ("fn " + previous + "(").encode()
    need(raw.startswith(before), "complete named native function")
    return once(raw, before, ("fn " + current + "(").encode())


def prefix(raw, ending):
    need(ending and raw.endswith(ending) and raw.count(ending) == 1, "one exact component hook ending")
    return raw[:-len(ending)]


def identifiers(raw, mapping):
    pattern = rb"[A-Za-z_][A-Za-z_0-9]*"
    tokens = set(re.findall(pattern, raw))
    need(set(mapping) <= tokens and not set(mapping.values()) & tokens
         and len(set(mapping.values())) == len(mapping), "capture-free complete block argument renaming")
    result = re.sub(pattern, lambda item: mapping.get(item[0], item[0]), raw)
    inverse = {value: key for key, value in mapping.items()}
    need(re.sub(pattern, lambda item: inverse.get(item[0], item[0]), result) == raw,
         "whole route byte inverse after block argument renaming")
    return result


def added_functions():
    names = tuple(module("logsigmoid").ADDED)
    names += tuple(sorted(module("softsign").ADDED)) + tuple(sorted(module("tanhshrink").ADDED))
    need(len(names) == len(set(names)), "disjoint complete component additions")
    return names


def function_count():
    return BINDINGS["parent"]["functions"] + len(added_functions())


def aliases(key):
    component = module(key)
    if key == "logsigmoid":
        return dict(component.ALIASES)
    return dict(component.RENAMED)


def helper_names(key):
    return tuple(sorted(set(module(key).ADDED) - set(aliases(key).values())))


def components(parent):
    need(sha(parent) == PARENT and len(bodies(parent)) == BINDINGS["parent"]["functions"],
         "entire actual1027 parent and real function census")
    old1020 = module("parent").recover_parent(parent)
    references = {"logsigmoid": old1020, "softsign": parent, "tanhshrink": parent}
    parts = {key: module(key).apply_extension(references[key]) for key in OPERATIONS}
    for key, raw in parts.items():
        need(sha(raw) == BINDINGS[key]["source"] and len(bodies(raw)) == BINDINGS[key]["functions"],
             "every byte and function of fixed component " + key)
        need(module(key).recover_parent(raw) == references[key],
             "complete independent parent recovery for " + key)
        need(set(module(key).CHANGED) <= CHANGED,
             "every component change has an explicit complete integration route")
    return parts


def simple_hook(key, name):
    found = [row for row in module(key).HOOKS if row[0] == name]
    need(len(found) == 1, "one exact component graph hook")
    return found[0]


def extra_hook(key, name, marker):
    found = [row for row in module(key).EXTRA_HOOKS if row[0] == name and marker in row[1]]
    need(len(found) == 1, "one exact component layout or lifetime hook")
    return found[0]


def shared_sites():
    log, soft, tanh = (module(key) for key in OPERATIONS)
    sites = []

    # Retain all prior direct routes, then add each exact component selector.
    name, before, operation, soft_end = simple_hook("softsign", "gradient_direct")
    _, tanh_before, tanh_operation, tanh_end = simple_hook("tanhshrink", name)
    need(before == tanh_before and operation == tanh_operation, "one common direct-edge site")
    log_before, log_after = log.HOOKS[name][0]
    log_end = b"  direct_edge:bool = bool.or(v11,logsigmoid_direct_or_previous)\n"
    need(once(log_before, b"softplus_or_previous", b"silu_or_previous") == before,
         "exact LogSigmoid direct route rebased over SiLU")
    part = once(prefix(log_after, log_end), b"bool.or(softplus_or_previous,",
                b"bool.or(silu_or_previous,")
    part += once(prefix(soft.addition(operation, soft_end), soft_end),
                 b"bool.or(silu_or_previous,", b"bool.or(logsigmoid_direct_or_previous,")
    part += once(tanh.addition(operation, tanh_end),
                 b"bool.or(silu_or_previous,", b"bool.or(softsign_or_previous,")
    sites.append(("direct-edge-selectors", name, before, part))

    # Tanhshrink deliberately contributes no Saved-input record_body selector.
    name, before, operation, soft_end = simple_hook("softsign", "record_body")
    log_before, log_after = log.HOOKS[name][0]
    log_end = b"  v378:u64 = select(logsigmoid_or_previous,v377,v363)\n"
    need(once(log_before, b"softplus_or_previous", b"silu_or_previous") == before,
         "exact existing Saved-input selector")
    part = once(prefix(log_after, log_end), b"bool.or(softplus_or_previous,",
                b"bool.or(silu_or_previous,")
    part += once(soft.addition(operation, soft_end),
                 b"bool.or(silu_or_previous,", b"bool.or(logsigmoid_or_previous,")
    sites.append(("saved-input-selectors", name, before, part))
    before, after = log.HOOKS[name][1]
    sites.append(("logsigmoid-saved-buffer", name, before, after))

    # LogSigmoid deliberately contributes no Softsign/Tanhshrink ownership selector.
    name, before, operation, soft_end = simple_hook("softsign", "to_original_incoming_describe")
    _, tanh_before, tanh_operation, tanh_end = simple_hook("tanhshrink", name)
    need((before, operation) == (tanh_before, tanh_operation), "same owned contribution site")
    part = prefix(soft.addition(operation, soft_end), soft_end)
    part += once(tanh.addition(operation, tanh_end),
                 b"bool.or(silu_or_previous,", b"bool.or(softsign_or_previous,")
    sites.append(("owned-contribution-selectors", name, before, part))
    _, before, after = extra_hook("tanhshrink", name, b"v24:bool")
    sites.append(("tanhshrink-first-edge-alias", name, before, after))

    # Compose both new layout selectors inside the entire existing SiLU/Leaky route.
    layout_site = [row for row in module("parent").shared_sites()
                   if row[0] == name and b"silu_or_elu_layout" in row[2]]
    need(len(layout_site) == 1, "one complete parent incoming-layout branch")
    log_before, log_after = log.HOOKS[name][0]
    old_layout = once(log_before, layout_site[0][1], layout_site[0][2])
    _, before, soft_after = extra_hook("softsign", name, b"silu_or_elu_layout")
    _, tanh_before, tanh_after = extra_hook("tanhshrink", name, b"silu_or_elu_layout")
    need(before == tanh_before, "same incoming-first inherited layout selector")
    soft_end = b"  silu_or_elu_layout:bool = bool.or(elu_graph_match,softsign_or_silu_layout)\n"
    selected = prefix(soft_after, soft_end) + once(tanh_after,
        b"bool.or(silu_layout_match,tanhshrink_layout_selected)",
        b"bool.or(softsign_or_silu_layout,tanhshrink_layout_selected)")
    extended = once(old_layout, before, selected)
    marker = b'  elu_graph_operation:u64 = const() {"value":66}\n'
    need(log_after.count(marker) == 1, "one original LogSigmoid fallback body")
    point = log_after.index(marker)
    route_prefix, old_route = log_after[:point], log_after[point:]
    mapping = {b"v0": b"lgs", b"v1": b"lgp", b"v2": b"lgt", b"v3": b"lgi",
               b"v8": b"lgd", b"v11": b"lgo", b"v33": b"lgr"}
    need(identifiers(log_before, mapping) == old_route,
         "entire frozen LogSigmoid route is an exact block-argument renaming")
    route_prefix = once(route_prefix,
        b"logsigmoid_prior_route(v0,v1,v2,v3,v8,v11,v33)",
        b"logsigmoid_prior_route(v0,v1,v2,v3,v6,v8,v11,v33)")
    route_prefix = once(route_prefix,
        b"logsigmoid_prior_route(lgs:mutbuf,lgp:u64,lgt:u64,lgi:u64,lgd:u64,lgo:u64,lgr:bool)",
        b"logsigmoid_prior_route(lgs:mutbuf,lgp:u64,lgt:u64,lgi:u64,lgfirst:u64,lgd:u64,lgo:u64,lgr:bool)")
    mapping[b"v6"] = b"lgfirst"
    sites.append(("incoming-layout-composition", name, old_layout,
                  route_prefix + identifiers(extended, mapping)))

    name = "scalar_previous_incoming_mark_preserve_targets"
    _, before, soft_after = extra_hook("softsign", name, b"v63:bool")
    _, tanh_before, tanh_after = extra_hook("tanhshrink", name, b"v63:bool")
    need(before == tanh_before, "same prior graph reservation chain")
    _, log_after = log.HOOKS[name][0]
    log_end = b"  v63:bool = bool.or(logsigmoid_preserve_previous,logsigmoid_preserve_selected)\n"
    soft_end = b"  v63:bool = bool.or(softsign_preserve_previous,softsign_preserve_selected)\n"
    part = once(prefix(log_after, log_end),
                b"bool.or(elu_preserve_previous,softplus_preserve_or_elu)",
                b"bool.or(leaky_preserve_previous,leaky_preserve_selected)")
    part += once(prefix(soft_after, soft_end),
                 b"bool.or(leaky_preserve_previous,leaky_preserve_selected)",
                 b"bool.or(logsigmoid_preserve_previous,logsigmoid_preserve_selected)")
    part += once(tanh_after, b"bool.or(leaky_preserve_previous,leaky_preserve_selected)",
                 b"bool.or(softsign_preserve_previous,softsign_preserve_selected)")
    sites.append(("preserve-target-reservations", name, before, part))
    need(len(sites) == 7 and len({label for label, *_ in sites}) == 7,
         "all seven distinct ownership, layout and lifetime sites")
    return sites


def construct(parent):
    parts = components(parent)
    old = bodies(parent)
    component = {key: bodies(raw) for key, raw in parts.items()}
    added = added_functions()
    need(ENVELOPE + b"".join(old.values()) == parent and not set(old) & set(added),
         "complete parent function order and unused component names")
    rows = dict(old)
    rows["unary"] = component["tanhshrink"]["unary"]
    rows["partial_apply_node"] = component["tanhshrink"]["partial_apply_node"]
    rows["native_parameterized_elu_unary"] = component["logsigmoid"]["native_parameterized_elu_unary"]
    need(all(component[key]["incoming_merge_edge"] == old["incoming_merge_edge"]
             for key in ("logsigmoid", "softsign")), "one independent Tanhshrink merge change")
    rows["incoming_merge_edge"] = component["tanhshrink"]["incoming_merge_edge"]
    for _, name, before, after in shared_sites():
        rows[name] = once(rows[name], before, after)
    extra = {name: component[key][name] for key in OPERATIONS for name in module(key).ADDED}
    # Each fallback retains the complete next wrapper, including the inherited SiLU route.
    extra["logsigmoid_previous_apply_node"] = rename(old["partial_apply_node"],
        "partial_apply_node", "logsigmoid_previous_apply_node")
    extra["softsign_previous_apply_node"] = rename(component["logsigmoid"]["partial_apply_node"],
        "partial_apply_node", "softsign_previous_apply_node")
    extra["tanhshrink_previous_apply_node"] = rename(component["softsign"]["partial_apply_node"],
        "partial_apply_node", "tanhshrink_previous_apply_node")
    extra["tanhshrink_previous_unary"] = rename(component["softsign"]["unary"],
        "unary", "tanhshrink_previous_unary")
    need(extra["softsign_previous_unary"] == rename(old["unary"], "unary", "softsign_previous_unary")
         and extra["logsigmoid_previous_parameterized_unary"] == rename(
             old["native_parameterized_elu_unary"], "native_parameterized_elu_unary",
             "logsigmoid_previous_parameterized_unary"), "two exact untouched parent fallback bodies")
    need(extra["tanhshrink_previous_incoming_merge_edge"] == rename(old["incoming_merge_edge"],
             "incoming_merge_edge", "tanhshrink_previous_incoming_merge_edge"),
         "entire original merge function retained for every non-Tanhshrink second edge")
    for name in added:
        rows[name] = extra[name]
    candidate = ENVELOPE + b"".join(rows.values())
    actual = bodies(candidate)
    need(list(actual) == list(old) + list(added) and len(actual) == function_count()
         and {name for name in old if actual[name] != old[name]} == CHANGED,
         "real complete function census, exact eight shared bodies, and all other parent bytes")
    for key in OPERATIONS:
        need(all(actual[name] == component[key][name] for name in helper_names(key)),
             "every complete native math, buffer and layout helper is unchanged: " + key)
    calls = module("logsigmoid").calls
    need(calls(candidate) - actual.keys() == calls(parent) - old.keys()
         and all(calls(actual[name]) <= actual.keys() for name in CHANGED | set(added)),
         "original external-call domain and complete native internal-call resolution")
    return candidate


def recover_parent(candidate):
    actual = bodies(candidate)
    added = added_functions()
    need(len(actual) == function_count() and tuple(list(actual)[-len(added):]) == added,
         "complete candidate census and exact component suffix order")
    rows = {name: raw for name, raw in actual.items() if name not in added}
    for name, alias in (("unary", "softsign_previous_unary"),
                        ("partial_apply_node", "logsigmoid_previous_apply_node"),
                        ("native_parameterized_elu_unary", "logsigmoid_previous_parameterized_unary"),
                        ("incoming_merge_edge", "tanhshrink_previous_incoming_merge_edge")):
        rows[name] = rename(actual[alias], alias, name)
    for _, name, before, after in reversed(shared_sites()):
        rows[name] = once(rows[name], after, before)
    parent = ENVELOPE + b"".join(rows.values())
    need(sha(parent) == PARENT and construct(parent) == candidate,
         "every original1027 byte and independently reconstructed complete candidate")
    return parent


def contract():
    need(__debug__ and not sys.flags.optimize and sys.version_info[:2] == (3, 12),
         "enabled original assertions and the fixed CPython3.12 driver")
    value = json.loads(read(HERE / "source-contract.json"))
    need(value["schema"] == "heptatorch.integrated-activation1052.source-contract.v1"
         and value["components"] == BINDINGS and value["parent_source_sha256"] == PARENT
         and value["parent_functions"] == BINDINGS["parent"]["functions"]
         and value["functions"] == function_count() and value["added_functions"] == list(added_functions())
         and value["changed_functions"] == sorted(CHANGED) and set(value["local_inputs"]) == set(LOCAL),
         "complete fixed integration contract with derived function census")
    return value


def verify_build_driver(watched):
    original_path = RUNTIME / "integrated_activation_f32/build_pair.py"
    original = read(original_path, BUILD_DRIVER_PARENT)
    watched[original_path] = original
    current = watched[HERE / "build_pair.py"]
    record = json.loads(watched[HERE / "build-driver-derivation.json"])
    expected = [
        ("integrated_activations1027_cold_projection", "integrated_activation1052_cold_projection"),
        ('projection["functions"]==1027', 'projection["functions"]==p.function_count()'),
        ("integrated_activations1027_original_build_admission", "integrated_activation1052_original_build_admission"),
        ('built["functions"]==built["complete_core_bodies_matched"]==1027',
         'built["functions"]==built["complete_core_bodies_matched"]==p.function_count()'),
        ("heptatorch.integrated-activations-f32.two-cold.v1", "heptatorch.integrated-activation1052.two-cold.v1"),
        ('native_sha256=builds[0]["native_sha256"],functions=1027',
         'native_sha256=builds[0]["native_sha256"],functions=p.function_count()'),
    ]
    edits = [dict(before=before, after=after, count=1) for before, after in expected]
    need(record["schema"] == "heptatorch.integrated-activation1052.build-driver-derivation.v1"
         and record["parent_path"] == "tools/current_runtime/integrated_activation_f32/build_pair.py"
         and record["parent_sha256"] == BUILD_DRIVER_PARENT and record["derived_sha256"] == sha(current)
         and record["transforms"] == edits and record["whole_file_inverse"] is True,
         "exact driver derivation retaining all original physical build predicates")
    forward, inverse = original, current
    for before, after in expected:
        forward = once(forward, before.encode(), after.encode())
    for before, after in reversed(expected):
        inverse = once(inverse, after.encode(), before.encode())
    need(forward == current and inverse == original, "whole two-cold producer byte inverse")


def verify_inputs(repository=ROOT):
    need(repository == ROOT, "one actual physical repository")
    watched = {}
    for key, binding in BINDINGS.items():
        inherited = module(key).verify_inputs()
        for name, digest in (("project.py", binding["project"]), ("source-contract.json", binding["contract"])):
            path = RUNTIME / binding["folder"] / name
            inherited[path] = read(path, digest)
        for path, raw in inherited.items():
            need(path not in watched or watched[path] == raw, "one complete identity for each inherited input")
            watched[path] = raw
    for name, digest in contract()["local_inputs"].items():
        watched[HERE / name] = read(HERE / name, digest)
    observers = json.loads(watched[HERE / "component-observers.json"])
    need(set(observers["components"]) == set(OPERATIONS), "all complete original component observer families")
    for key, row in observers["components"].items():
        binding = BINDINGS[key]
        need((row["folder"], row["functions"], row["project_sha256"]) ==
             (binding["folder"], binding["functions"], binding["project"]),
             "all original component observer identities agree with their source")
        paths = [(RUNTIME / row["folder"] / entry["file"], entry["sha256"])
                 for entry in row["roles"].values()]
        paths += [(RUNTIME / row["folder"] / name, digest) for name, digest in row["data_inputs"].items()]
        for path, digest in paths:
            raw = read(path, digest)
            need(path not in watched or watched[path] == raw, "single complete original observer identity")
            watched[path] = raw
    for name, digest in observers["shared_execution"].items():
        path = RUNTIME / "activation_matrix_execution" / name
        raw = read(path, digest)
        need(path not in watched or watched[path] == raw, "single complete original supervisor identity")
        watched[path] = raw
    watched[HERE / "source-contract.json"] = read(HERE / "source-contract.json")
    verify_build_driver(watched)
    return watched


def apply_extension(parent):
    candidate = construct(parent)
    need(sha(candidate) == contract()["source_sha256"], "entire sealed integrated HIA source")
    return candidate


def verify_parent(parent, candidate):
    need(construct(parent) == candidate and recover_parent(candidate) == parent,
         "independent complete forward and inverse integration")
    need(sha(candidate) == contract()["source_sha256"], "sealed complete source identity")
    parts = components(parent)
    old, actual = bodies(parent), bodies(candidate)
    helpers = {key: {name: sha(actual[name]) for name in helper_names(key)} for key in OPERATIONS}
    return dict(schema="heptatorch.integrated-activation1052.source-proof.v1", status="PASS_SOURCE_ONLY",
        source_sha256=sha(candidate), functions=len(actual), parent_source_sha256=PARENT,
        parent_functions=len(old), original_functions_unchanged=sum(old[name] == actual[name] for name in old),
        added_functions=list(added_functions()), changed_functions=sorted(CHANGED),
        changed_original_function_sha256={name: sha(old[name]) for name in sorted(CHANGED)},
        changed_integrated_function_sha256={name: sha(actual[name]) for name in sorted(CHANGED)},
        added_function_sha256={name: sha(actual[name]) for name in added_functions()},
        complete_parent_byte_inverse=True, complete_original_function_order_preserved=True,
        component_source_sha256={key: sha(raw) for key, raw in parts.items()},
        component_helper_body_sha256=helpers, every_component_math_buffer_and_layout_body_byte_identical=True,
        shared_sites=[dict(label=label, function=name, before_sha256=sha(before), after_sha256=sha(after))
                      for label, name, before, after in shared_sites()],
        partial_apply_wrapper_order=[73, 72, 71, 69, 70, "unchanged_original1009"],
        tanhshrink_first_edge_seed_alias_preserved=True, tanhshrink_second_edge_owned_contribution_preserved=True,
        tanhshrink_saved_hidden_tanh_contract_unchanged=True, logsigmoid_saved_buffer_contract_unchanged=True,
        tanhshrink_second_edge_merge_body_byte_identical=True,
        incoming_route_first_edge_zero_parameter_carried_explicitly=True,
        original_external_call_domain_unchanged=True, native_execution_performed=False,
        numerical_qualification_transferred=False, historical_native_PASS_transferred=False,
        full_pytorch_rewrite_complete=False)


def export_components(candidate):
    parent = recover_parent(candidate)
    verify_parent(parent, candidate)
    return {"parent": parent, **components(parent)}


def project(fixed858):
    need(sha(fixed858) == FIXED858, "complete fixed858 source")
    return apply_extension(module("parent").project(fixed858))


def verify_complete(fixed858, candidate):
    parent = recover_parent(candidate)
    exports = {"parent": parent, **components(parent)}
    proofs = {key: module(key).verify_complete(fixed858, raw) for key, raw in exports.items()}
    need(all(proof["complete_source_inverse_chain_verified"] for proof in proofs.values()),
         "all independent component export chains recover complete fixed858")
    result = verify_parent(parent, candidate)
    result.update(component_source_proofs=proofs, complete_source_inverse_chain_verified=True)
    return result


def verify_source(candidate, bind):
    watched = verify_inputs()
    for path, raw in watched.items():
        need(bind(path, sha(raw)) == raw, "complete physically bound integration input")
    exports = export_components(candidate)
    original800, proofs = None, {}
    for key, raw in exports.items():
        original, proof = module(key).verify_source(raw, bind)
        need(proof["whole_actual_to_original800_source_chain_verified"]
             and proof["source_sha256"] == BINDINGS[key]["source"], "complete original800 component ancestry")
        need(original800 is None or original800 == original, "same entire original800 through every component")
        original800, proofs[key] = original, proof
    for path, raw in watched.items():
        need(read(path) == bind(path, sha(raw)) == raw, "all complete source inputs unchanged")
    result = verify_parent(exports["parent"], candidate)
    result.update(component_source_proofs=proofs, whole_actual_to_original800_source_chain_verified=True,
                  canonical800_source_sha256=sha(original800))
    return original800, result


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
        "--runtime", str(args.output / "aggregate.hepta"), "--name", "integrated-activation1052",
        "--prefix", "activation1052", "--output", str(args.output / "source")], check=True)
    need(all(read(path) == raw for path, raw in watched.items()), "all projection inputs unchanged")
    print(json.dumps(dict(status=proof["status"], source_sha256=sha(candidate), functions=len(bodies(candidate)))), flush=True)


if __name__ == "__main__":
    main()
