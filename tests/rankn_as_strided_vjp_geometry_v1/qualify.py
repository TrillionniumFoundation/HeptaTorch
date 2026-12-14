#!/usr/bin/env python3
"""Execute native explicit VJPs against every fresh actual Torch reference record."""
import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRODUCTION = ROOT / "tools/current_runtime/rankn_as_strided_vjp_geometry_v1"
PINS = {
    "tests/rankn_as_strided_vjp_geometry_v1/base_cases.py": "1a9f68fd7e9b49ca9e9c6fe62c9d126b7271e75e87a2c4eac896b378e08aaf30",
    "tests/differentiable_view_native_review/protocol.py": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9",
    "tests/differentiable_view_native_review/owner_client.py": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b",
    "tests/rankn_views/observer.py": "8af3e34c5612c7663446b378952912f98735b151099928ae8b0f373bbbec2881",
    "tests/rankn_tensor/observer.py": "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547",
}
WIDTH = {0: 4, 1: 1, 2: 8, 4: 8, 5: 2, 6: 2}


def need(condition, message):
    if not condition:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


cases = load(HERE / "cases.py", "vjp209_native_inputs")


def source_inventory():
    paths = [HERE / name for name in ("cases.py", "base_cases.py", "reference.py", "qualify.py", "collect.py")]
    paths += [ROOT / relative for relative in PINS]
    paths += sorted(path for path in PRODUCTION.iterdir() if path.suffix in (".py", ".hepta"))
    result = {}
    for path in paths:
        relative, raw = str(path.relative_to(ROOT)), path.read_bytes()
        digest = sha(raw)
        if relative in PINS:
            need(digest == PINS[relative], "entire immutable helper: " + relative)
        result[relative] = dict(bytes=len(raw), sha256=digest)
    return result


def source_binding(build_path, build):
    """Bind every newly executed HIA body and the dispatcher to actual build input."""
    runtime = build_path.resolve().parent / "runtime.hepta"
    raw = runtime.read_bytes()
    need(sha(raw) == build["source_sha256"], "complete actually compiled runtime source")
    composer = load(PRODUCTION / "compose.py", "geometry209_source_composer")
    functions = composer.functions(raw)
    additions = composer.functions(b"".join((PRODUCTION / name).read_bytes() for name in composer.MODULES))
    need(tuple(additions) == composer.NAMES, "complete new function inventory")
    for name, body in additions.items():
        need(functions.get(name) == body, (name, "exact new HIA body appears in actual build"))
    routers = [body.replace(("fn " + name + "(").encode(), b"fn command(", 1)
               for name, body in functions.items()]
    need(composer.DISPATCH in routers, "full opcode209 router retained in actual source")
    need(len(functions) == build["functions"], "all actual source function definitions")
    return dict(runtime_sha256=sha(raw), runtime_bytes=len(raw), functions=len(functions),
                exact_new_functions=list(additions), complete_opcode209_router_present=True)


def geometry(dtype, specification, storage):
    words = [dtype, len(specification["shape"]), specification["offset"], storage,
             *specification["shape"], *specification["strides"]]
    return struct.pack("<" + "Q" * len(words), *words)


def create(wire, dtype, specification):
    raw = bytes.fromhex(specification["physical_hex"])
    packed = geometry(dtype, specification, specification["storage_elements"])
    return (147, 1, 1, wire.Payload(packed), len(packed), wire.Payload(raw), len(raw), 0)


def view_command(wire, dtype, base, recipe):
    specification = recipe["view"]
    axes = specification["retained_permutation"]
    if axes is not None:
        raw = struct.pack("<" + "Q" * len(axes), *axes)
        return (159, 1, 2, base, wire.Payload(raw), len(axes), 0, 0)
    packed = geometry(dtype, specification, recipe["base"]["storage_elements"])
    return (147, 1, 6, base, wire.Payload(packed), len(packed), 0, 0)


def operation(base, view, grad):
    return (209, 1, 1, base, view, grad, 0, 0)


class Run:
    def __init__(self, binary, output, wire, observer):
        self.wire, self.observer = wire, observer
        self.session = wire.Session(binary, directory=output / "transport")
        self.log = (output / "checks.jsonl").open("x")
        self.counts = dict(frames=0, owner_reads=0, readonly_checks=0,
                           rollback_checks=0, rollback_bytes=0, metadata_checks=0,
                           source_witness_checks=0, population_checks=0)

    def owner(self, label):
        state = self.session.owner()
        self.counts["owner_reads"] += 1
        self.log.write(json.dumps(dict(kind="owner", label=label, frame=self.session.frames,
            pointer=state["pointer"], bytes=state["length"], sha256=sha(state["bytes"])),
            sort_keys=True) + "\n")
        return state

    def call(self, commands, label, expected=0):
        before = self.owner(label + "/before") if expected else None
        request = self.wire.packet(commands)
        response = self.session.exchange(request)
        status, records = self.wire.parse(response)
        self.counts["frames"] += 1
        self.log.write(json.dumps(dict(kind="frame", label=label, frame=self.session.frames,
            expected_status=expected, observed_status=status, commands=len(commands),
            request_sha256=sha(request), response_sha256=sha(response)), sort_keys=True) + "\n")
        self.log.flush()
        need(status == expected, (label, "native transaction status", status, expected))
        if expected:
            after = self.owner(label + "/after")
            need(before == after, (label, "entire Owner bytes, extent and actual identity rollback"))
            need(not records, (label, "no partial replies on a failed transaction"))
            self.counts["rollback_checks"] += 1
            self.counts["rollback_bytes"] += before["length"]
        else:
            need(len(records) == len(commands) and
                 [r["opcode"] for r in records] == [c[0] for c in commands],
                 (label, "complete successful response count and opcode order"))
        return records

    def snapshot(self, handles, label, owned=None):
        before = self.owner(label + "/before")
        commands = [command for handle in handles
                    for command in ((147, 1, 2, handle), (147, 1, 3, handle))]
        records = self.call(commands, label + "/query")
        after = self.owner(label + "/after")
        need(before["bytes"] == after["bytes"] and before["length"] == after["length"],
             (label, "all query/read calls preserve complete Owner bytes"))
        self.counts["readonly_checks"] += 1
        memory = self.observer.Memory(after["bytes"])
        tensors = memory.population(handles if owned is None else owned, handles)
        self.counts["population_checks"] += 1
        for index, handle in enumerate(handles):
            query, read = records[index * 2:index * 2 + 2]
            tensor = tensors[handle]
            words = [1, tensor["dtype"], tensor["rank"], tensor["numel"], tensor["offset"],
                     tensor["storage_bytes"] // tensor["width"], tensor["storage"],
                     tensor["version_handle"], tensor["version"], 0, int(tensor["is_view"]),
                     tensor["base_handle"], tensor["geometry_hold"], tensor["geometry_bytes"],
                     *tensor["shape"], *tensor["strides"]]
            need(query["value"] == read["value"] == handle and
                 query["payload"] == struct.pack("<" + "Q" * len(words), *words) and
                 read["payload"].hex() == tensor["logical_hex"],
                 (label, "complete public metadata and raw values bind the physical Tensor", handle))
            self.counts["metadata_checks"] += 1
        return memory, tensors

    def sources_unchanged(self, before, after, handles):
        for handle in handles:
            self.observer.unchanged_source(
                self.observer.source_witness(before, handle),
                self.observer.source_witness(after, handle), 0)
            self.counts["source_witness_checks"] += 1

    def release(self, handles, label):
        records = self.call([(147, 1, 5, handle) for handle in handles], label)
        need(all(record["value"] == 1 and record["payload"] == b"" for record in records),
             (label, "exact release acknowledgments"))

    def empty(self, label):
        memory = self.observer.Memory(self.owner(label)["bytes"])
        memory.population([], [])
        self.counts["population_checks"] += 1

    def finish(self):
        self.session.finish()
        self.log.close()


def load_reference(directory):
    raw = (directory / "observations.jsonl").read_bytes()
    report = json.loads((directory / "report.json").read_bytes())
    need(report["status"] == "PASS_ACTUAL_TORCH_COLLECTION" and
         report["torch_version"] == "2.15.0+cpu" and report["threads"] == 1 and
         report["cpu_capability"] == "AVX2" and report["observations_sha256"] == sha(raw),
         "entire fresh fixed-version actual Torch reference")
    need(report["source_files"] == {name: sha((HERE / name).read_bytes())
                                    for name in ("cases.py", "base_cases.py", "reference.py")},
         "complete oracle input producers")
    rows = [json.loads(line) for line in raw.splitlines()]
    recipes = list(cases.records())
    need(len(rows) == len(recipes) == cases.TOTAL, "every reference case is present")
    for index, (row, recipe) in enumerate(zip(rows, recipes)):
        need(row["index"] == index and row["input"] == recipe and row["status"] == "success" and
             row["input_storage_and_versions_unchanged"] is True,
             (index, "unfiltered literal input and actual reference output"))
        result = row["materialized_gradient"]
        need(result["shape"] == recipe["base"]["shape"] and result["version"] == 0 and
             not result["is_view"] and result["base_is_none"] and not result["requires_grad"] and
             result["is_leaf"] and result["grad_fn"] is None and result["offset"] == 0 and
             result["physical_hex"] == result["logical_hex"] and
             result["storage_bytes"] == math.prod(result["shape"]) * WIDTH[recipe["dtype"]],
             (index, "materialized gradient contract from actual reference"))
    need(report["counts"]["native_supported"] == cases.SUPPORTED and
         report["counts"]["declared_deferred"] == cases.DEFERRED and
         report["counts"]["exhaustive_uint16_incoming_words"] == cases.EXHAUSTIVE_WORDS,
         "fixed supported/deferred/exhaustive population")
    return report, rows


def compare_result(tensor, row, input_tensors):
    expected = row["materialized_gradient"]
    for key in ("shape", "strides", "numel", "offset", "storage_bytes", "physical_hex", "logical_hex"):
        need(tensor[key] == expected[key], (row["index"], "literal actual materialized VJP", key))
    need(tensor["dtype"] == row["input"]["dtype"] and tensor["version"] == 0 and
         not tensor["is_view"] and not tensor["requires_grad"] and tensor["base_handle"] == 0 and
         tensor["public_count"] == 1 and tensor["internal_references"] == 0 and
         tensor["view_children"] == 0 and tensor["storage_references"] == 1 and
         tensor["version_references"] == 1,
         (row["index"], "ordinary output, private Storage and Version, exact ownership"))
    need(tensor["storage"] not in {source["storage"] for source in input_tensors} and
         tensor["version_handle"] not in {source["version_handle"] for source in input_tensors},
         (row["index"], "output independent of every operand"))


def one_case(run, row):
    recipe, index = row["input"], row["index"]
    label = f'case-{index}-{recipe["label"]}'
    a, b = run.call([create(run.wire, recipe["dtype"], recipe["base"]),
                     create(run.wire, recipe["dtype"], recipe["grad"])], label + "/create")
    base, grad = a["value"], b["value"]
    v, = run.call([view_command(run.wire, recipe["dtype"], base, recipe)], label + "/view")
    view = v["value"]
    handles = [base, view, grad]
    before, inputs = run.snapshot(handles, label + "/before")
    for handle, specification in ((base, recipe["base"]), (view, recipe["view"]), (grad, recipe["grad"])):
        tensor = inputs[handle]
        need(tensor["dtype"] == recipe["dtype"] and tensor["shape"] == specification["shape"] and
             tensor["strides"] == specification["strides"] and tensor["offset"] == specification["offset"],
             (label, "complete physical operand geometry"))
        if "physical_hex" in specification:
            need(tensor["physical_hex"] == specification["physical_hex"],
                 (label, "complete input Storage bytes"))
    need(inputs[base]["storage"] == inputs[view]["storage"] and
         inputs[base]["version_handle"] == inputs[view]["version_handle"] and
         inputs[view]["is_view"] == (recipe["view"]["retained_permutation"] is not None),
         (label, "actual alias and declared retained view edge"))
    expected = 0 if recipe["native_supported"] else 7
    results = run.call([operation(base, view, grad)], label + "/vjp", expected)
    if recipe["native_supported"]:
        result = results[0]
        output = result["value"]
        need(output not in handles and result["payload"] == b"", (label, "fresh published Tensor handle"))
        after, tensors = run.snapshot([*handles, output], label + "/after")
        run.sources_unchanged(before, after, handles)
        compare_result(tensors[output], row, list(inputs.values()))
        run.release([output, view, base, grad], label + "/release")
    else:
        after, _ = run.snapshot(handles, label + "/after-deferred")
        need(before.raw == after.raw, (label, "declared deferred input leaves all Owner bytes unchanged"))
        run.release([view, base, grad], label + "/release-deferred")
    run.empty(label + "/empty")
    run.call([operation(base, view, grad)], label + "/stale", expected=1)


def controls(run):
    counts = dict(malformed=0, handle_refusals=0, mismatch_refusals=0,
                  nonfloating_refusals=0, strict_leaf_refusals=0,
                  late_transaction_rollbacks=0, alias_successes=0,
                  output_independence=0, released_input_survival=0)
    malformed = [
        (209, 0, 1, 0, 0, 0, 0, 0), (209, 2, 1, 0, 0, 0, 0, 0),
        (209, 1, 0, 0, 0, 0, 0, 0), (209, 1, 2, 0, 0, 0, 0, 0),
        (209, 1, 1, 0, 0, 0, 1, 0), (209, 1, 1, 0, 0, 0, 0, 1),
        (209, 1, 1, 0, 0, 0, (1 << 64) - 1, (1 << 64) - 1),
    ]
    for index, command in enumerate(malformed):
        run.call([command], f"malformed-{index}", expected=7)
        counts["malformed"] += 1

    def specification(dtype, shape):
        count = math.prod(shape)
        raw = bytes(count * WIDTH[dtype])
        if dtype in cases.DTYPES:
            raw = cases.raw(dtype, count, "special0")
        return dict(shape=shape, strides=cases.contiguous(shape), offset=0,
                    storage_elements=count, physical_hex=raw.hex())

    for dtype in cases.DTYPES:
        label = f"controls-{dtype}"
        spec = specification(dtype, [2, 3])
        b, g, wrong_shape, wrong_dtype = run.call([
            create(run.wire, dtype, spec), create(run.wire, dtype, spec),
            create(run.wire, dtype, specification(dtype, [6])),
            create(run.wire, 4 if dtype != 4 else 0,
                   specification(4 if dtype != 4 else 0, [2, 3]))], label + "/create")
        base, grad, bad_shape, bad_dtype = [record["value"] for record in (b, g, wrong_shape, wrong_dtype)]
        handles = [base, grad, bad_shape, bad_dtype]
        before, initial = run.snapshot(handles, label + "/before")
        for position in (3, 4, 5):
            command = list(operation(base, base, grad))
            command[position] = 0
            run.call([command], label + f"/bad-handle-{position}", expected=1)
            counts["handle_refusals"] += 1
        for name, command in (
            ("shape", operation(base, base, bad_shape)),
            ("dtype", operation(base, base, bad_dtype)),
            ("storage", operation(base, grad, grad)),
        ):
            run.call([command], label + "/mismatch-" + name, expected=2)
            counts["mismatch_refusals"] += 1
        run.call([operation(base, base, grad), (209, 1, 2, 0, 0, 0, 0, 0)],
                 label + "/allocate-then-malformed", expected=7)
        run.call([operation(base, base, grad), (204, 1, 2, base, 1, 1, 0, 0),
                  operation(base, base, bad_shape)], label + "/allocate-fill-then-mismatch", expected=2)
        counts["late_transaction_rollbacks"] += 2
        after, _ = run.snapshot(handles, label + "/after-rollbacks")
        need(before.raw == after.raw, (label, "allocation, mutation and late failure restore whole Owner"))
        result, = run.call([operation(base, base, base)], label + "/same-handle")
        output = result["value"]
        after, tensors = run.snapshot([*handles, output], label + "/after-alias")
        run.sources_unchanged(before, after, handles)
        need(tensors[output]["logical_hex"] == initial[base]["logical_hex"] and
             tensors[output]["physical_hex"] == initial[base]["logical_hex"] and
             tensors[output]["version"] == 0 and tensors[output]["storage"] != initial[base]["storage"] and
             tensors[output]["version_handle"] != initial[base]["version_handle"],
             (label, "identity VJP reads aliased incoming bits into independent output"))
        counts["alias_successes"] += 1
        before_mutation = after
        filled, = run.call([(204, 1, 2, output, 1, 0, 0, 0)], label + "/mutate-output")
        need(filled["value"] == 1 and filled["payload"] == b"", "fill acknowledgment")
        after, changed = run.snapshot([*handles, output], label + "/after-output-mutation")
        run.sources_unchanged(before_mutation, after, handles)
        need(changed[output]["version"] == 1 and
             changed[output]["physical_hex"] == bytes(6 * WIDTH[dtype]).hex(),
             (label, "only independent output Storage and Version changed"))
        counts["output_independence"] += 1
        run.release(handles, label + "/release-inputs")
        after, remaining = run.snapshot([output], label + "/output-survives")
        need(remaining[output]["version"] == 1 and
             remaining[output]["physical_hex"] == bytes(6 * WIDTH[dtype]).hex(),
             (label, "output survives release of all inputs"))
        counts["released_input_survival"] += 1
        run.release([output], label + "/release-output")
        run.empty(label + "/empty")
        leaf, = run.call([create(run.wire, dtype, spec)], label + "/leaf-create")
        leaf_handle = leaf["value"]
        run.call([(202, 1, 1, leaf_handle)], label + "/leaf-enable")
        run.call([operation(leaf_handle, leaf_handle, leaf_handle)], label + "/leaf-deferred", expected=7)
        counts["strict_leaf_refusals"] += 1
        run.call([(202, 1, 4, leaf_handle)], label + "/leaf-release")
        run.empty(label + "/leaf-empty")
    for dtype in (1, 2):
        result, = run.call([create(run.wire, dtype, specification(dtype, [3]))],
                          f"nonfloating-{dtype}/create")
        handle = result["value"]
        run.call([operation(handle, handle, handle)], f"nonfloating-{dtype}/vjp", expected=7)
        counts["nonfloating_refusals"] += 1
        run.release([handle], f"nonfloating-{dtype}/release")
        run.empty(f"nonfloating-{dtype}/empty")
    return counts


def retained_base_controls(run, rows):
    counts = dict(retained_base_after_root_release=0, actual_reference_comparisons=0,
                  source_mutation_output_independence=0, all_input_release_survival=0)
    for dtype in cases.DTYPES:
        row, = [row for row in rows if row["input"]["dtype"] == dtype and
                row["input"]["label"] == "transpose-input-flat-view" and
                row["input"]["incoming_layout"] == "contiguous" and
                row["input"]["pattern"] == "special2"]
        recipe = row["input"]
        label = f"retained-base-{dtype}"
        root_spec = dict(recipe["base"], shape=[3, 2], strides=[2, 1])
        root_row, grad_row = run.call([create(run.wire, dtype, root_spec),
                                      create(run.wire, dtype, recipe["grad"])], label + "/create")
        root, grad = root_row["value"], grad_row["value"]
        axes = struct.pack("<2Q", 1, 0)
        base_row, = run.call([(159, 1, 2, root, run.wire.Payload(axes), 2, 0, 0)],
                            label + "/retained-base")
        base = base_row["value"]
        view_row, = run.call([view_command(run.wire, dtype, base, recipe)], label + "/view")
        view = view_row["value"]
        run.release([root], label + "/release-public-root")
        handles = [base, view, grad]
        owned_inputs = [root, *handles]
        before, inputs = run.snapshot(handles, label + "/before", owned=owned_inputs)
        need(inputs[base]["is_view"] and inputs[base]["base_handle"] == root and
             inputs[base]["shape"] == recipe["base"]["shape"] and
             inputs[base]["strides"] == recipe["base"]["strides"] and
             inputs[base]["physical_hex"] == recipe["base"]["physical_hex"],
             (label, "retained noncanonical primal after public root release"))
        result, = run.call([operation(base, view, grad)], label + "/vjp")
        output = result["value"]
        after, tensors = run.snapshot([*handles, output], label + "/after",
                                      owned=[*owned_inputs, output])
        run.sources_unchanged(before, after, owned_inputs)
        compare_result(tensors[output], row, list(inputs.values()))
        counts["retained_base_after_root_release"] += 1
        counts["actual_reference_comparisons"] += 1
        run.call([(204, 1, 2, base, 1, 0, 0, 0)], label + "/mutate-retained-base")
        _, changed = run.snapshot([*handles, output], label + "/after-mutation",
                                  owned=[*owned_inputs, output])
        need(changed[base]["version"] == changed[view]["version"] == 1 and
             changed[output] == tensors[output],
             (label, "source mutation changes its shared Version but leaves independent result exact"))
        counts["source_mutation_output_independence"] += 1
        run.release(handles, label + "/release-all-inputs")
        _, surviving = run.snapshot([output], label + "/result-survives")
        need(surviving[output] == tensors[output], (label, "all result metadata and bytes survive"))
        counts["all_input_release_survival"] += 1
        run.release([output], label + "/release-result")
        run.empty(label + "/empty")
        run.call([operation(root, root, root)], label + "/stale-root", expected=1)
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    inventory = source_inventory()
    reference, rows = load_reference(args.reference.resolve(strict=True))
    build_bytes = args.build_report.read_bytes()
    build = json.loads(build_bytes)
    binary_sha = sha(args.binary.read_bytes())
    need(build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["native_sha256"] == binary_sha and
         build["functions"] >= 1931 and not build["objects_reused"] and build["all_inputs_unchanged"],
         "fresh actual native successor build and exact image identity")
    binding = source_binding(args.build_report, build)
    wire = load(ROOT / "tests/differentiable_view_native_review/protocol.py", "vjp209_fixed_wire")
    observer = load(ROOT / "tests/rankn_views/observer.py", "vjp209_fixed_owner_observer")
    run = Run(args.binary.resolve(strict=True), output, wire, observer)
    counts = dict(reference_cases=0, supported_successes=0, declared_deferred_refusals=0,
                  original_rank5_geometry_successes=0, exhaustive_uint16_cases=0,
                  exhaustive_uint16_incoming_words=0)
    try:
        run.call([], "initialize")
        for row in rows:
            one_case(run, row)
            recipe = row["input"]
            counts["reference_cases"] += 1
            counts["supported_successes" if recipe["native_supported"] else "declared_deferred_refusals"] += 1
            counts["original_rank5_geometry_successes"] += recipe["label"] == "original-hold-rank5-geometry"
            if recipe["pattern"] == "all16":
                counts["exhaustive_uint16_cases"] += 1
                counts["exhaustive_uint16_incoming_words"] += 65536
        additional = controls(run)
        additional["retained_base"] = retained_base_controls(run, rows)
        run.finish()
        need(sha(args.binary.read_bytes()) == binary_sha and args.build_report.read_bytes() == build_bytes,
             "exact native image and build identity unchanged")
        need(source_inventory() == inventory, "every test producer and physical reader unchanged")
        need(source_binding(args.build_report, build) == binding, "compiled HIA input unchanged")
        need("torch" not in sys.modules, "native gate does not import Torch")
        report = {
            "schema": "heptatorch.rankn-as-strided-vjp-geometry.native.v1",
            "status": "PASS_NATIVE_NONOVERLAP_GEOMETRY_VJP",
            "binary_sha256": binary_sha, "source_sha256": build["source_sha256"],
            "build_report_sha256": sha(build_bytes), "counts": counts, "controls": additional,
            "physical_checks": run.counts, "test_source_files": inventory,
            "actual_source_binding": binding,
            "reference_report_sha256": sha((args.reference / "report.json").read_bytes()),
            "reference_observations_sha256": reference["observations_sha256"],
            "all_test_inputs_unchanged": True, "wire_requests_responses_retained": True,
            "complete_owner_bytes_checked_during_execution": True,
            "complete_owner_bytes_archive_replayed": False, "native_executed": True,
            "torch_imported_by_native_gate": False, "materialized_vjp_only": True,
            "automatic_autograd_graph_implemented": False, "overlap_reductions_implemented": False,
            "original_ad_fill_cases_36_39_closed": False, "full_pytorch_rewrite_complete": False,
        }
        (output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
        print(json.dumps(report, sort_keys=True))
    except BaseException:
        (output / "failure.json").write_text(json.dumps(dict(
            status="FAIL_NATIVE_NONOVERLAP_GEOMETRY_VJP", counts=counts,
            physical_checks=run.counts, traceback=traceback.format_exc()), indent=2) + "\n")
        try:
            run.finish()
        except BaseException:
            pass
        raise


if __name__ == "__main__":
    main()

