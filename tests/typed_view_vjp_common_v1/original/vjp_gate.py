#!/usr/bin/env python3
"""Own1555 wire166 producer for the original fixed24 recipes.

Only the normalized gradient export is a native Tensor. The complete original
Torch raw-gradient record remains reference evidence, without a fictional
native raw-gradient handle. Owner/rollback/release predicates are reused from
the unchanged actual16970 AD-view driver.
"""
import copy
import itertools
import math

import adview_observer
import native
import retained_adview_gate as retained
import vjp_cases as cases
import integer_geometry_v2 as geometry
import reference_records_v4 as reference

need = native.need
sha = native.sha

def public_handles(handles, state):
    result = {}
    if state["base_public"]:
        result["base"] = state["base"]
    if "input" in handles:
        result["view"] = handles["input"]
    for role in ("seed", "export_grad"):
        if role in handles:
            result[role] = handles[role]
    return result

def capture(memory, handle, role, state):
    if role == "base":
        seen = memory.base(handle, public=state["base_public"])
    elif role == "view":
        seen = memory.view(handle, base_public=state["base_public"])
    else:
        need(role in ("seed", "export_grad"), "only declared noAD roles")
        seen = memory.tensor(handle)
    node = memory.node(seen["node"])
    need(seen["dtype"] in (5, 6) and seen["width"] == 2, "exact Half/BF16 physical role")
    if role == "base":
        need(node[4] == 1 and node[5] == node[51] == node[83] == 0,
             "actual strict base remains a leaf with no attached gradient")
    elif role == "view":
        need(node[5] == 44 and node[4] == node[9] == node[51] == node[83] == 1,
             "actual AsStrided edge and independently owned ViewInfo")
    else:
        need(node[3] == node[4] == node[5] == node[51] == node[83] == 0,
             "unchanged complete noAD descriptor predicate")
    result = dict(shape=seen["shape"], strides=seen["strides"], numel=seen["numel"],
        storage_offset=seen["offset"]*2, storage_bytes=seen["storage_bytes"], version=seen["version"],
        requires_grad=int(node[4]), is_leaf=node[5] == 0,
        grad_fn="AsStridedBackward0" if role == "view" else None,
        physical_hex=seen["physical_hex"], logical_hex=seen["logical_hex"],
        contiguous=retained.contiguous(seen["shape"], seen["strides"]),
        channels_last=retained.channels_last(seen["shape"], seen["strides"]),
        dtype=geometry.DTYPE_NAMES[seen["dtype"]], element_width=2,
        is_view=bool(node[51]), base_is_none=node[83] == 0)
    geometry.validate_snapshot(result, "physical-native-" + role)
    return result, seen

def relation_map(handles, physical):
    names = [role for role in cases.PUBLIC_ROLES if role in handles]
    return {left + "--" + right: dict(same_tensor=handles[left] == handles[right],
        same_storage=physical[left]["storage"] == physical[right]["storage"],
        left_version=physical[left]["version"], right_version=physical[right]["version"])
        for left, right in itertools.combinations(names, 2)}

def projected_reference(images, relations, visible):
    need(set(visible) <= set(images), "all native public roles have actual reference snapshots")
    expected = {role: images[role] for role in cases.PUBLIC_ROLES if role in visible}
    pairs = [left + "--" + right for left, right in itertools.combinations(expected, 2)]
    need(all(key in relations for key in pairs), "whole actual reference relation for each native pair")
    return expected, {key: relations[key] for key in pairs}

def query_metadata(query, read, handle, value, physical, role, label):
    rank = len(value["shape"])
    opcode = 165 if role in ("base", "view") else 147
    words = native.words(query["payload"])
    need(query["opcode"] == read["opcode"] == opcode
         and query["value"] == read["value"] == handle, (label, role, "real public query/read identity"))
    dtype = {name: code for code, name in geometry.DTYPE_NAMES.items()}[value["dtype"]]
    need(len(words) == 14 + 2*rank and words[:6] == (1, dtype, rank, value["numel"],
         value["storage_offset"]//2, value["storage_bytes"]//2),
         (label, role, "whole query dimensions and storage extent"))
    need(words[8:12] == (value["version"], value["requires_grad"],
         int(value["is_view"]), int(not value["base_is_none"])),
         (label, role, "complete Version/AD/view/ViewInfo flags"))
    need(list(words[14:14+rank]) == value["shape"]
         and list(words[14+rank:]) == value["strides"], (label, role, "all rankN shape and stride words"))
    need((handle >> 24 & 255) == 1 and (words[6] >> 24 & 255) == 2
         and (words[7] >> 24 & 255) == 3 and (words[12] >> 24 & 255) == 6
         and words[13] == 64+16*rank and 5 <= rank <= 64,
         (label, role, "all typed Tensor/Storage/Version/private-geometry roles"))
    need(read["payload"].hex() == value["logical_hex"],
         (label, role, "complete public logical bytes agree with full Owner"))
    retained.compare_identity(words, physical, (label, role))

def observe_group(run, handles, state, expected_images, expected_relations, label):
    visible = public_handles(handles, state)
    expected, relations = projected_reference(expected_images, expected_relations, visible)
    commands = []
    for role, handle in visible.items():
        opcode = 165 if role in ("base", "view") else 147
        commands.extend(((opcode, 1, 2, handle, 0, 0, 0, 0),
                         (opcode, 1, 3, handle, 0, 0, 0, 0)))
    # No fill is performed by this fixed24 experiment. Every view attr-Version
    # starts current and must remain current; these reads cannot mutate Owner.
    result = run.call(commands, label=label, readonly=True) if commands else []
    owner = run.owner(label + "-complete-owner", True)
    memory = adview_observer.Memory(owner["bytes"])
    snapshots, physical_public = {}, {}
    for position, (role, handle) in enumerate(visible.items()):
        value, seen = capture(memory, handle, role, state)
        retained.compare_capture(value, expected[role], (label, role))
        query_metadata(result[2*position], result[2*position+1], handle, value, seen, role, label)
        if role == "view":
            need(seen["attr_version"] == seen["version"] == 0,
                 "the unchanged fixed24 reference does not include a Version-bump experiment")
        snapshots[role], physical_public[role] = value, seen
    observed_relations = relation_map(visible, physical_public)
    need(observed_relations == relations, (label, "every native pair matches its actual reference pair"))
    owned, physical = retained.owned_roles(memory, handles, state)
    audit = retained.audit_memory(memory, owned, physical)
    witnesses = retained.full_witnesses(memory, owned)
    run.structural.append(dict(label=label, frame=run.session.frames, snapshots=snapshots,
        relations=observed_relations, physical=physical, witnesses=witnesses, audit=audit,
        reference_role_map={"view": "input", "base": "separate-base-state",
                            "seed": "seed", "export_grad": "export_grad"},
        native_base_state=state.copy(), owner_sha256=sha(owner["bytes"]), owner_length=owner["length"]))
    run.vjp_counts["snapshots"] += len(snapshots)
    run.vjp_counts["AD_base_snapshots"] += int("base" in snapshots)
    run.vjp_counts["AD_view_snapshots"] += int("view" in snapshots)
    run.vjp_counts["noAD_snapshots"] += len(snapshots)-int("base" in snapshots)-int("view" in snapshots)
    run.vjp_counts["readonly_query_packets"] += int(bool(commands))
    return owner, memory, snapshots, physical, witnesses

def begin_case(run, row):
    spec, original = row["spec"], row["original"]
    need(reference.canonical(original["spec"]) == reference.canonical(spec),
         "unchanged exact original recipe")
    need(spec["base"]["physical_hex"] == original["before"]["base"]["physical_hex"]
         and spec["seed"]["physical_hex"] == original["before"]["seed"]["physical_hex"],
         "entire source storage bytes are actual frozen inputs")
    owner = run.owner("initial-empty-owner", True)
    if owner["length"] == 0:
        need(owner["pointer"] == 0 and owner["bytes"] == b"" and owner["live"] == 1,
             "the fresh Owner is exactly unmaterialized")
        initial = dict(unmaterialized=True, pointer=0, length=0, sha256=sha(b""))
    else:
        initial = retained.audit_memory(adview_observer.Memory(owner["bytes"]), {}, {})
    result = run.call((run.create(cases.constructor(spec["base"])),), label="create-original-base")
    base = result[0]["value"]
    need(base != 0 and not result[0]["payload"], "one real created base Tensor")
    before = run.owner("pre-enable-complete-owner", True)
    memory = adview_observer.Memory(before["bytes"])
    base_handles = {"base": base}
    pre = retained.full_witnesses(memory, base_handles)
    retained.audit_memory(memory, base_handles, {"base": memory.tensor(base)})
    result = run.call(((164, 1, 1, base, 0, 0, 0, 0),), label="enable-original-strict-base")
    need(result[0]["value"] == base and not result[0]["payload"],
         "original leaf enable returns the same real Tensor")
    after = run.owner("post-enable-complete-owner", True)
    memory = adview_observer.Memory(after["bytes"])
    post = retained.full_witnesses(memory, base_handles)
    expected = copy.deepcopy(pre)
    need(expected["base"]["descriptor"][4] == 0, "original noAD base")
    expected["base"]["descriptor"][4] = 1
    need(post == expected, "only the requires-grad word changes in every existing owned byte")
    retained.audit_memory(memory, base_handles, {"base": memory.base(base, public=True)})
    geometry_bytes = native.geometry(cases.view_constructor(spec))
    create = (165, 1, 1, base, run.wire.Payload(geometry_bytes), len(geometry_bytes), 0, 0)
    result = run.call((create,), label="create-original-real-AD-view")
    view = result[0]["value"]
    need(view not in (0, base) and not result[0]["payload"], "distinct committed op44 view Tensor")
    state = dict(base=base, base_alive=True, base_public=True, release_order=spec["release_order"])
    handles = {"input": view}
    view_owner = run.owner("post-view-complete-owner", True)
    memory = adview_observer.Memory(view_owner["bytes"])
    owned, physical = retained.owned_roles(memory, handles, state)
    retained.audit_memory(memory, owned, physical)
    after_view = retained.full_witnesses(memory, owned)
    expected_base = copy.deepcopy(post["base"])
    expected_base["descriptor"][11] += 1
    expected_base["descriptor"][75] += 1
    expected_base["descriptor"][26] += 2
    expected_base["data_row"][5] += 1
    expected_base["version_row"][3] += 1
    need(after_view["base"] == expected_base,
         "new view owns exactly one graph edge, one ViewInfo and one shared Storage/Version reference")
    need(physical["input"]["attr_version"] == physical["input"]["version"] == 0,
         "initial view records the real shared Version")
    seed_recipe = cases.constructor(spec["seed"])
    if spec["seed_alias"]:
        seed_geometry = native.geometry(seed_recipe)
        create_seed = (165, 1, 5, view, run.wire.Payload(seed_geometry), len(seed_geometry), 0, 0)
    else:
        create_seed = run.create(seed_recipe)
    result = run.call((create_seed,), label="create-original-seed-role")
    seed = result[0]["value"]
    need(seed not in (0, base, view) and not result[0]["payload"], "third distinct real Tensor role")
    handles["seed"] = seed
    seed_owner = run.owner("post-seed-complete-owner", True)
    memory = adview_observer.Memory(seed_owner["bytes"])
    owned, physical = retained.owned_roles(memory, handles, state)
    retained.audit_memory(memory, owned, physical)
    post_seed = retained.full_witnesses(memory, owned)
    for role in ("base", "input"):
        expected_role = copy.deepcopy(after_view[role])
        if spec["seed_alias"]:
            expected_role["data_row"][5] += 1
            expected_role["version_row"][3] += 1
        need(post_seed[role] == expected_role,
             (role, "seed creation changes only the exact declared shared reference counts"))
    need((physical["seed"]["storage"] == physical["base"]["storage"]) is spec["seed_alias"]
         and (physical["seed"]["version_handle"] == physical["base"]["version_handle"]) is spec["seed_alias"],
         "the seed's actual Storage/Version alias relationship is independently checked")
    run.view_counts["tensors_created"] = 3
    run.vjp_counts["committed_views"] = 1
    run.structural.append(dict(label="setup-three-original-roles", index=spec["index"],
        initial_allocator=initial, handles=handles.copy(), native_base_state=state.copy(),
        pre_enable_witnesses=pre, post_enable_witnesses=post,
        post_view_witnesses=after_view, post_seed_witnesses=post_seed,
        seed_alias=spec["seed_alias"], raw_gradient_native_handle=False))
    return handles, state

def vjp(run, row, handles, state):
    spec, original = row["spec"], row["original"]
    supported = spec["implementation_domain"] == "supported"
    before = run.owner("pre-VJP-complete-owner", True)
    memory = adview_observer.Memory(before["bytes"])
    owned, physical = retained.owned_roles(memory, handles, state)
    retained.audit_memory(memory, owned, physical)
    witnesses = retained.full_witnesses(memory, owned)
    request = (166, 1, 1, handles["input"], state["base"], handles["seed"], 0, 0)
    if supported:
        late = (166, 1, 99, handles["input"], state["base"], handles["seed"], 0, 0)
        run.call((request, late), label="valid-VJP-then-late-invalid-action", error=7)
        after_late = run.owner("post-late-VJP-rollback-complete-owner", True)
        need(after_late == before, "whole original Owner survives the late VJP refusal including identity")
        run.vjp_counts["late_vjp_rollbacks"] += 1
    result = run.call((request,), label="one-original-seeded-VJP",
                      error=0 if supported else 2)
    after = run.owner("post-VJP-complete-owner", True)
    memory = adview_observer.Memory(after["bytes"])
    if supported:
        output = result[0]["value"]
        need(output not in (0, *owned.values()) and not result[0]["payload"],
             "wire166 returns exactly one new normalized export Tensor")
        handles = dict(handles, export_grad=output)
        owned_after, physical_after = retained.owned_roles(memory, handles, state)
        retained.audit_memory(memory, owned_after, physical_after)
        need(retained.full_witnesses(memory, owned) == witnesses,
             "VJP preserves every complete base/view/seed owned byte including Version and stale-state fields")
        exported = physical_after["export_grad"]
        need(all(exported["storage"] != value["storage"]
                 and exported["version_handle"] != value["version_handle"]
                 for role, value in physical_after.items() if role != "export_grad"),
             "normalized gradient owns independent physical Storage and Version")
        decoded, unused = capture(memory, output, "export_grad", state)
        output_comparison = reference.compare_normalized_native_output(decoded, original, spec)
        run.view_counts["tensors_created"] += 1
        run.vjp_counts["exported_gradients"] += 1
    else:
        need(not result and before == after,
             "unsupported implementation domain rejects without altering any Owner byte or identity")
        need(retained.full_witnesses(memory, owned) == witnesses,
             "every input witness remains complete after the domain refusal")
        retained.audit_memory(memory, owned, physical)
        output_comparison = dict(status="DECLARED_IMPLEMENTATION_DOMAIN_REFUSAL",
            error=2, original_Torch_status=original["status"], original_Torch_stage=original["stage"],
            original_Torch_error=original.get("error"), numerical_output_claim=False,
            implementation_refusal_is_not_Torch_refusal=True)
        run.vjp_counts["domain_refusals"] += 1
    run.structural.append(dict(label="VJP-result-and-original-input-preservation", index=spec["index"],
        frame=run.session.frames, supported=supported, original_input_witnesses=witnesses,
        post_owner_sha256=sha(after["bytes"]), post_owner_length=after["length"],
        output_comparison=output_comparison, raw_gradient_reference_only=True))
    return handles, state, output_comparison

def release_all(run, row, handles, state):
    original, plan = row["original"], row["plan"]
    steps = original["release"]["steps"]
    reference_steps = {step["released"]: step for step in steps}
    need(len(reference_steps) == len(steps), "the reference has one original release of each role")
    created = {"base", "view", "seed"} | ({"export_grad"} if "export_grad" in handles else set())
    actual_steps = []
    for role in plan["native_release_order"]:
        need(role in reference_steps, ("actual original release step exists", role))
        native_role = "input" if role == "view" else role
        handles, state = retained.release_step(run, handles, state, native_role, "release-" + role)
        observed = reference_steps[role]
        owner, memory, snapshots, physical, witnesses = observe_group(run, handles, state,
            observed["survivors"], observed["relations"], "after-release-" + role)
        live = {"base": state["base_alive"], "view": "input" in handles,
                "seed": "seed" in handles, "export_grad": "export_grad" in handles}
        need(all(observed["weak_liveness"][name] is live[name] for name in created),
             (role, "all corresponding original weak lifetimes agree with actual native ownership"))
        run.structural.append(dict(label="release-reference-projection", released=role,
            complete_original_reference_release=observed,
            native_corresponding_liveness={name: live[name] for name in sorted(created)},
            native_public_roles=list(public_handles(handles, state)),
            native_private_base_live=state["base_alive"] and not state["base_public"],
            reference_only_roles=[name for name in observed["weak_liveness"] if name not in created]))
        actual_steps.append(dict(released=role, actual_public_roles=list(public_handles(handles, state)),
            base_alive=state["base_alive"], base_public=state["base_public"],
            owner_sha256=sha(owner["bytes"]), owner_length=owner["length"]))
    need(not handles and not state["base_alive"] and not state["base_public"],
         "every declared native wrapper, private base and both base references are released")
    need(all(original["release"]["final_weak_liveness"][name] is False for name in created),
         "all corresponding original weak witnesses are actually dead")
    run.vjp_counts["base_first_orders"] += int(row["spec"]["release_order"] == "base_then_view")
    run.vjp_counts["view_first_orders"] += int(row["spec"]["release_order"] == "view_then_base")
    return actual_steps

def execute_case(run, row):
    need(isinstance(run, native.CapturedRun), "the exact retained capture class is mandatory")
    spec, original, plan = row["spec"], row["original"], row["plan"]
    need(row["index"] == spec["index"] and plan == cases.planned_case(spec),
         "one unchanged fixed recipe and its complete frozen protocol plan")
    need(reference.canonical(original["spec"]) == reference.canonical(spec)
         and reference.inputs(original, spec)["unchanged"],
         "actual unchanged reference inputs; no local model substitutes for reference")
    if spec["implementation_domain"] == "supported":
        need(original["status"] == "ok"
             and reference.comparison(original, spec)["math_and_export_consistent"],
             "every supported output must have its actual independent reference result")
    run.view_counts = dict(tensors_created=0, tensors_released=0)
    run.vjp_counts = dict(snapshots=0, AD_base_snapshots=0, AD_view_snapshots=0, noAD_snapshots=0,
        readonly_query_packets=0, committed_views=0, exported_gradients=0,
        domain_refusals=0, late_vjp_rollbacks=0, base_first_orders=0, view_first_orders=0)
    handles, state = begin_case(run, row)
    observe_group(run, handles, state, original["before"], original["relations_before"], "before-VJP")
    handles, state, output_comparison = vjp(run, row, handles, state)
    after_images = original.get("after", original.get("after_error"))
    after_relations = original.get("relations_after", original.get("relations_after_error"))
    observe_group(run, handles, state, after_images, after_relations, "after-VJP")
    release_steps = release_all(run, row, handles, state)
    counts = dict(run.vjp_counts, **run.view_counts)
    for actual, planned in (("snapshots", "snapshot_positions"), ("tensors_created", "tensors_created"),
            ("tensors_released", "tensors_released"), ("exported_gradients", "planned_exported_gradients"),
            ("domain_refusals", "planned_domain_refusals"), ("late_vjp_rollbacks", "planned_late_vjp_rollbacks")):
        need(counts[actual] == plan[planned], ("complete planned/actual denominator", actual))
    need(counts["AD_base_snapshots"] + counts["AD_view_snapshots"] + counts["noAD_snapshots"]
         == counts["snapshots"] and counts["committed_views"] == 1,
         "all17 snapshots and exactly one real committed view")
    need(len(run.frames) == run.session.frames == plan["planned_exchange_frames"]
         and len(run.owners) == plan["planned_owner_observations"]
         and len(run.events) == plan["planned_ordered_events"],
         "complete exact frame, Owner-observation and ordered-event denominators")
    return dict(geometry_index=spec["index"], kind=spec["kind"], implementation_domain=spec["implementation_domain"],
        actual_counts=counts, frames=len(run.frames), owners=len(run.owners),
        ordered_events=len(run.events), readonly_bytes=run.readonly_bytes, rollback_bytes=run.rollback_bytes,
        complete_plan=plan, original_reference_record=row["original_record"],
        original_Torch_status=original["status"], original_Torch_stage=original["stage"],
        original_Torch_error=original.get("error"),
        raw_gradient17_reference_only=original.get("raw_gradient17"),
        export_gradient17_reference=original.get("export_gradient17"),
        output_comparison=output_comparison, release_steps=release_steps,
        native_raw_gradient_handle=False, all_original_errors_preserved=True,
        old_forward_qualification_transferred=False, independent_pure_replay=False)

if __name__ == "__main__":
    raise SystemExit("UNBOUND: use the separately approved SOURCE/cold/reference/native entry.")
