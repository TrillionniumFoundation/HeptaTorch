"""Native binary transport and complete numerical/Owner assertions."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


s = module(HERE.parent / "rankn_index_views/support.py", "minmax_native_support")
cases = module(HERE / "cases.py", "minmax_native_cases")


def operation(left, right, action):
    return (60022, 1, action, left, right, 0, 0, 0)


def execute(run, sample, reference, number):
    name = sample["id"]
    owned, public, sources, source_tensors = [], [], [], []
    views = sample.get("views", [None, None])
    for index, recipe in enumerate(sample["tensors"]):
        if index and sample.get("same_input"):
            s.need(recipe == sample["tensors"][0] and views == [None, None], "exact same-input recipe")
            sources.append(sources[0]); source_tensors.append(source_tensors[0])
            continue
        label = name + f"/input{index}"
        values = run.call([s.create(run.wire, recipe), (147, 1, 2, run.wire.reference(1)),
                           (147, 1, 3, run.wire.reference(1))], label=label + "/create")
        root = source = values[0]["value"]
        current = run.observer.Memory(run.owner(label + "/created")["bytes"])
        observed = s.observed_tensor(current, root, cases.snapshot(recipe), values[1], values[2], is_view=False, base_handle=0)
        owned.append(root); public.append(root)
        current.population(owned, public)
        if views[index] is not None:
            values = run.call([(159, 1, 1, root, *views[index], 0, 0),
                               (147, 1, 2, run.wire.reference(1)), (147, 1, 3, run.wire.reference(1))], label=label + "/view")
            source = values[0]["value"]
            run.call([(147, 1, 5, root)], label=label + "/release-public-root")
            current = run.observer.Memory(run.owner(label + "/retained-root")["bytes"])
            observed = s.observed_tensor(current, source, reference["sources"][index], values[1], values[2],
                                         is_view=True, base_handle=root)
            owned.append(source); public.remove(root); public.append(source)
            current.population(owned, public)
        s.need(not observed["requires_grad"], "explicit noAD input population")
        sources.append(source); source_tensors.append(observed)
    current = run.observer.Memory(run.owner(name + "/both-inputs")["bytes"])
    current.population(owned, public)
    witnesses = {handle: run.observer.source_witness(current, handle) for handle in owned}
    outputs, output_tensors, successes, errors = [], [], [], 0
    for index, entry in enumerate(reference["results"]):
        label = name + f"/query{index}"
        command = operation(sources[0], sources[1], entry["action"])
        if entry["status"] == "error":
            run.call([command], label=label, error=entry["native_status"])
            errors += 1
            continue
        values = run.call([command, (147, 1, 2, run.wire.reference(1)),
                           (147, 1, 3, run.wire.reference(1))], label=label)
        handle = values[0]["value"]
        s.need(values[0]["opcode"] == 60022 and values[0]["payload"] == b""
               and handle not in [*owned, *outputs], "fresh independent minimum/maximum handle")
        after = run.observer.Memory(run.owner(label + "/owner")["bytes"])
        result = s.observed_tensor(after, handle, entry["snapshot"], values[1], values[2], is_view=False, base_handle=0)
        others = [*source_tensors, *output_tensors]
        s.need(not result["requires_grad"] and result["dtype"] == s.DTYPE[reference["common_dtype"]]
               and all(result["storage"] != other["storage"] for other in others)
               and all(result["version_handle"] != other["version_handle"] for other in others),
               "correct promoted dtype and independent noAD Tensor/Storage/Version")
        for previous in [*owned, *outputs]:
            s.need(run.observer.source_witness(after, previous) == run.observer.source_witness(current, previous),
                   "both inputs, retained roots and previous outputs remain byte-identical")
        outputs.append(handle); output_tensors.append(result); successes.append(entry)
        after.population([*owned, *outputs], [*public, *outputs])
        current = after
    for handle, witness in witnesses.items():
        s.need(run.observer.source_witness(current, handle) == witness,
               "complete original input witnesses and all retained roots unchanged")
    run.call([(147, 1, 5, handle) for handle in public], label=name + "/release-inputs")
    after = run.observer.Memory(run.owner(name + "/outputs-survive")["bytes"])
    after.population(outputs, outputs)
    if outputs:
        values = run.call([command for handle in outputs for command in ((147, 1, 2, handle), (147, 1, 3, handle))],
                          label=name + "/read-survivors", readonly=True)
        for index, (handle, entry) in enumerate(zip(outputs, successes)):
            s.observed_tensor(after, handle, entry["snapshot"], values[2 * index], values[2 * index + 1],
                              is_view=False, base_handle=0)
    run.call([operation(sources[0], sources[1], 1)], label=name + "/stale-input", error=1)
    if outputs:
        run.call([(147, 1, 5, handle) for handle in outputs], label=name + "/release-results")
    run.observer.Memory(run.owner(name + "/reclaimed")["bytes"]).population([], [])
    common = s.DTYPE[reference["common_dtype"]]
    return dict(index=number, id=name, input_sha256=cases.digest(sample), calls=len(reference["results"]),
                success_calls=len(outputs), error_calls=errors,
                compared_elements=sum(row["snapshot"]["numel"] for row in successes),
                retained_views=sum(view is not None for view in views), same_input=bool(sample.get("same_input")),
                conversion_candidate_operands=sum(recipe["dtype"] != common for recipe in sample["tensors"]),
                converted_operands=len(outputs) * sum(recipe["dtype"] != common for recipe in sample["tensors"]),
                inputs_unchanged=True, outputs_survive_inputs=True, all_owners_reclaimed=True,
                no_temporary_owner_leak=True, end_frame=run.session.frames, status="PASS")
