#!/usr/bin/env python3
"""Combine three immutable activation projections over the exact canonical972 source."""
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
REPOSITORY = RUNTIME.parents[1]
ENVELOPE = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
PARENT = "4abdf7a55b1d9d29c07a1ce3551772b704a7136bc6f66eabf03200aaf502e464"
FIXED858 = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
BASE_PROJECT = "b036dbdc143d4cbd0fed69f48a0564dbf0d5e0618fae19acd74166ec9b2e25d6"
FUNCTIONS = 1006
COMPONENTS = {
    "hard": dict(directory="hard_sigmoid_swish_f32", functions=978,
        project_sha256="3dc0499457522d93d7187d4652f04d26f031a3ff54ed68a33ec506e6d246212b",
        contract_sha256="58bfcd4be8f3321f48861f6469e97d038d78a7e0b993e4f80e1d3f318675f7c4",
        source_sha256="c0321ac4e9c03f3bd9be5b36c454b4fa94d7cbe15137e3f9fb67d9480e339cfe"),
    "elu": dict(directory="parameterized_elu_f32", functions=994,
        project_sha256="10cf83440e9a39cca46a2de36436be015bd1dc22edb3ad666670cd837faa2366",
        contract_sha256="3c29f0db980eaea8012dd9a2551908e10f743e9774b23b58969ab0cbe01a1922",
        source_sha256="05fb69d8a2ef9e863b9af659fe2acc55a0bdd7746091d4b491543e24f97cfe4d"),
    "shrink": dict(directory="shrink_activations_f32", functions=978,
        project_sha256="36d38c101eac8598ac2573849a77dd5248c3e0721d02c04d0478df2566ee28c6",
        contract_sha256="9cde30500493760d59d4a852f787187bf73ceeb140bf441c7e77279ee7dfa499",
        source_sha256="3eaee2fc7653afa2b36b67a8cfd90c1b98d1324074dbadd8b05fc9966f9a4d54"),
}
CHANGED = {"command", "unary", "native_parameterized_threshold_unary", "partial_apply_node",
           "record_body", "gradient_direct", "to_original_incoming_describe"}
ALIAS_ROUTES = {
    "shrink_previous_apply_node": ("hard", "partial_apply_node"),
    "hard_sigmoid_swish_previous_apply_node": ("elu", "partial_apply_node"),
}
GRAPH_HOOKS = {
    "record_body": (b"  v378:u64 = select(threshold_or_previous,v377,v363)\n", "v357"),
    "gradient_direct": (b"  direct_edge:bool = bool.or(v11,threshold_or_previous)\n", "v6"),
    "to_original_incoming_describe":
        (b"  owned_contribution:bool = bool.or(v352,threshold_or_previous)\n", "v311"),
}
OPERATIONS = {"hardsigmoid": {"wire": 65543, "graph": 64}, "hardswish": {"wire": 65544, "graph": 65},
              "elu": {"wire": 65545, "graph": 66}, "hardshrink": {"wire": 65546, "graph": 67},
              "softshrink": {"wire": 65547, "graph": 68}}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink() and before.st_nlink == 1,
         "ordinary single-link source required: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    identity = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(identity(before) == identity(after), "source changed while read: " + str(path))
    need(expected is None or sha(raw) == expected, "source digest changed: " + str(path))
    return raw


def bodies(raw):
    matches = list(re.finditer(rb"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)\(", raw))
    need(matches and raw[:matches[0].start()] == ENVELOPE, "complete exact aggregate envelope")
    result = {}
    for i, match in enumerate(matches):
        stop = matches[i + 1].start() if i + 1 < len(matches) else len(raw)
        name = match[1].decode("ascii")
        need(name not in result and raw.find(b"\nend\n", match.start()) + 5 == stop,
             "complete unique HIA function: " + name)
        result[name] = raw[match.start():stop]
    return result


def replace(raw, before, after):
    need(before and raw.count(before) == 1, "one exact route anchor required")
    return raw.replace(before, after, 1)


def rename(raw, before, after):
    return replace(raw, ("fn " + before + "(").encode(), ("fn " + after + "(").encode())


def calls(raw):
    return {m[1].decode("ascii") for m in re.finditer(
        rb'call\([^\n]*\) \{"function":"([A-Za-z_][A-Za-z_0-9]*)"\}', raw)}


def module(path, expected, role):
    raw = read(path, expected)
    spec = importlib.util.spec_from_file_location("canonical1006_" + role, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def component_modules():
    result = {}
    for name, pin in COMPONENTS.items():
        directory = RUNTIME / pin["directory"]
        read(directory / "source-contract.json", pin["contract_sha256"])
        result[name] = module(directory / "project.py", pin["project_sha256"], name)
    return result


def base():
    return module(RUNTIME / "canonical972_integration/project.py", BASE_PROJECT, "parent972")


def contract():
    result = json.loads(read(HERE / "source-contract.json"))
    need(__debug__ and not sys.flags.optimize, "unoptimized source admission required")
    need(result["schema"] == "heptatorch.canonical1006-activations.source-contract.v1"
         and result["parent_sha256"] == PARENT and result["parent_functions"] == 972
         and result["functions"] == FUNCTIONS and result["components"] == COMPONENTS
         and result["changed_functions"] == sorted(CHANGED) and result["operations"] == OPERATIONS,
         "complete immutable three-component integration contract")
    return result


def input_inventory():
    locked = contract()
    result = {}
    for name, producer in component_modules().items():
        if name == "elu":
            values = {str(path): sha(raw) for path, raw in producer.verify_inputs().items()}
        else:
            values = producer.input_inventory()
        for path, digest in values.items():
            need(path not in result or result[path] == digest, "conflicting inherited input identity")
            result[path] = digest
    for relative, digest in locked["local_inputs"].items():
        need(Path(relative).name == relative, "component-local source role")
        path = HERE / relative
        result[str(path)] = sha(read(path, digest))
    result[str(HERE / "source-contract.json")] = sha(read(HERE / "source-contract.json"))
    return dict(sorted(result.items()))


def verify_inputs(repository=REPOSITORY):
    need(repository == REPOSITORY, "exact aggregate repository root required")
    return {Path(path): read(path, digest) for path, digest in input_inventory().items()}


def component_sources(parent):
    need(sha(parent) == PARENT, "exact immutable972 parent source")
    result = {}
    for name, producer in component_modules().items():
        source = producer.apply_extension(parent)
        pin = COMPONENTS[name]
        need(sha(source) == pin["source_sha256"] and len(bodies(source)) == pin["functions"],
             "complete original component projection must reproduce: " + name)
        result[name] = source
    return result


def graph_edit(name, parent_body, components):
    """Retain every original graph clause; join only the two declared OR input names."""
    before, _operation = GRAPH_HOOKS[name]
    prefix, suffix = parent_body.split(before)
    fragments = {}
    labels = {"hard": "hard_activation_or_previous", "elu": "elu_or_previous",
              "shrink": "shrink_activation_or_previous"}
    for component, label in labels.items():
        body = components[component][name]
        ending = before.replace(b"threshold_or_previous", label.encode())
        need(body.startswith(prefix) and body.endswith(suffix), "only the original graph insertion may change")
        insertion = body[len(prefix):len(body) - len(suffix)]
        need(insertion.endswith(ending), "complete original graph ending")
        fragments[component] = insertion[:-len(ending)]
    elu = replace(fragments["elu"], b"bool.or(threshold_or_previous,elu_selected)",
                  b"bool.or(hard_activation_or_previous,elu_selected)")
    shrink = replace(fragments["shrink"], b"bool.or(threshold_or_previous,shrink_activation_selected)",
                     b"bool.or(elu_or_previous,shrink_activation_selected)")
    after = fragments["hard"] + elu + shrink + before.replace(
        b"threshold_or_previous", b"shrink_activation_or_previous")
    return before, after


def _assemble(parent, source_components):
    """Pure byte projection; execution and full filesystem admission are separate."""
    need(sha(parent) == PARENT and set(source_components) == set(COMPONENTS), "complete exact parent/components")
    old = bodies(parent)
    need(len(old) == 972, "all972 parent functions required")
    components = {}
    added = []
    for key, source in source_components.items():
        pin = COMPONENTS[key]
        need(sha(source) == pin["source_sha256"], "immutable complete component source: " + key)
        rows = bodies(source)
        need(len(rows) == pin["functions"] and old.keys() <= rows.keys(), "component function census")
        own = [name for name in rows if name not in old]
        need(not set(added) & set(own), "component additions must be disjoint")
        added.extend(own)
        components[key] = rows
    need(len(added) == 34, "exact34 component additions")
    new = dict(old)
    for name, key in (("command", "elu"), ("unary", "hard"),
                      ("native_parameterized_threshold_unary", "shrink"), ("partial_apply_node", "shrink")):
        new[name] = components[key][name]
    edits = {}
    for name in GRAPH_HOOKS:
        before, after = graph_edit(name, old[name], components)
        new[name] = replace(old[name], before, after)
        edits[name] = dict(before=before.decode(), after=after.decode(), expected_count=1)
    for key, rows in components.items():
        for name, raw in rows.items():
            if name not in old:
                new[name] = raw
    for name, (key, original) in ALIAS_ROUTES.items():
        new[name] = rename(components[key][original], original, name)
    candidate = ENVELOPE + b"".join(new.values())
    need(len(new) == FUNCTIONS and list(new)[:972] == list(old), "complete ordered1006 function source")
    need({name for name in old if new[name] != old[name]} == CHANGED, "exact seven parent route changes")
    need(calls(candidate) - new.keys() == calls(parent) - old.keys(), "external native call domain unchanged")
    need(all(calls(new[name]) <= new.keys() for name in added), "all added calls resolve inside complete source")
    exact_added = [name for name in added if name not in ALIAS_ROUTES]
    need(len(exact_added) == 32 and all(new[name] == next(rows[name] for rows in components.values() if name in rows)
                                     for name in exact_added), "all32 nonredirected additions remain byte exact")
    inverse = recover_parent(candidate, dict(added_functions=added, graph_hook_edits=edits))
    need(inverse == parent, "every byte of the complete972 parent recovered")
    # Independently restore each producer's full aggregate, including its original function ordering.
    reconstructed = {}
    for key, original in source_components.items():
        rows = components[key]
        restored = {}
        for name, expected in rows.items():
            if name in GRAPH_HOOKS:
                before, after = graph_edit(name, old[name], components)
                original_body = replace(new[name], after, before)
                prefix, suffix = old[name].split(before)
                insertion = expected[len(prefix):len(expected) - len(suffix)]
                value = replace(original_body, before, insertion)
            elif name == "partial_apply_node":
                route = {"hard": "shrink_previous_apply_node", "elu": "hard_sigmoid_swish_previous_apply_node",
                         "shrink": "partial_apply_node"}[key]
                value = new[route] if route == name else rename(new[route], route, name)
            elif name in ALIAS_ROUTES:
                value = rename(new["parameterized_elu_previous_apply_node"], "parameterized_elu_previous_apply_node", name)
            elif name in old and expected == old[name]:
                value = bodies(inverse)[name] if name in CHANGED else new[name]
            else:
                value = new[name]
            need(value == expected, "whole original component body reconstructed: " + key + ":" + name)
            restored[name] = value
        raw = ENVELOPE + b"".join(restored.values())
        need(raw == original, "complete original aggregate reconstructed: " + key)
        reconstructed[key] = dict(source_sha256=sha(raw), bytes=len(raw), functions=len(restored), whole_file_exact=True)
    proof = dict(schema="heptatorch.canonical1006-activations.source.v1", status="SOURCE_CHECKED_NATIVE_NOT_RUN",
        parent_sha256=PARENT, source_sha256=sha(candidate), functions=FUNCTIONS, parent_functions=972,
        changed_functions=sorted(CHANGED), unchanged_parent_functions=965, added_functions=added,
        exact_original_added_functions=exact_added, exact_original_added_count=32,
        only_two_added_alias_bodies_redirected=sorted(ALIAS_ROUTES), graph_hook_edits=edits,
        whole_source_inverse_verified=True, component_full_source_reconstructions=reconstructed,
        component_functions={key:dict(source_sha256=sha(source_components[key]),
            added_body_sha256={name:sha(raw) for name,raw in rows.items() if name not in old})
            for key,rows in components.items()},
        function_changes={name:dict(before_sha256=sha(old[name]),after_sha256=sha(new[name])) for name in sorted(CHANGED)},
        added_body_sha256={name:sha(new[name]) for name in added},
        alias_routes={name:dict(component=key,original_function=original,only_declaration_renamed=True,
            original_body_sha256=sha(components[key][original]),actual_body_sha256=sha(new[name]))
            for name,(key,original) in ALIAS_ROUTES.items()},
        inherited_external_calls=sorted(calls(parent)-old.keys()), all_added_calls_internal=True,
        forward_parameter_route=["native_parameterized_elu_unary","native_parameterized_threshold_unary",
            "shrink_previous_parameterized_unary","native_parameterized_leaky_unary"],
        backward_route=["partial_apply_node","shrink_previous_apply_node","hard_sigmoid_swish_previous_apply_node",
            "parameterized_elu_previous_apply_node"], operations=OPERATIONS,
        native_execution_performed=False, compiler_executed=False, numerical_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)
    return candidate, proof


def recover_parent(candidate, locked=None):
    if locked is None:
        locked = contract()
        need(sha(candidate) == locked["source_sha256"], "complete sealed aggregate required for public inverse")
    rows = bodies(candidate)
    added = locked["added_functions"]
    need(len(rows) == FUNCTIONS and len(added) == len(set(added)) == 34
         and list(rows)[972:] == added, "complete aggregate function order and exact addition suffix")
    restored = {name:raw for name,raw in rows.items() if name not in added}
    restored["unary"] = rename(rows["hard_sigmoid_swish_previous_unary"], "hard_sigmoid_swish_previous_unary", "unary")
    restored["native_parameterized_threshold_unary"] = rename(rows["shrink_previous_parameterized_unary"],
        "shrink_previous_parameterized_unary", "native_parameterized_threshold_unary")
    restored["partial_apply_node"] = rename(rows["parameterized_elu_previous_apply_node"],
        "parameterized_elu_previous_apply_node", "partial_apply_node")
    restored["command"] = replace(rows["command"],
        b'  v494:u64 = call(v467,v469,v470,v474,v475) {"function":"native_parameterized_elu_unary"}\n',
        b'  v494:u64 = call(v467,v469,v470,v474,v475) {"function":"native_parameterized_threshold_unary"}\n')
    need(set(locked["graph_hook_edits"]) == set(GRAPH_HOOKS), "all three complete graph-domain inverses required")
    for name, edit in locked["graph_hook_edits"].items():
        need(edit["before"].encode() == GRAPH_HOOKS[name][0] and edit["expected_count"] == 1, "fixed graph inverse site")
        restored[name] = replace(rows[name], edit["after"].encode(), edit["before"].encode())
    parent = ENVELOPE + b"".join(restored.values())
    need(len(restored) == 972 and sha(parent) == PARENT, "complete inverse must equal immutable972 identity")
    return parent


def apply_extension(parent):
    watched = verify_inputs()
    candidate, proof = _assemble(parent, component_sources(parent))
    locked = contract()
    need(proof["source_sha256"] == locked["source_sha256"]
         and proof["added_body_sha256"] == locked["added_body_sha256"]
         and proof["graph_hook_edits"] == locked["graph_hook_edits"], "complete sealed1006 native projection")
    need(all(read(path) == raw for path,raw in watched.items()), "all source inputs unchanged during projection")
    return candidate


def verify(parent, candidate):
    need(candidate == apply_extension(parent), "actual aggregate differs from complete three-component projection")
    expected, proof = _assemble(parent, component_sources(parent))
    need(expected == candidate and recover_parent(candidate) == parent, "complete1006-to972 byte inverse")
    proof.update(source_inputs=input_inventory(), source_contract_sha256=sha(read(HERE / "source-contract.json")))
    return proof


def project(fixed858):
    need(sha(fixed858) == FIXED858, "exact fixed858 ancestor source")
    return apply_extension(base().project(fixed858))


def verify_complete(fixed858, candidate):
    ancestor = base()
    parent = ancestor.project(fixed858)
    proof = verify(parent, candidate)
    inherited = ancestor.verify(fixed858, parent)
    need(inherited["complete_fixed858_to972_source_chain_verified"], "complete972 parent source ancestry")
    proof.update(inherited972_source_proof=inherited, complete_source_inverse_chain_verified=True,
                 complete_fixed858_to1006_source_chain_verified=True)
    return proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--fixed858-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    parent = read(args.parent_source, PARENT)
    fixed858 = read(args.fixed858_source, FIXED858)
    candidate = apply_extension(parent)
    need(base().project(fixed858) == parent, "actual parent agrees with complete inherited ancestry")
    proof = verify_complete(fixed858, candidate)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(candidate)
    (args.output / "projection.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
    subprocess.run([sys.executable,"-I","-S","-B",str(RUNTIME / "partition.py"),
        "--runtime",str(args.output / "aggregate.hepta"),"--name","canonical1006-activations",
        "--prefix","canonical1006","--output",str(args.output / "source")], check=True)
    need(read(args.parent_source,PARENT) == parent and read(args.fixed858_source,FIXED858) == fixed858,
         "complete original parent artifacts unchanged")
    input_inventory()
    print(json.dumps({key:proof[key] for key in ("status","source_sha256","functions",
        "whole_source_inverse_verified","complete_source_inverse_chain_verified")},sort_keys=True),flush=True)


if __name__ == "__main__":
    main()
