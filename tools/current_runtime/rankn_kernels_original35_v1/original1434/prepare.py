#!/usr/bin/env python3
"""Rebind the complete original206 preparation to two actual rank-N builds.

The old preparation is a read-only predecessor. This program writes only the
explicit isolated successor directory. Numerical observers and their complete
recorded semantic/refusal extensions are replayed from their original sources.
"""
import argparse
import ast
import copy
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys
import types

HERE = Path(__file__).resolve().parent
SOURCE = "277323709c31f9ae4c863d290da9820541b7dcd7f604baae357dc8c2dcc5b8b7"
IMAGE = "69c5f7e735139a2eaef0c27834c37f565bd31b8e555b4bc095b5ad757cdafad7"
PARENT = "241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6"
CANONICAL = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
CALLBACK = "5b4ad296c1327f9e09640fcdb4303c334b078a35b4176ac13458338ec145415f"
PREDECESSOR_ADMISSION = "e47e8c5679d4ad7d18ddc86fece0eb71b6602de41affe5bb1def57a3456bdad3"
PREDECESSOR_PHYSICAL = "78786afa517318bcdee3379518eeeaef13a84e3ab3d13be84973262d03019388"
PROFILE_READER = "6f29b2e1b1764748808d56d115bdda10782aff5040343f006468ae23f8d1cc55"
OWNERS_OLD = "867a27b3a86634ea6a873909eb8bc16d5d8027c98c7cb9340376fba51312ec86"
OWNERS_NEW = "eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"
PORTABLE = "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py"
ADMISSION = "tools/current_runtime/successor_admission/"
CONSTRUCTOR = "tests/current_runtime_original35/observer.py"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("rankn original35 preparation: " + message)


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def load(path, raw, name):
    value = types.ModuleType(name)
    value.__file__ = str(path)
    sys.modules[name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def write(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw)


def replace(raw, before, after):
    before, after = before.encode() if isinstance(before, str) else before, after.encode() if isinstance(after, str) else after
    need(raw.count(before) == 1 and after not in raw, "one exact source anchor: " + before[:110].decode(errors="replace"))
    return raw.replace(before, after, 1)


def derivation(before, after, replacements, *, prior=None):
    restored = after
    for edit in reversed(replacements):
        old, new = edit["before"].encode(), edit["after"].encode()
        need(edit["count"] == 1 and restored.count(new) == 1, "exact recorded inverse anchor")
        restored = restored.replace(new, old, 1)
    need(restored == before, "complete source inverse after adaptation")
    result = dict(schema="heptatorch.rankn-original35.exact-source-derivation.v1", original_sha256=sha(before),
        derived_sha256=sha(after), replacements=replacements, whole_file_inverse_exact=True,
        native_execution_performed=False, numerical_qualification_transferred=False)
    if prior is not None:
        result.update(predecessor_stage_sha256=sha(encoded(prior)), predecessor_tail_edits_preserved=True)
    return result


def helper_edit(before, replacements):
    after = before
    rows = []
    for label, old, new in replacements:
        after = replace(after, old, new)
        rows.append(dict(label=label, before=old, after=new, count=1))
    compile(after, "derived-original35-helper", "exec", dont_inherit=True, optimize=0)
    proof = derivation(before, after, rows)
    old_defs = {n.name: ast.get_source_segment(before.decode(), n) for n in ast.parse(before).body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    new_defs = {n.name: ast.get_source_segment(after.decode(), n) for n in ast.parse(after).body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    need(old_defs.keys() == new_defs.keys(), "existing helper declaration domain unchanged")
    proof["changed_definitions"] = [name for name in old_defs if old_defs[name] != new_defs[name]]
    return after, proof


def full_transition(before, after, parse):
    old, new = parse(before), parse(after)
    need(set(old) <= set(new), "all predecessor functions retained")
    a = before[:before.index(b"fn ")]
    b = after[:after.index(b"fn ")]
    need(before == a + b"".join(old.values()) and after == b + b"".join(new.values()), "all bytes belong to header or complete ordered functions")
    changed = {name for name in old if old[name] != new[name]}
    added = set(new) - set(old)
    rebuilt = b + b"".join(new[n] if n in changed | added else old[n] for n in new)
    recovered = a + b"".join(old[n] if n in changed else new[n] for n in old)
    need(rebuilt == after and recovered == before, "entire forward and reverse source bytes")
    return dict(before_sha256=sha(before), after_sha256=sha(after), before_functions=len(old), after_functions=len(new),
        before_order=list(old), after_order=list(new), changed={n:dict(before_sha256=sha(old[n]), after_sha256=sha(new[n])) for n in sorted(changed)},
        added={n:sha(new[n]) for n in sorted(added)}, unchanged=len(old)-len(changed),
        complete_forward_bytes_equal=True, complete_inverse_bytes_equal=True, numerical_qualification_transferred=False)


def reuse_parent_admission(predecessor, old_config, old_profile, parent, inputs):
    """Reuse only the completed source proof, after rebinding its full closure.

    The prior report already executed the recursive 1247 -> 800 source proof.
    All 1786 physical inputs must still have their exact bytes and modes.  The
    complete prepared 1247 -> 800 byte inverse is also executed again here.
    Neither its old native image nor any historical numeric result is admitted
    as a result for the new 1434 image.
    """
    admission_path = predecessor.parent / "original35-source-admission.json"
    admission = json.loads(inputs.bind(admission_path, PREDECESSOR_ADMISSION))
    need(old_config["actual_complete_source_admission_sha256"] == PREDECESSOR_ADMISSION
         and admission["status"] == "PASS_TWO_COLD_BUILD_AND_SOURCE_ADMISSION_ONLY"
         and admission["whole_original800_and_physical_pair_already_executed"] is True
         and admission["numerical_qualification_transferred"] is False
         and admission["old_image_qualification_transferred"] is False
         and admission["source_inverse_implementation"]["sha256"] == CALLBACK,
         "exact already executed predecessor source-only admission")
    physical_path = Path(admission["source_admission_reused_from_original76"]) / "two-cold-admission.json"
    need(admission["physical_admission_sha256"] == PREDECESSOR_PHYSICAL, "exact prior physical report identity")
    physical = json.loads(inputs.bind(physical_path, PREDECESSOR_PHYSICAL))
    need(physical["status"] == admission["status"] and physical["all_inputs_unchanged"] is True
         and physical["original_reader_predicates_unchanged"] is True
         and physical["profile"] == admission["profile"]
         and physical["profile_sha256"] == admission["profile_sha256"] == sha(encoded(physical["profile"]))
         and physical["native_execution_performed"] is False
         and physical["numerical_qualification_transferred"] is False,
         "prior physical and source receipts agree without numerical qualification")
    for key in ("source_sha256", "native_sha256", "build_directory", "build_sha256", "second_build_directory",
                "second_build_sha256", "manifest_sha256", "functions", "units", "object_order", "object_sha256",
                "source_inverse_sha256", "source_partition_proof_sha256"):
        need(physical["profile"][key] == old_profile[key], "same complete predecessor source and build subject: " + key)
    need(len(physical["inputs"]) == 1786, "complete prior source/build input closure")
    input_bytes = 0
    for spelling, row in physical["inputs"].items():
        path = Path(spelling)
        raw = inputs.bind(path, row["sha256"])
        need(len(raw) == row["bytes"] and path.stat().st_mode & 0o777 == row["mode"],
             "every prior physical input still has its exact complete bytes and mode")
        input_bytes += len(raw)
    proof = physical["source_inverse"]
    need(sha(encoded(proof)) == old_profile["source_inverse_sha256"]
         and proof["whole_actual_to_original800_source_chain_verified"] is True
         and proof["source_sha256"] == PARENT and proof["canonical800_source_sha256"] == CANONICAL
         and proof["functions"] == 1247 and proof["numerical_qualification_transferred"] is False,
         "complete already executed original800 source proof is the exact bound report")
    target = predecessor / "candidate" / ADMISSION
    transition_path = target / "transition.py"
    transition = load(transition_path, inputs.bind(transition_path, old_config["transition_implementation_sha256"]),
                      "rankn_rebound_original800_transition")
    contract = json.loads(inputs.bind(target / "source-transition.json", old_config["source_transition_sha256"]))
    delta = inputs.bind(target / "delta.hepta", old_config["delta_sha256"])
    canonical = inputs.bind(Path(old_config["original_repository"]) / "tools/current_runtime/source/runtime.hepta", CANONICAL)
    restored, inverse = transition.restore(parent, canonical, delta, contract)
    need(restored == canonical, "fresh complete predecessor-to-original800 byte inverse")
    result = dict(proof)
    result["completed_predecessor_source_reuse"] = dict(admission_path=str(admission_path), admission_sha256=PREDECESSOR_ADMISSION,
        physical_report_path=str(physical_path), physical_report_sha256=PREDECESSOR_PHYSICAL,
        recursive_proof_sha256=old_profile["source_inverse_sha256"], original_inputs_rebound=1786,
        original_input_bytes_rebound=input_bytes, complete_byte_inverse_reexecuted=inverse,
        recursive_source_callback_reexecuted=False, historical_native_or_numeric_results_transferred=False)
    return canonical, result


def prepare(args):
    need(sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize and __debug__, "isolated unoptimized CPython 3.12 -I -S -B")
    predecessor, output, candidate_repo, old_repo = [p.resolve(strict=True) for p in (args.predecessor, args.output, args.candidate_repository, args.source_repository)]
    first, second = [p.resolve(strict=True) for p in (args.first_build, args.second_build)]
    source_manifest = args.source_manifest.resolve(strict=True)
    need(first != second, "two distinct actual cold build directories")
    need(predecessor != output and not output.is_relative_to(predecessor) and not output.is_relative_to(old_repo), "physically isolated successor output")
    need(all(not output.is_relative_to(path) and not path.is_relative_to(output)
             for path in (candidate_repo, first, second)), "successor output is separate from current source and cold build inputs")
    candidate, old_candidate = output / "candidate", predecessor / "candidate"
    target, old_target = candidate / ADMISSION, old_candidate / ADMISSION
    common_path = old_repo / ADMISSION / "profile.py"
    common_raw = common_path.read_bytes()
    need(sha(common_raw) == PROFILE_READER, "unchanged original physical input reader")
    common = load(common_path, common_raw, "rankn_original_input_reader")
    inputs = common.Inputs()
    inputs.bind(common_path, PROFILE_READER)
    inputs.bind(Path(__file__).resolve())
    adapter_path = HERE / "verify.py"
    adapter = load(adapter_path, inputs.bind(adapter_path), "rankn1434_exact_adapter_derivation")
    adapter_proof = adapter.verify(inputs.bind)
    scope_path = HERE / "scope.py"
    scope = load(scope_path, inputs.bind(scope_path), "rankn_original_domain_source_scope")
    old_profile = json.loads(inputs.bind(old_target / "actual-profile.json"))
    old_config = json.loads(inputs.bind(old_target / "run-config.json"))
    old_records = json.loads(inputs.bind(old_target / "derivations.json"))
    need((old_profile["source_sha256"], old_profile["functions"], old_profile["units"]) == (PARENT, 1247, 25), "exact prepared predecessor")
    source = inputs.bind(first / "runtime.hepta", SOURCE)
    parent = inputs.bind(Path(old_profile["build_directory"]) / "runtime.hepta", PARENT)
    callback_path = old_repo / "tools/current_runtime/original35_activation1247_exact_v2/source_callback.py"
    callback = load(callback_path, inputs.bind(callback_path, CALLBACK), "rankn_complete_predecessor_source_inverse")
    if args.reexecute_parent_source:
        canonical, parent_proof = callback.verify(parent, inputs.bind)
    else:
        canonical, parent_proof = reuse_parent_admission(predecessor, old_config, old_profile, parent, inputs)
    need(sha(canonical) == CANONICAL and parent_proof["whole_actual_to_original800_source_chain_verified"] is True,
         "physically recovered complete predecessor-to-original800 source inverse")
    bridge = full_transition(parent, source, scope.functions)
    chain_path = HERE / "source_chain.py"
    chain = load(chain_path, inputs.bind(chain_path), "rankn1434_complete_composition_graph")
    composed, rank_proof = chain.compose(candidate_repo, inputs.bind)
    need(composed == source, "every actual compiled aggregate byte equals frozen 1434 composition")
    rank_contract = json.loads(inputs.bind(candidate_repo / "tools/current_runtime/rankn_tensor_v1/original/source-contract.json"))
    need(rank_contract["changed_previous_functions"] == ["command", "public_node", "scalar_peek_public", "private_tensor", "valid",
        "half_dtype_audit", "retained_row_release_original", "so_audit", "so_audit_records"], "all nine exact changed old rank-N functions")
    own_source_proof = dict(schema="heptatorch.rankn-original35.complete-source-chain.v1", source_sha256=SOURCE, functions=1434,
        whole_actual_to_original800_source_chain_verified=True, numerical_qualification_transferred=False,
        complete_1247_to_800=parent_proof, complete_1434_to_1247=bridge, complete_rankn_1317_draft_1434=rank_proof,
        rankn_nine_changed_previous_functions=rank_contract["changed_previous_functions"], rankn_opcodes=list(range(147, 155)),
        exact_adapter_derivation=adapter_proof)

    builds = []
    for root in (first, second):
        built = json.loads(inputs.bind(root / "build.json"))
        need((built["status"], built["source_sha256"], built["native_sha256"], built["functions"], built["units_planned"])
             == ("PASS_NATIVE_BUILD_ONLY", SOURCE, IMAGE, 1434, 27), "actual complete 1434 cold receipt")
        for spelling, row in built["inputs"].items():
            need(len(inputs.bind(Path(spelling), row["sha256"])) == row["bytes"], "all actual cold producer inputs")
        builds.append(built)
    need(builds[0]["units"] == builds[1]["units"], "identical ordered source/object records from two cold builds")
    manifest_raw = inputs.bind(source_manifest, builds[0]["manifest_sha256"])
    need(str(source_manifest) in builds[0]["inputs"]
         and builds[0]["inputs"][str(source_manifest)] == dict(bytes=len(manifest_raw), sha256=sha(manifest_raw)),
         "source manifest is the exact actual first cold producer input")
    comparisons = []
    names = ["runtime.hepta", "manifest.json", "heptatorch"] + [row["name"] + suffix for row in builds[0]["units"] for suffix in (".hepta", ".o")]
    for name in names:
        left, right = first / name, second / name
        a, b = inputs.bind(left), inputs.bind(right)
        need(a == b and (left.stat().st_dev, left.stat().st_ino) != (right.stat().st_dev, right.stat().st_ino), "independent complete cold outputs: " + name)
        comparisons.append(dict(name=name, bytes=len(a), sha256=sha(a), independent_file_identity=True))
    partition_path = old_repo / "tools/current_runtime/partition.py"
    partition = load(partition_path, inputs.bind(partition_path), "rankn_original_partitioner")
    builder_path = old_repo / "tools/current_runtime/build.py"
    original_builder = inputs.bind(builder_path, "9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d")
    portable_path = candidate_repo / PORTABLE
    portable = inputs.bind(portable_path)
    expected = replace(original_builder, "ROOT = Path(__file__).resolve().parents[2]", "ROOT = Path(__file__).resolve().parents[3]")
    expected = replace(expected, OWNERS_OLD, OWNERS_NEW)
    need(portable == expected, "entire portable builder differs only in physical root and declared Owner support identity")
    old_owners = inputs.bind(old_repo / "tools/current_runtime/source/units/owners.hepta", OWNERS_OLD)
    owners = inputs.bind(first / "owners.hepta", OWNERS_NEW)
    old_defs = partition.build.parse_source(old_owners, unit=True)["definitions"]
    new_defs = partition.build.parse_source(owners, unit=True)["definitions"]
    need(old_defs.keys() == new_defs.keys() and [n for n in old_defs if old_defs[n] != new_defs[n]] == ["step_impl"],
         "one complete Owner transaction function changes; all other nine remain exact")
    declarations = (b'fn native_targeted_grad_commit_error(q:readbuf,o:mutbuf,n:u64) -> (u64) effects(read,write,trap) external()\n'
                    b'fn native_targeted_grad_error_clear_reply(o:mutbuf) -> (u64) effects(read,write,trap) external()\n')
    anchor = b'fn frame_valid(s:readbuf) -> (u64) effects(read,write,trap) external()\n'
    reconstructed_owners = replace(old_owners, old_defs["step_impl"], new_defs["step_impl"])
    reconstructed_owners = replace(reconstructed_owners, anchor, declarations + anchor)
    need(reconstructed_owners == owners and owners.replace(declarations, b'', 1).replace(new_defs["step_impl"], old_defs["step_impl"], 1) == old_owners,
         "complete bidirectional Owner support unit inverse, including exact external declaration domain")
    need(b'native_targeted_grad_commit_error' in new_defs["step_impl"] and b'block ordinary_status' in new_defs["step_impl"], "explicit semantic-error branch precedes unchanged ordinary transaction")
    need(b'  branch ok commit(old,next,n,rw_ordinary) refusal(os,oo,old,next,sl,po,hs,hp,er,rw_ordinary)\n' in new_defs["step_impl"],
         "ordinary commit/refusal retains all original state, capacity, status and reply arguments")
    rng = inputs.bind(first / "rng03.hepta", partition.build.SUPPORT["rng03"])
    planned = partition.partition(source, rng, owners, "rankn_index_select1434")
    need(len(planned) == 27, "independently replayed complete partition population")
    for (name, raw), row in zip(planned, builds[0]["units"], strict=True):
        need(row["name"] == name and row["source_sha256"] == sha(raw)
             and inputs.bind(first / (name + ".hepta"), sha(raw)) == raw, "whole independent partition reconstruction")
    partition_proof = dict(source_sha256=SOURCE, functions=1434, units=27, partitioner_sha256=sha(partition_path.read_bytes()),
        module_prefix="rankn_index_select1434", source_units=[dict(name=n, bytes=len(raw), sha256=sha(raw)) for n, raw in planned],
        all_unit_sources_reconstructed_byte_exact=True, compiler_executed=False, native_execution_performed=False)
    profile = dict(old_profile, build_directory=str(first), second_build_directory=str(second),
        build_sha256=sha((first / "build.json").read_bytes()), second_build_sha256=sha((second / "build.json").read_bytes()),
        source_manifest=str(source_manifest), cold_build_manifest=str(first / "manifest.json"),
        manifest_sha256=builds[0]["manifest_sha256"], source_sha256=SOURCE, native_sha256=IMAGE, functions=1434, units=27,
        object_order=[r["name"] for r in builds[0]["units"]], object_sha256={r["name"]:r["object_sha256"] for r in builds[0]["units"]},
        source_partition_proof_sha256=sha(encoded(partition_proof)), source_inverse_sha256=sha(encoded(own_source_proof)),
        numerical_qualification_granted=False, historical_native_PASS_transferred=False)

    old_metadata = predecessor / "metadata"
    old_plan = load(old_metadata / "prepare.py", inputs.bind(old_metadata / "prepare.py"), "rankn_preceding_metadata_plan")
    originals, inventory = old_plan.originals(predecessor / "original")
    originals[CONSTRUCTOR] = inputs.bind(predecessor / "original" / CONSTRUCTOR, "b45d14f848daf65fce29c662bd5d26bda75d1c9ef1af2eade877c73d88508509")
    baseline, baseline_records, checked_old_profile = old_plan.plan(originals, inventory, old_profile, structural=True)
    need(checked_old_profile == old_profile, "the complete preceding metadata profile replays exactly")
    metadata = output / "rankn-metadata"
    metadata.mkdir(exist_ok=True)
    recipe_proofs = {}
    for name in ("prepare.py", "rewrite.py", "recipes_core.py", "recipes_numeric.py", "recipes_structural.py", "recipes_dependencies.py", "original-inputs.json"):
        raw = inputs.bind(old_metadata / name)
        rows = []
        if name == "recipes_core.py":
            rows.extend([("independent 27-object census", "== len(profile['object_sha256']) == 25", "== len(profile['object_sha256']) == 27"),
                         ("independent recipe 27-object census", "assert u == 25", "assert u == 27")])
            before = "    return dict(changed_definitions=['admit_build'], injection=False, replacements=[\n"
            after = before + "        edit('actual portable builder location with complete two-edit inverse',\n             'builder_path = ROOT / \\\"tools/current_runtime/build.py\\\"',\n             'builder_path = ROOT / \\\"" + PORTABLE + "\\\"'),\n        edit('actual original builder producer basename',\n             'Path(path).name == \\\"build.py\\\"',\n             'Path(path).name == \\\"build_portable.py\\\"'),\n"
            rows.append(("explicit portable builder provenance, all remaining build predicates unchanged", before, after))
        elif name == "recipes_numeric.py":
            rows.append(("actual numeric source census", "assert units == 25", "assert units == 27"))
        elif name == "recipes_structural.py":
            rows.append(("actual complete source/partition census", "assert type(n) is int and n == 1247 and u == 25", "assert type(n) is int and n == 1434 and u == 27"))
        if rows:
            raw, proof = helper_edit(raw, rows)
            recipe_proofs[name] = proof
        write(metadata / name, raw)
    plan = load(metadata / "prepare.py", (metadata / "prepare.py").read_bytes(), "rankn_current_metadata_plan")
    derived, records, profile = plan.plan(originals, inventory, profile, structural=True)
    records.update(additional_original_inputs={CONSTRUCTOR:sha(originals[CONSTRUCTOR])}, total_original_files_verified=206)
    translation = {old_profile[k]:profile[k] for k in old_profile if isinstance(old_profile[k], str) and isinstance(profile.get(k), str) and old_profile[k] != profile[k]}
    translation[repr(dict(sorted(old_profile["object_sha256"].items())))] = repr(dict(sorted(profile["object_sha256"].items())))
    def rebind(text):
        for before, after in sorted(translation.items(), key=lambda item:-len(item[0])):
            text = text.replace(before, after)
        return text
    preserved_tail = []
    for relative, previous in old_records["files"].items():
        metadata_stages = baseline_records["files"].get(relative, {}).get("stages", [])
        need(previous["stages"][:len(metadata_stages)] == metadata_stages, "whole preceding metadata prefix: " + relative)
        current_metadata_stages = records["files"].get(relative, {}).get("stages", [])
        need(len(current_metadata_stages) == len(metadata_stages), "same complete metadata derivation stage population")
        metadata_spellings = {}
        for old_stage, new_stage in zip(metadata_stages, current_metadata_stages, strict=True):
            new_edits = {edit["label"]: edit for edit in new_stage["replacements"]}
            need(len(new_edits) == len(new_stage["replacements"]), "unique current metadata edit labels")
            for edit in old_stage["replacements"]:
                need(edit["label"] in new_edits, "every original metadata edit remains declared")
                current_edit = new_edits[edit["label"]]
                if edit["after"] != current_edit["after"]:
                    metadata_spellings[edit["after"]] = current_edit["after"]
        def rebind_metadata(text):
            # A later semantic stage may quote an entire earlier metadata
            # method, including its function/object census. Reuse the exact
            # independently generated metadata edit, not a global integer
            # replacement that could alter a numerical expectation.
            for before, after in sorted(metadata_spellings.items(), key=lambda item: -len(item[0])):
                if before in text:
                    need(text.count(before) == 1, "one complete metadata spelling in a later extension")
                    text = text.replace(before, after, 1)
            return rebind(text)
        old_current, new_current = baseline[relative], derived[relative]
        for stage in previous["stages"][len(metadata_stages):]:
            need(sha(old_current) == stage["original_sha256"], "complete preceding extension-stage input")
            before = new_current
            rows = []
            for edit in stage["replacements"]:
                old_current = replace(old_current, edit["before"], edit["after"])
                row = dict(edit, before=rebind_metadata(edit["before"]), after=rebind_metadata(edit["after"]))
                try:
                    new_current = replace(new_current, row["before"], row["after"])
                except ValueError as error:
                    raise ValueError("exact extension replay failed for " + relative + " / " + edit["label"]) from error
                rows.append(row)
            need(sha(old_current) == stage["derived_sha256"], "complete preceding extension-stage output")
            proof = derivation(before, new_current, rows, prior=stage)
            entry = records["files"].setdefault(relative, dict(original_sha256=sha(originals[relative]), stages=[]))
            entry["stages"].append(proof)
            entry["derived_sha256"] = sha(new_current)
            preserved_tail.append(dict(relative=relative, predecessor_stage_sha256=sha(encoded(stage)), replacements=len(rows)))
        need(old_current == inputs.bind(old_candidate / relative, previous["derived_sha256"]), "whole previous physical observer after all original extensions")
        derived[relative] = new_current
    current_observer_edits = {
        CONSTRUCTOR: [
            ("actual reset wrapper satisfies the separately proved original ViewInfo closure",
             '        expected = config["function_pins"][name]\n        require(name in bodies and sha(bodies[name]) == expected, "ViewInfo root contract changed: " + name)\n',
             '        expected = config["function_pins"][name]\n        if name == "graph_reset":\n            require(constructor_transition is not None and constructor_transition["source_admission_only"] is True,\n                    "actual reset wrapper requires complete constructor source admission")\n            reset_scope = constructor_transition["original_domain_scope"]\n            require(reset_scope["original_body_sha256"] == expected and reset_scope["complete_old_body_retained"] is True\n                    and reset_scope["actual_wrapper_sha256"] == sha(bodies[name])\n                    and reset_scope["original_public_word_domain"] == [0, 1, 2],\n                    "entire original reset closure retained behind the read-only public-count audit")\n            expected = constructor_pins[name]\n        require(name in bodies and sha(bodies[name]) == expected, "ViewInfo root contract changed: " + name)\n'),
            ("published original and current ViewInfo root identities are separate",
             '    viewinfo["published_HIA_root_body_pins"] = viewinfo_pins\n',
             '    viewinfo["published_HIA_root_body_pins"] = {name:config["function_pins"][name] for name in VIEWINFO_ROOT_FUNCTIONS}\n    viewinfo["actual_HIA_root_body_pins"] = viewinfo_pins\n    viewinfo["actual_reset_original_domain"] = constructor_transition["original_domain_scope"]\n'),
        ],
        "tests/current_runtime_generator_binding.py": [
            ("complete portable builder identity already inverse-proved in source preparation",
             "BUILDER = '9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d'",
             "BUILDER = '" + sha(portable) + "'"),
            ("current source partitions use the actual portable builder and actual Owner pin",
             "    path = repository / 'tools/current_runtime/build.py'\n",
             "    path = repository / '" + PORTABLE + "'\n"),
            ("recover the complete preceding Owner source fixture with an explicit unit inverse",
             "    physical = {entry['name']: raw for entry, raw, parsed in units}\n",
             "    physical = {entry['name']: raw for entry, raw, parsed in units}\n"
             "    scope_path = Path(repository) / 'tools/current_runtime/successor_admission/rankn_scope.py'\n"
             "    scope = loaded(scope_path, read(scope_path, inputs), 'generator131_actual_owner_unit_inverse')\n"
             "    original_owner = read(Path(repository) / 'tools/current_runtime/successor_admission/original-owners.hepta',\n"
             "                          inputs, '" + OWNERS_OLD + "')\n"
             "    physical['owners'], actual_owner_unit_inverse = scope.original_owner_unit(\n"
             "        physical['owners'], original_owner, actual_runtime, repository,\n"
             "        lambda path, expected=None: read(path, inputs, expected))\n"),
            ("do not describe the changed actual Owner support as unchanged",
             "        all11_generator_bodies_byte_exact=True, owners_and_rng_support_byte_exact=True,\n",
             "        all11_generator_bodies_byte_exact=True, owners_and_rng_support_byte_exact=False,\n"
             "        rng_support_byte_exact=True, actual_owner_unit_source_inverse=actual_owner_unit_inverse,\n"
             "        complete_historical_owner_source_fixture_restored=True, actual_new_owner_unit_remains_linked=True,\n"),
        ],
    }
    current_observer_proofs = {}
    for relative, edits in current_observer_edits.items():
        before = derived[relative]
        after, proof = helper_edit(before, edits)
        entry = records["files"].setdefault(relative, dict(original_sha256=sha(originals[relative]), stages=[]))
        entry["stages"].append(proof)
        entry["derived_sha256"] = sha(after)
        derived[relative] = after
        current_observer_proofs[relative] = proof
    for relative, raw in derived.items():
        write(candidate / relative, raw)
    plan.verify_derivations(originals, derived, records)
    write(candidate / PORTABLE, portable)
    write(target / "rankn_scope.py", scope_path.read_bytes())
    write(target / "original-owners.hepta", old_owners)
    helpers = {}
    injection = ('\n_rankn_scope_path = Path(__file__).resolve().with_name("rankn_scope.py")\n'
        '_rankn_scope = types.ModuleType("rankn_original_domain_source")\n'
        '_rankn_scope.__file__ = str(_rankn_scope_path)\n'
        'exec(compile(_rankn_scope_path.read_bytes(), str(_rankn_scope_path), "exec", dont_inherit=True, optimize=0), _rankn_scope.__dict__)\n')
    stable_reader = "lambda path, expected=None: _rankn_scope.stable_read(path, expected)"
    for name in ("runtime.py", "command_routes.py", "source_policy.py", "constructor.py", "fe_routes.py", "preflight_original.py"):
        raw = inputs.bind(old_target / name)
        rows = []
        if name not in ("runtime.py", "preflight_original.py"):
            rows.append(("separately bound original-domain proof helper", "import types\n", "import types\n" + injection))
        if name == "runtime.py":
            rows.extend([("actual runtime partition count", 'profile["units"] == contract["units"] == 25,', 'profile["units"] == contract["units"] == 27,'),
                         ("actual current build count", '(profile["source_sha256"], profile["native_sha256"], profile["functions"], 25),', '(profile["source_sha256"], profile["native_sha256"], profile["functions"], 27),')])
        elif name == "source_policy.py":
            rows.extend([("all read-only outer dispatchers before exact original unary policy", '    command = functions["command"]\n',
                '    command, original_domain_scope = _rankn_scope.parameter_command(source, repository, bind)\n'),
                ("actual wrapper proof accompanies inner policy", '        actual_command_sha256=sha(command), original_command_sha256=sha(restored),',
                 '        actual_command_sha256=sha(functions["command"]), original_command_sha256=sha(restored),\n        actual_inner_command_sha256=sha(command), original_domain_scope=original_domain_scope,')])
        elif name == "command_routes.py":
            rows.extend([("actual rank and typed-detach scope before original route predicates", '    actual, historical=functions(source),functions(canonical)\n',
                '    actual, original_domain_scope = _rankn_scope.route_map(source, canonical, HERE.parents[2], '+stable_reader+')\n    historical=functions(canonical)\n'),
                ("separately labelled actual route projection", "                domain=group,source_sha256=sha(source),functions=len(actual),", "                original_domain_scope=original_domain_scope,\n                domain=group,source_sha256=sha(source),functions=len(actual),"),
                ("actual outer and projected retained commands are distinct source subjects",
                 "                actual_command_sha256=sha(actual['command']),actual_to_command_sha256=sha(actual['to_command']),",
                 "                actual_command_sha256=sha(functions(source)['command']),\n                projected_original_command_sha256=sha(actual['command']),actual_to_command_sha256=sha(actual['to_command']),"),
                ("only byte-identical helper bodies are described as unchanged",
                 "                unchanged_actual_helper_bodies={n:sha(actual[n]) for n in unchanged},",
                 "                unchanged_actual_helper_bodies={n:sha(actual[n]) for n in unchanged if n not in ('valid','command_argument')},\n                original_domain_helper_bodies={n:sha(actual[n]) for n in unchanged},"),
                ("actual scalar lookup wrapper and retained body have separate identities",
                 "                scalar_peek_public_inverse=dict(actual_sha256=sha(peek),",
                 "                scalar_peek_public_inverse=dict(actual_sha256=sha(functions(source)['scalar_peek_public']),\n                    projected_retained_body_sha256=sha(peek),"),
                ("explicitly record the scoped source projection rather than claim byte identity",
                 "                historical_body_substituted_for_actual_body=False,",
                 "                historical_body_substituted_for_actual_body=True,\n                source_projection_only=True,projected_source_compiled=False,"),
                ("actual rank-N resource audit source relation", '    actual,historical=functions(source),functions(canonical)\n',
                 '    actual, original_domain_scope = _rankn_scope.resource_map(source, canonical, HERE.parents[2], bind)\n    historical=functions(canonical)\n'),
                ("actual and projected Half audit identities are separately labelled",
                 "    audit=resource_half_audit_path(actual,historical,rt,bind)\n",
                 "    audit=resource_half_audit_path(actual,historical,rt,bind)\n    audit['projected_original_half_dtype_audit_sha256']=audit['actual_half_dtype_audit_sha256']\n    audit['actual_half_dtype_audit_sha256']=sha(functions(source)['half_dtype_audit'])\n    audit['source_projection_only']=True\n"),
                ("resource obligations bind the entire actual body and its separately proved projection",
                 "            actual_sha256=sha(actual[name]),actual_bytes=len(actual[name]),conditional_dtype_domain=[0,1,2,3],",
                 "            actual_sha256=sha(functions(source)[name]),actual_bytes=len(functions(source)[name]),conditional_dtype_domain=[0,1,2,3],\n            projected_original_domain_sha256=sha(actual[name]),"),
                ("resource obligation records whether that function was projected",
                 "            historical_body_substituted_for_actual_body=False)",
                 "            historical_body_substituted_for_actual_body=actual[name]!=functions(source)[name])"),
                ("resource report explicitly labels scoped source projections",
                 "        historical_bodies_substituted_for_actual_bodies=False,",
                 "        historical_bodies_substituted_for_actual_bodies=True,\n        source_projection_only=True,projected_source_compiled=False,"),
                ("separately labelled actual resource projection", "        actual_current_source_inverse=inverse,canonical800_source_paths=historical_proof,", "        actual_current_source_inverse=inverse,canonical800_source_paths=historical_proof,\n        original_domain_scope=original_domain_scope,")])
        elif name == "constructor.py":
            rows.extend([("describe the actual source relation without claiming all changed bodies are identical",
                'All27 original constructor/helper/ViewInfo bodies remain byte-identical to the\nphysically recovered canonical800 source.',
                'Twenty-six selected constructor/helper/ViewInfo bodies remain byte-identical.\nThe actual graph_reset wrapper retains the complete original closure behind a\nseparately proved read-only public-count audit for the original domain.'),
                ("explicit original public-count scope for reset wrapper", '    selected = helper.semantic_domain(actual, historical, published_pins,\n',
                '    scoped, original_domain_scope = _rankn_scope.constructor_map(actual_source, canonical, repository, inputs.bind)\n    selected = helper.semantic_domain(scoped, historical, published_pins,\n'),
                ("original transition pins remain a separate source subject", 'and pins == {name:sha(actual[name]) for name in constructor_names},',
                 'and pins == {name:sha(scoped[name]) for name in constructor_names},'),
                ("label the changed reset body independently", 'complete_actual_source_inverse=inverse, unchanged_actual_and_recovered_body_sha256=selected,',
                 'complete_actual_source_inverse=inverse, unchanged_actual_and_recovered_body_sha256={n:p for n,p in selected.items() if n != "graph_reset"},\n        original_domain_scope=original_domain_scope, original_domain_body_sha256=selected,'),
                ("return actual constructor pins after original-domain proof", '    return pins, proof\n',
                 '    return {name:sha(actual[name]) for name in constructor_names}, proof\n')])
        elif name == "fe_routes.py":
            rows.extend([("prove every changed selected FE body in original domain", '    result = prove_bodies(source, canonical, actual_support, contract, tombstone, names)\n',
                '    scoped_source, original_domain_scope = _rankn_scope.fe_source(source, canonical, repository, bind)\n    result = prove_bodies(scoped_source, canonical, actual_support, contract, tombstone, names)\n    domain_bodies = result["unchanged_actual_body_sha256"]\n    result["unchanged_actual_body_sha256"] = {n:p for n,p in domain_bodies.items() if n not in ("valid", "retained_row_release_original", "retained_publish_original")}\n    result.update(original_domain_scope=original_domain_scope, original_domain_body_sha256=domain_bodies, changed_bodies_admitted=True,\n        historical_bodies_substituted_for_actual_bodies=True, source_projection_only=True, projected_source_compiled=False)\n'),
                ("complete actual FE object count", "profile['units'] == len(built['units']) == 25", "profile['units'] == len(built['units']) == 27"),
                ("complete actual FE support receipt count", "actual_object_count=25)", "actual_object_count=27)")])
        elif name == "preflight_original.py":
            rows.extend([("complete actual constructor-source census", "proof['actual_functions'] == 1247", "proof['actual_functions'] == 1434"),
                         ("complete actual constructor-object census", "proof['actual_units'] == 25", "proof['actual_units'] == 27"),
                         ("also exercise the complete Generator predecessor-source fixture inverse",
                          "        return observer.current_source(ROOT, inputs)\n",
                          "        current = observer.current_source(ROOT, inputs)\n        fixtures, inverse = observer.parent_source_files(ROOT, inputs)\n        assert len(fixtures) == 17 and inverse['complete_source_inverse_exact'] is True\n        assert inverse['actual_owner_unit_source_inverse']['complete_inverse_bytes_equal'] is True\n        return dict(actual_current_source_checked=True, parent_source_inverse=inverse)\n")])
        changed, proof = helper_edit(raw, rows)
        write(target / name, changed)
        helpers[name] = proof

    original_preparer_path = old_repo / "tools/current_runtime/original35_activation1247_wrapped_dispatch_v2/prepare_execution.py"
    original_preparer = load(original_preparer_path, inputs.bind(original_preparer_path, "19df964e7ad7b2a260b27fea3413a330310246c8390842d9ba5b8b99a6423aed"), "rankn_original_complete_transition_preparer")
    transition_path = old_target / "transition.py"
    transition = load(transition_path, inputs.bind(transition_path), "rankn_original_complete_transition_reader")
    contract, delta, inverse = original_preparer.source_transition(canonical, source, profile, transition)
    for name, value in (("actual-profile.json", profile), ("derivations.json", records), ("source-transition.json", contract)):
        write(target / name, encoded(value))
    write(target / "delta.hepta", delta)
    write(output / "profile.json", encoded(profile))
    write(output / "rankn-source-chain.json", encoded(own_source_proof))
    write(output / "rankn-partition.json", encoded(partition_proof))
    write(output / "rankn-helper-derivations.json", encoded(helpers))
    write(output / "rankn-metadata-derivations.json", encoded(recipe_proofs))
    write(output / "rankn-preserved-extensions.json", encoded(preserved_tail))
    write(output / "rankn-current-observer-derivations.json", encoded(current_observer_proofs))
    configuration = copy.deepcopy(old_config)
    configuration.update(original_repository=str(output / "original"), actual_profile_sha256=sha(encoded(profile)),
        derivations_sha256=sha(encoded(records)), source_transition_sha256=sha(encoded(contract)), delta_sha256=sha(delta),
        runtime_implementation_sha256=sha((target / "runtime.py").read_bytes()), derived_qualification_sha256=profile["derived_qualification_sha256"],
        actual_complete_source_admission_sha256=sha(encoded(own_source_proof)), actual_source_partition_sha256=sha(encoded(partition_proof)))
    for name in helpers:
        configuration["helper_inputs"][ADMISSION + name] = sha((target / name).read_bytes())
    configuration["helper_inputs"][ADMISSION + "rankn_scope.py"] = sha(scope_path.read_bytes())
    configuration["helper_inputs"][ADMISSION + "original-owners.hepta"] = OWNERS_OLD
    configuration["helper_inputs"][PORTABLE] = sha(portable)
    configuration["component_admission_inputs"].update({str(p):row["sha256"] for p,row in inputs.records.items()})
    write(target / "run-config.json", encoded(configuration))
    qualification_path = candidate / "tools/current_runtime/qualification.py"
    qualification = load(qualification_path, qualification_path.read_bytes(), "rankn_original_full_build_predicates")
    for directory in (first, second):
        built = qualification.admit_build(directory, inputs.bind, sha((directory / "build.json").read_bytes()))
        need(built == builds[0 if directory == first else 1], "all original build predicates actually replayed")
    for relative, expected in configuration["helper_inputs"].items():
        need(sha((candidate / relative).read_bytes()) == expected, "all successor helper pins are physically current: " + relative)
    # Unique reference records are rebound only by their physical destination
    # prefix. Every original expected byte, mode and digest remains unchanged.
    reference_path = predecessor / "unique-reference-preparation.json"
    reference = json.loads(inputs.bind(reference_path))
    reference["candidate"] = str(candidate)
    reference_bytes = 0
    for row in reference["physical_copies"]:
        original_path = Path(row["destination_path"])
        destination = output / original_path.relative_to(predecessor)
        raw = destination.read_bytes()
        need(sha(raw) == row["sha256"] and len(raw) == row["bytes"] and destination.stat().st_nlink == 1
             and destination.stat().st_mode & 0o777 == row["mode"], "unique complete unchanged reference copy")
        row["destination_path"] = str(destination)
        reference_bytes += len(raw)
    need(len(reference["physical_copies"]) == 12570, "all 12570 fixed reference files retained")
    write(output / "unique-reference-preparation.json", encoded(reference))
    recomposed, checked_rank_proof = chain.compose(candidate_repo, inputs.bind)
    need(recomposed == source and checked_rank_proof == rank_proof, "complete current composition unchanged after preparation")
    need(adapter.verify(inputs.bind) == adapter_proof, "exact adapter derivation unchanged after preparation")
    inputs.recheck()
    report = dict(schema="heptatorch.rankn-original35.complete-preparation.v1", status="PASS_PREPARED_1434_ORIGINAL206_SOURCE_ONLY",
        source_sha256=SOURCE, native_sha256=IMAGE, actual_profile=profile, original_files=206,
        original35_groups=35, original35_cases=16365, mandatory_F64_cases=1124, mandatory_F64_sessions=1175,
        resource_groups=7, original76_cases=76, all206_whole_file_inverses_verified=True,
        fixed_reference_unique_files=12570, fixed_reference_bytes=reference_bytes, original_extension_stages_preserved=len(preserved_tail),
        actual_two_cold_original_build_predicates_replayed=True, complete_cold_file_comparisons=comparisons,
        original_generic_limits_unchanged=True, portable_builder_whole_inverse=True,
        owners_support=dict(before_sha256=OWNERS_OLD, after_sha256=OWNERS_NEW, changed_functions=["step_impl"], unchanged_functions=9,
            new_semantic_error_commits_require_opcode=142, ordinary_commit_and_refusal_arguments_unchanged=True),
        source_inverse_sha256=sha(encoded(own_source_proof)), source_partition_sha256=sha(encoded(partition_proof)),
        profile_sha256=sha(encoded(profile)), helper_derivations_sha256=sha(encoded(helpers)),
        run_configuration_sha256=sha(encoded(configuration)), complete_source_transition=inverse,
        original_numerical_stage_budgets=dict(reference_custody=1800, source_gates=3600, F64=9000, full35=45000, native_outer=64800),
        numerical_qualification_granted=False, native_execution_performed=False, historical_numerical_qualification_transferred=False,
        full_pytorch_rewrite_complete=False, inputs=inputs.records)
    write(output / "rankn-preparation.json", encoded(report))
    print(json.dumps({k:report[k] for k in ("status", "source_sha256", "native_sha256", "original_files", "original35_groups", "original35_cases")}), flush=True)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("predecessor", "output", "candidate-repository", "source-repository", "first-build", "second-build", "source-manifest"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--reexecute-parent-source", action="store_true",
        help="Also rerun the already completed recursive predecessor callback; all source inputs are rebound in either mode.")
    prepare(parser.parse_args())


if __name__ == "__main__":
    main()
