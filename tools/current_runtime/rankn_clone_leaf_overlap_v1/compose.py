#!/usr/bin/env python3
"""Compose the direct-leaf clone overlap extension over exact common2699."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import traceback
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = "0521a8013d721af4965831331d06ad29433d5fd67c9c75b06fadd6a827745503"
OWN_INPUTS = ("compose.py", "emit.py", "kernels.hepta", "emission.json", "source-lock.json")


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path, expected=None):
    path = Path(path).resolve(strict=True)
    before = path.stat()
    raw = path.read_bytes()
    after = path.stat()
    fields = lambda stat: (stat.st_dev, stat.st_ino, stat.st_size, stat.st_mode, stat.st_mtime_ns, stat.st_ctime_ns)
    need(fields(before) == fields(after) and len(raw) == before.st_size, "complete stable source: " + str(path))
    need(expected is None or identity(raw)["sha256"] == expected, "exact complete source identity: " + str(path))
    return raw


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def functions(raw):
    matches = list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n[\s\S]*?^end\n", raw, re.M))
    result = {match[1].decode(): match[0] for match in matches}
    need(len(result) == len(matches) == len(re.findall(rb"^fn ", raw, re.M)), "complete unique HIA function census")
    return result


def renamed(body, before, after):
    old, new = ("fn " + before + "(").encode(), ("fn " + after + "(").encode()
    need(body.count(old) == 1 and new not in body, "exact declaration-only retained-body inverse")
    return body.replace(old, new, 1)


def closure(bodies, roots):
    pending, found = list(roots), {}
    while pending:
        name = pending.pop()
        if name in found:
            continue
        need(name in bodies, "every complete native dependency defined: " + name)
        found[name] = identity(bodies[name])["sha256"]
        pending += [value.decode() for value in re.findall(rb'"function":"([^"]+)"', bodies[name])]
    return {name: found[name] for name in sorted(found)}


def source_paths():
    lock = json.loads(read(HERE / "source-lock.json"))
    return [*(HERE / name for name in OWN_INPUTS), *(ROOT / name for name in sorted(lock["producer_files"]))]


def inverse(source):
    lock = json.loads(read(HERE / "source-lock.json"))
    emission = json.loads(read(HERE / "emission.json", lock["emission_sha256"]))
    bodies = functions(source)
    suffix = b"".join(bodies[name] for name in sorted(emission["additions"]))
    need(suffix and source.endswith(suffix), "exact complete ordered added-function suffix")
    recovered = source[:-len(suffix)]
    for name, row in emission["replacements"].items():
        old = renamed(bodies[row["alias"]], row["alias"], name)
        need(identity(old)["sha256"] == row["before_sha256"]
             and identity(bodies[name])["sha256"] == row["after_sha256"], "whole old alias and new replacement: " + name)
        need(recovered.count(bodies[name]) == 1, "one whole replacement in original prefix")
        recovered = recovered.replace(bodies[name], old, 1)
    need(identity(recovered) == lock["parent_source"] and identity(recovered)["sha256"] == PARENT,
         "every byte, separator and original order of common2699 recovered")
    return recovered


def verify(parent, source, emission, lock, routing, readonly, contract):
    before, after = functions(parent), functions(source)
    changes, additions = set(emission["replacements"]), set(emission["additions"])
    need(len(before) == 2699 and set(after) == set(before) | additions and not set(before) & additions,
         "complete original and added function populations")
    need(len(after) == emission["functions"] and identity(source) == lock["source"], "entire fixed successor source")
    for name, body in before.items():
        if name in changes:
            row = emission["replacements"][name]
            need(renamed(after[row["alias"]], row["alias"], name) == body
                 and identity(after[name])["sha256"] == row["after_sha256"], "full retained original and replacement: " + name)
        else:
            need(after[name] == body, "every unchanged original function: " + name)
    for name, digest in emission["additions"].items():
        need(identity(after[name])["sha256"] == digest, "entire exact added native body: " + name)
    need(inverse(source) == parent, "complete original2699 source inverse")
    dependencies = closure(after, changes | additions)
    need(dependencies == lock["actual_dependency_closure"], "whole actual transitive native dependency closure")
    arities = {name: (0 if not (args := re.match(rb"^fn [^(]+\(([^)]*)\)", body)[1]) else len(args.split(b",")))
               for name, body in after.items()}
    for name in changes:
        old = re.match(rb"^fn [^(]+\(([^)]*)\)([^\n]+)", before[name])
        new = re.match(rb"^fn [^(]+\(([^)]*)\)([^\n]+)", after[name])
        need([arg.split(b":")[-1] for arg in old[1].split(b",")]
             == [arg.split(b":")[-1] for arg in new[1].split(b",")]
             and old[2] == new[2], "unchanged complete native ABI: " + name)
    for name in changes | additions:
        for args, callee in re.findall(rb' = call\(([^)]*)\) \{"function":"([^"]+)"\}', after[name]):
            need((0 if not args else len(args.split(b","))) == arities[callee.decode()], "complete native call signature: " + name)
    old_routes, new_routes = routing.partition(before), routing.partition(after)
    old_clone, new_clone = old_routes["exact_routes"]["60020"], new_routes["exact_routes"]["60020"]
    need(old_clone["handler"] == new_clone["handler"] == "rankn_clone_ad_command"
         and new_clone["handler_identity"] == identity(after["rankn_clone_ad_command"]),
         "only the declared60020 semantic handler has its completely checked replacement identity")
    normalized_routes = json.loads(json.dumps(new_routes))
    normalized_routes["exact_routes"]["60020"]["handler_identity"] = old_clone["handler_identity"]
    need(old_routes == normalized_routes,
         "every u64 branch, target, argument, other handler byte and fallback unchanged")
    protected = {name: identity(body)["sha256"] for name, body in before.items()
                 if name.startswith(("stridedretain60025_", "cloneretain2611_")) or name in lock["protected_roots"]}
    need(all(after[name] == before[name] for name in protected), "all60025 bodies, shared lookup and old algorithms unchanged")
    commands = {name: identity(body)["sha256"] for name, body in before.items()
                if (name == "command" or name.endswith("_command")) and name != "rankn_clone_ad_command"}
    need(all(after[name] == before[name] for name in commands), "every other complete command unchanged")
    validator_contract = dict(readonly_closures={name: dict(opcodes=contract["readonly_closures"]["rankn_adview_common_private_base"]["opcodes"])
                                               for name in lock["readonly_roots"]})
    original_readonly = readonly.readonly_closures(after, contract, SimpleNamespace(need=need))
    added_readonly = readonly.readonly_closures(after, validator_contract, SimpleNamespace(need=need))
    # This historical general validator already reaches the error writer.
    # Preserve that exact effect boundary instead of claiming it was readonly.
    allowed = set(contract["readonly_closures"]["rankn_adview_common_private_base"]["opcodes"])
    def effects(bodies):
        result = {}
        for name in closure(bodies, ["rankn_descriptor_valid"]):
            operations = {value.decode() for value in re.findall(
                rb"^\s+[A-Za-z_0-9]+(?::[A-Za-z_0-9]+)? = ([A-Za-z_.0-9]+)\(", bodies[name], re.M)}
            if operations - allowed:
                result[name] = dict(body=identity(bodies[name]), additional_opcodes=sorted(operations - allowed))
        return result
    inherited_effects, actual_effects = effects(before), effects(after)
    need(inherited_effects == actual_effects and set(inherited_effects) == {"putw"},
         "entire original descriptor error-writing effect boundary preserved exactly")
    return dict(complete_parent_inverse=True, parent_functions=2699, unchanged_parent_functions=2699-len(changes),
                changed_functions=sorted(changes), added_functions=sorted(additions), actual_dependency_closure=dependencies,
                complete_routes=new_routes, original_routes=old_routes,
                only_declared60020_handler_identity_changed=True,
                protected_original_bodies=protected, unchanged_other_commands=commands,
                original_readonly_closures=original_readonly, added_readonly_closures=added_readonly,
                original_descriptor_error_writer_preserved=inherited_effects,
                original_descriptor_was_not_claimed_fully_readonly=True,
                all_native_call_arities_and_original_ABIs_preserved=True)


def compose(parent_path, expected_parent_sha256=PARENT):
    need(expected_parent_sha256 == PARENT, "one explicitly fixed common2699 parent")
    captures = {}

    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path, expected)
        captures[str(path)] = raw
        return raw

    lock = json.loads(capture(HERE / "source-lock.json"))
    need(lock["schema"] == "heptatorch.clone-leaf-overlap.source-lock.v1", "exact overlap source profile")
    parent = capture(parent_path, PARENT)
    for name in OWN_INPUTS:
        if name != "source-lock.json":
            capture(HERE / name)
    for name, pin in lock["producer_files"].items():
        capture(ROOT / name, pin["sha256"])
    emission_raw = captures[str((HERE / "emission.json").resolve())]
    need(identity(emission_raw)["sha256"] == lock["emission_sha256"], "complete fixed emission record")
    emission = json.loads(emission_raw)
    kernels = captures[str((HERE / "kernels.hepta").resolve())]
    need(identity(captures[str((HERE / "emit.py").resolve())])["sha256"] == lock["generator_sha256"],
         "entire frozen native source emitter")
    generator = load(HERE / "emit.py", "clone_overlap_complete_emitter")
    generated, derivations = generator.generate(parent)
    need(kernels == generated and emission == derivations, "all generated HIA bodies and complete original inverses")
    old, emitted = functions(parent), functions(kernels)
    source = parent
    for name in emission["replacements"]:
        need(source.count(old[name]) == 1, "one whole replacement source body")
        source = source.replace(old[name], emitted[name], 1)
    source += b"".join(emitted[name] for name in sorted(emission["additions"]))
    routing = load(ROOT / "tools/current_runtime/unified_isfinite_logical_not_v1/routes_original.py", "clone_overlap_original_routes")
    readonly = load(ROOT / "tools/current_runtime/rankn_readonly_validation_v1/compose.py", "clone_overlap_original_readonly")
    contract = json.loads(captures[str((ROOT / "tests/common2019_original35_v1/source-contract.json").resolve())])
    proof = verify(parent, source, emission, lock, routing, readonly, contract)
    bodies = functions(source)
    controls = []
    variants = [
        ("expanded-private-leaf-cap", source.replace(bodies["cloneoverlap_leaf_valid"],
             bodies["cloneoverlap_leaf_valid"].replace(b'"value":256}', b'"value":257}', 1), 1)),
        ("broadened-retained-parent", source.replace(bodies["stridedretain60025_parent_valid"],
             bodies["stridedretain60025_parent_valid"].replace(b'"function":"retainedlayout_leaf_valid"',
                 b'"function":"cloneoverlap_leaf_valid"', 1), 1)),
        ("broadened-shared-lookup", source.replace(bodies["rankn_clone_ad_lookup"],
             bodies["rankn_clone_ad_lookup"].replace(b'"function":"rankn_clone_ad_node_valid"',
                 b'"function":"cloneoverlap_node_valid"', 1), 1)),
        ("changed-original-alias", source.replace(bodies["cloneoverlap_previous_rankn_clone_ad_backward"],
             bodies["cloneoverlap_previous_rankn_clone_ad_backward"].replace(b'"value":7}', b'"value":9}', 1), 1)),
        ("removed-added-function", source[:-len(bodies[sorted(emission["additions"])[-1]])]),
    ]
    for label, candidate in variants:
        need(candidate != source, "real negative source control: " + label)
        try:
            verify(parent, candidate, emission, dict(lock, source=identity(candidate)), routing, readonly, contract)
        except (ValueError, KeyError) as error:
            controls.append(dict(label=label, status="EXPECTED_REJECTION", message=str(error),
                                 whole_source_digest_rebound_to_exercise_deeper_proof=True))
        else:
            raise ValueError("corrupted native successor accepted: " + label)
    need(all(read(path) == raw for path, raw in captures.items()), "all source inputs unchanged after complete checks")
    return source, dict(schema="heptatorch.clone-leaf-overlap.source-admission.v1",
        status="PASS_COMPLETE_SOURCE_INVERSE_CLONE_OVERLAP_SCOPE_AND_READONLY",
        source_sha256=identity(source)["sha256"], source_bytes=len(source), functions=len(bodies),
        parent_source_sha256=PARENT, parent_functions=2699,
        inputs={path: identity(raw) for path, raw in captures.items()}, proof=proof, corruption_controls=controls,
        scope="F32 rank5..64 direct clone leaves, valid nonnegative geometry, <=256 logical elements",
        clone_overlap_forward_and_contiguous_leaf_gradient_use_original_native_algorithms=True,
        original_retained60025_nonoverlap_domain_preserved=True,
        original_clone_leaf_get_clear_refusals_outside_new_overlap_domain_preserved=True,
        general_readonly_descriptor_extension_required_for_complete_leaf_collection=True,
        no_new_opcode_or_wire_version=True, native_executed=False, actual_Torch_executed=False,
        numerical_qualification=False, full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--expected-parent-sha256", default=PARENT)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    try:
        source, report = compose(args.parent, args.expected_parent_sha256)
        (args.output / "aggregate.hepta").write_bytes(source)
    except BaseException:
        report = dict(status="FAIL_CLONE_OVERLAP_SOURCE_ATTEMPT_PRESERVED", traceback=traceback.format_exc())
        raise
    finally:
        (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({name: report[name] for name in ("status", "source_sha256", "source_bytes", "functions")}, sort_keys=True))


if __name__ == "__main__":
    main()
