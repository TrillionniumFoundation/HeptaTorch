#!/usr/bin/env python3
"""Frozen24 recipe/reference adapter for the own1555 native producer.

These helpers parse the original JSON bytes with Python integer semantics.
No historical local model is accepted as an actual reference report.
"""
import hashlib
import json

import integer_geometry_v2 as geometry
import reference_records_v4 as reference

INDICES = tuple(range(24))
PUBLIC_ROLES = ("base", "view", "seed", "export_grad")
HANDLE_ROLES = ("input", "seed", "export_grad")
REFERENCE_TO_NATIVE = {"view": "input", "seed": "seed", "export_grad": "export_grad"}
SNAPSHOT_FIELDS = geometry.SNAPSHOT_KEYS
need = geometry.need

def constructor(spec):
    raw, addresses = geometry.validate_descriptor(spec, "complete native constructor")
    need(len(raw) == 2 * spec["storage_elements"], "whole constructor physical bytes")
    return dict(dtype=spec["dtype"], shape=list(spec["shape"]), strides=list(spec["strides"]),
        offset=spec["storage_offset_elements"], storage_elements=spec["storage_elements"],
        physical_hex=spec["physical_hex"])

def view_constructor(spec):
    base, view = spec["base"], spec["view"]
    return dict(dtype=base["dtype"], shape=list(view["shape"]), strides=list(view["strides"]),
        offset=view["storage_offset_elements"], storage_elements=base["storage_elements"])

def planned_case(spec):
    need(spec["index"] in INDICES and spec["implementation_domain"] in ("supported", "unsupported"),
         "one exact original fixed24 recipe")
    supported = spec["implementation_domain"] == "supported"
    need(spec["release_order"] in ("view_then_base", "base_then_view"), "original release order")
    order = (["export_grad"] if supported else []) + ["seed"]
    order += ["view", "base"] if spec["release_order"] == "view_then_base" else ["base", "view"]
    # Every nonempty public group uses exactly one query/read packet. The
    # final empty group is a complete Owner audit without a request packet.
    public_counts = [3, 4 if supported else 3]
    count = 4 if supported else 3
    for role in order:
        count -= 1
        public_counts.append(count)
    snapshot_count = sum(public_counts)
    query_packets = sum(bool(n) for n in public_counts)
    expected_frames = 4 + int(supported) + 1 + len(order) + query_packets
    # Owner reads are fixed by the retained CapturedRun and release_step:
    # 13 during construction, three for each nonempty group/one empty,
    # one pre-VJP, two for each request, one post-VJP, and four per release.
    expected_owners = 13 + sum(3 if n else 1 for n in public_counts)
    expected_owners += 1 + (3 if supported else 0) + 3 + 4 * len(order)
    return dict(index=spec["index"], kind=spec["kind"], domain=spec["implementation_domain"],
        rank_base=len(spec["base"]["shape"]), rank_view=len(spec["view"]["shape"]),
        dtype=spec["base"]["dtype"], public_snapshot_counts=public_counts,
        snapshot_positions=snapshot_count, snapshot_fields=snapshot_count*17,
        planned_exchange_frames=expected_frames, planned_owner_observations=expected_owners,
        planned_ordered_events=expected_frames+expected_owners,
        planned_domain_refusals=int(not supported), planned_late_vjp_rollbacks=int(supported),
        planned_exported_gradients=int(supported), tensors_created=4 if supported else 3,
        tensors_released=4 if supported else 3, native_release_order=order,
        native_raw_gradient_handle=False, actual_reference_outcome=None,
        status="DECLARED_PROTOCOL_PLAN_NOT_EXECUTION")

def bind_rows(recipes_raw, observations_raw, report):
    validation = reference.inspect_reference(observations_raw, report, recipes_raw)
    need(validation["all12_math_and_export_consistent"]
         and validation["all_complete_input_images_unchanged"],
         "actual reference has all24 unchanged input images and all12 exact exported results")
    specs = reference.frozen_recipes(recipes_raw)
    lines = observations_raw.splitlines(keepends=True)
    rows = []
    for spec, line in zip(specs, lines):
        observed = json.loads(line)
        need(reference.canonical(observed["spec"]) == reference.canonical(spec),
             "entire original recipe survives actual reference binding")
        need(set(observed["before"]) == {"base", "view", "seed"},
             "all original inputs were actually observed before backward")
        rows.append(dict(index=spec["index"], spec=spec, original=observed,
            original_record=dict(bytes=len(line), sha256=hashlib.sha256(line).hexdigest()),
            plan=planned_case(spec)))
    return rows, validation

def plan(recipes_raw):
    specs = reference.frozen_recipes(recipes_raw)
    rows = [planned_case(spec) for spec in specs]
    total_keys = ("snapshot_positions", "snapshot_fields", "planned_exchange_frames",
        "planned_owner_observations", "planned_ordered_events", "planned_domain_refusals",
        "planned_late_vjp_rollbacks", "planned_exported_gradients", "tensors_created", "tensors_released")
    totals = {key: sum(row[key] for row in rows) for key in total_keys}
    need([row["index"] for row in rows] == list(INDICES)
         and sum(row["domain"] == "supported" for row in rows) == 12
         and sum(row["domain"] == "unsupported" for row in rows) == 12,
         "all24 recipes with the declared12/12 implementation domain")
    return dict(schema="heptatorch.typed-vjp1555.fixed24-producer-plan.v1",
        status="DECLARED_NOT_EXECUTED", indices=list(INDICES), cases=rows, totals=totals,
        original_recipes=reference.identity(recipes_raw),
        raw_gradient_scope="reference-only; wire166 exposes only normalized export",
        actual_reference_successes=None, actual_reference_errors=None,
        actual_native_results=None)

if __name__ == "__main__":
    raise SystemExit("UNBOUND: actual own1555 SOURCE/cold and the new fixed24 reference are required.")
