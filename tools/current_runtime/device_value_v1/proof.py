"""Complete new device scalar source checks and changed-source controls."""
from pathlib import Path
import hashlib
import importlib.util
import json

HERE = Path(__file__).resolve().parent


def need(ok, reason):
    if not ok:
        raise ValueError("device value source proof: " + reason)


def module(path, name):
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    need(path.read_bytes() == raw, "entire pure source module stable")
    return result


def prove(source, added):
    model = module(HERE / "scalar_model.py", "complete_device_scalar_model")
    spec = module(HERE / "specification.py", "independent_device_source_specification")
    _, functions, facts = model.parse(source)
    evaluator = model.Model(functions)
    observations = []
    def call(name, arguments, expected):
        actual = evaluator.call(name, arguments)
        need(actual == expected, "entire scalar outcome: " + repr((name, arguments, actual, expected)))
        observations.append((name, arguments, actual))
        return actual
    def parse(raw):
        state = 0
        for byte in raw:
            state = evaluator.call("heptatorch_device_parse_step", [state, byte])
        return call("heptatorch_device_parse_finish", [state], spec.parse(raw))
    raw_cases = spec.parser_cases()
    for raw in raw_cases:
        parse(raw)
    call("heptatorch_device_parse_step", [0, 256], spec.BAD_BYTE)
    call("heptatorch_device_parse_step", [0, spec.U64], spec.BAD_BYTE)
    for state in (spec.BAD_BYTE, spec.BAD_STATE, 1 << 60, spec.U64):
        final = spec.status(9 if state == spec.BAD_BYTE else 13)
        call("heptatorch_device_parse_finish", [state], final)
        call("heptatorch_device_parse_step", [state, 97],
             spec.BAD_BYTE if state == spec.BAD_BYTE else spec.BAD_STATE)
    for kind in tuple(range(21)) + (21, 255, spec.U64):
        for index in spec.BOUNDARIES:
            for mode in (0, 1, 2, 3, spec.U64):
                call("heptatorch_device_from_parts", [kind, index, mode], spec.parts(kind, index, mode))
    descriptors = [(kind << 16) | byte for kind in range(21) for byte in spec.INDEX_BYTES]
    for descriptor in descriptors + list(spec.INVALID_DESCRIPTORS):
        for operation in tuple(range(11)) + (spec.U64,):
            call("heptatorch_device_property", [descriptor, operation],
                 spec.property_value(descriptor, operation))
        for style in (0, 1, 2, 3, 4, spec.U64):
            offsets = (0, 1, 13, 63, spec.U64)
            if spec.descriptor_valid(descriptor) and style < 4:
                offsets = tuple(range(len(spec.strings(descriptor)[style])+2)) + (63, spec.U64)
            for offset in offsets:
                call("heptatorch_device_format_byte", [descriptor, style, offset],
                     spec.format_byte(descriptor, style, offset))
        for index in (0, 127, 128, 255, 256, 2**63-1, 2**63, spec.U64):
            for present in (0, 1, 2, spec.U64):
                call("heptatorch_device_explicit_index", [descriptor, index, present],
                     spec.explicit(descriptor, index, present))
        for other in (0, 255, 65536, 65791, descriptor, 1 << 32, spec.U64):
            for operation in (0, 1, 2, 3, 4, 5, 6, spec.U64):
                call("heptatorch_device_compare", [descriptor, other, operation],
                     spec.compare(descriptor, other, operation))
    expected_blocks = {name + "/" + block for name in added for block in functions[name]["blocks"]}
    expected_edges = {name + "/" + block_name + "->" + arm["target"]
        for name in added for block_name, block in functions[name]["blocks"].items()
        for arm in block["terminator"]["arms"]}
    need(evaluator.blocks & expected_blocks == expected_blocks
         and evaluator.edges & expected_edges == expected_edges,
         "every added block and every added directed branch is exercised by the source model")
    digest = hashlib.sha256()
    for row in observations:
        digest.update((json.dumps(row, separators=(",", ":"), allow_nan=False)+"\n").encode("ascii"))
    return dict(schema="heptatorch.device-value.pure-source-proof.v1",
        complete_source=hashlib.sha256(source).hexdigest(), static_hia=facts,
        new_functions=len(added), new_blocks=len(expected_blocks), new_edges=len(expected_edges),
        parser_cases=len(raw_cases), observed_top_level_results=len(observations),
        whole_observation_sha256=digest.hexdigest(), exercised_blocks=sorted(evaluator.blocks & expected_blocks),
        exercised_edges=sorted(evaluator.edges & expected_edges),
        checked_shift_values={key:sorted(values) for key, values in sorted(evaluator.shifts.items())},
        checked_nonzero_divisors={key:sorted(values) for key, values in sorted(evaluator.divisors.items())},
        source_model_only=True, HIA_executed=False, Torch_executed=False)


def controls(source, mutations, added):
    results = []
    original_sha = hashlib.sha256(source).hexdigest()
    for mutation in mutations:
        before, after = mutation["before"].encode("ascii"), mutation["after"].encode("ascii")
        need(before and after and before != after and source.count(before) == 1,
             "one exact complete changed-source control")
        changed = source.replace(before, after)
        try:
            prove(changed, added)
        except (ValueError, KeyError, AssertionError) as error:
            results.append(dict(label=mutation["label"], rejected=True,
                error_class=type(error).__name__, complete_error=str(error),
                changed_source_sha256=hashlib.sha256(changed).hexdigest()))
        else:
            raise ValueError("changed-source control escaped: " + mutation["label"])
    need(hashlib.sha256(source).hexdigest() == original_sha,
         "complete original source retained after controls")
    return results
