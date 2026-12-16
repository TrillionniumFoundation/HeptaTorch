#!/usr/bin/env python3
"""Complete original eight-export wire plus actual device references and raw ABI controls."""
import hashlib
import importlib.util
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
PARENT = ROOT / "tests/dtype_properties_qualification_v1/cases.py"
PARENT_PIN = dict(bytes=9579, sha256="e0973941bbd26b1f13f25e670c1384bbc3f399df61f9d2f53203fb12e96ac862")
SOURCE_PINS = {
    "actual.py": dict(bytes=18050, sha256="a5bb387d3bac672982ed4809a94cb86e5bbd961e713cb247868483301901475b"),
    "raw_controls.py": dict(bytes=6485, sha256="6ecbcc3ae41d42b1661a77f3a348249b5a892ceec873879d2b3bb79376b6e90e"),
}
REFERENCE_SUBSET = ROOT / "tests/device_value_reference_v1/subset.py"
REFERENCE_SUBSET_PIN = dict(bytes=2189, sha256="22a9bbdc871eb184ace98de18a39c1510e53cdc97c26c7a06a8a57f9e129ce92")
SCOPE_NAMES = {"string-parser":"parser", "string-explicit-index":"explicit_index",
               "device-comparison":"value_comparison",
               "frontend-observation-only":"frontend_observation_only"}
SYMBOLS = ("heptatorch_can_cast", "heptatorch_promote_types", "heptatorch_dtype_bind",
           "heptatorch_dtype_keyword", "heptatorch_dtype_finish",
           "heptatorch_native_can_cast", "heptatorch_native_promote_types",
           "heptatorch_dtype_property", "heptatorch_device_parse_step",
           "heptatorch_device_parse_finish", "heptatorch_device_from_parts",
           "heptatorch_device_explicit_index", "heptatorch_device_property",
           "heptatorch_device_format_byte", "heptatorch_device_compare")
ARITIES = (2, 2, 7, 2, 3, 2, 2, 3, 2, 1, 3, 3, 2, 3, 3)
MAGIC = b"HIADEV01"
U64 = (1 << 64) - 1
CHAIN = 1 << 63
OPAQUE = 1 << 62
ROW_LIMIT = 1000000


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def module(path, name, pin):
    raw = path.read_bytes()
    need(identity(raw) == pin, "whole fixed fixture input: " + str(path))
    specification = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(specification)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(path.read_bytes() == raw, "whole fixture input unchanged during import")
    return value


def parent():
    return module(PARENT, "device_complete_original_property_cases", PARENT_PIN)


def validate_row(row):
    encoded, args, expected = row["symbol"], row["args"], row["expected"]
    need(type(encoded) is int and 0 <= encoded <= U64
         and type(expected) is int and 0 <= expected <= U64
         and type(args) is list,
         "complete scalar request representation")
    symbol = encoded & ~(CHAIN | OPAQUE)
    need(0 <= symbol < len(SYMBOLS) and len(args) == ARITIES[symbol]
         and all(type(value) is int and 0 <= value <= U64 for value in args),
         "exact typed arity and all uint64 arguments")
    chained, opaque = bool(encoded & CHAIN), bool(encoded & OPAQUE)
    if opaque:
        need(symbol == 8 and args[0] == 0 and args[1] <= 255 and expected == 0,
             "only parser bytes use opaque-state and expectation placeholders")
    elif chained:
        need(symbol == 9 and args[0] == 0, "only finish consumes an opaque chain")
    return symbol, chained, opaque


def fixtures(public_rows, primary_rows, native_packed, property_packed,
             property_population, device_actual):
    original = parent()
    old_wire, old_rows, old_population = original.fixtures(
        public_rows, primary_rows, native_packed, property_packed, property_population)
    need(original.SYMBOLS == SYMBOLS[:8] and original.ARITIES == ARITIES[:8]
         and len(old_rows) == old_population["total_native_calls_per_load"] == 86122
         and old_population["total_foreign_calls"] == 688976,
         "all original eight-export actual/control calls remain required")
    expansion = module(HERE / "actual.py", "device_actual_reference_expansion",
                       SOURCE_PINS["actual.py"])
    raw_controls = module(HERE / "raw_controls.py", "device_raw_ABI_contract_controls",
                          SOURCE_PINS["raw_controls.py"])
    subset = module(REFERENCE_SUBSET, "device_independent_result_free_scope", REFERENCE_SUBSET_PIN)
    recipes = [row["request"] for row in device_actual["python_rows"]]
    selected = expansion.selection(recipes)
    need(len(recipes) == 43688 and selected["selection_uses_actual_outcomes"] is False
         and {row["index"]:SCOPE_NAMES[row["route"]]
              for row in selected["complete_partition"]} == subset.partition(recipes),
         "both complete independent recipe-only partitions agree before actual expansion")
    actual_rows, actual_population = expansion.expand(device_actual)
    need(actual_population["python_selection"] == selected,
         "every selected actual return and failure retains the complete result-free partition")
    control_rows, control_population = raw_controls.fixtures()
    rows = old_rows + actual_rows + control_rows
    need(len(rows) <= ROW_LIMIT, "the unchanged complete native fixture row bound")
    wire = bytearray(MAGIC + struct.pack("<Q", len(rows)))
    active = False
    for row in rows:
        symbol, chained, opaque = validate_row(row)
        if opaque:
            need(active if chained else not active,
                 "opaque continuation requires exactly one active complete parser")
            active = True
        elif chained:
            need(active, "finish consumes an actual prior parser state")
            active = False
        else:
            need(not active, "no unrelated call interleaves a complete parser chain")
        wire.extend(struct.pack("<9Q", row["symbol"],
                    *(row["args"] + [0] * (7-len(row["args"]))), row["expected"]))
    need(not active, "every actual parser chain reaches its complete finish")
    wire = bytes(wire)
    need(rows[:86122] == old_rows and len(wire) == 16 + 72*len(rows)
         and original.MAGIC + struct.pack("<Q", 86122) + wire[16:16+72*86122] == old_wire,
         "all original ordered request/result words remain an unchanged complete prefix")
    population = dict(old_population)
    population.update(complete_original_eight_export_population=old_population,
        original_eight_export_calls_per_load=86122,
        original_eight_export_foreign_calls=688976,
        device_semantic_calls_per_load=len(actual_rows),
        device_raw_ABI_controls_per_load=len(control_rows),
        device_calls_per_load=len(actual_rows)+len(control_rows),
        device_semantic_foreign_calls=8*len(actual_rows),
        device_raw_ABI_foreign_calls=8*len(control_rows),
        device_foreign_calls=8*(len(actual_rows)+len(control_rows)),
        total_native_calls_per_load=len(rows), total_foreign_calls=8*len(rows),
        complete_original_eight_export_wire=identity(old_wire),
        whole_receiving_wire=identity(wire), complete_original_fixture_source=PARENT_PIN,
        complete_actual_device_population=actual_population,
        complete_device_raw_ABI_population=control_population,
        parser_intermediate_expected_words_from_model=False,
        actual_device_reference_required=True,
        raw_ABI_controls_passed_to_Torch=0, old_image_qualification_transferred=False,
        Python_device_object_qualified=False, public_qualification="HOLD")
    return wire, rows, population


def replay(raw, rows):
    need(type(raw) is bytes and len(rows) <= ROW_LIMIT
         and len(raw) == 2*len(rows)*24,
         "both entire native C/C++ reload-phase streams through exact EOF")
    phases, proofs = [], []
    for phase in range(2):
        observed, active, state = [], False, 0
        digest = hashlib.sha256()
        opaque_count = chained_count = final_count = 0
        for index, row in enumerate(rows):
            actual_phase, actual_index, value = struct.unpack_from(
                "<3Q", raw, (phase*len(rows)+index)*24)
            need(actual_phase == phase and actual_index == index,
                 "complete original ordered phase and native request identity")
            symbol, chained, opaque = validate_row(row)
            args = list(row["args"])
            if opaque:
                need(active if chained else not active,
                     "actual opaque parser continuation has a complete predecessor")
                args[0] = state if chained else 0
                state, active = value, True
                opaque_count += 1
                chained_count += int(chained)
            elif chained:
                need(active, "complete actual predecessor before parser finish")
                args[0] = state
                active, state = False, 0
                chained_count += 1
                final_count += 1
            else:
                need(not active, "no actual unrelated call interleaves a parser")
                if symbol == 9:
                    final_count += 1
            if not opaque:
                need(value == row["expected"],
                     "complete actual native result differs: " + row["label"])
            digest.update(struct.pack("<11Q", phase, index, symbol,
                          *(args + [0]*(7-len(args))), value))
            observed.append(value)
        need(not active, "the entire actual parser stream is finished at EOF")
        phases.append(observed)
        proofs.append(dict(phase=phase, complete_calls=len(rows),
            opaque_intermediate_calls=opaque_count, actual_state_dependencies=chained_count,
            parser_finish_calls=final_count, complete_effective_calls_sha256=digest.hexdigest(),
            every_opaque_return_retained=True, no_intermediate_model_expectation=True))
    need(phases[0] == phases[1],
         "every actual word, including every opaque state, agrees through full unload/reload")
    # Invoke the whole original decoder on the two complete unchanged prefixes.
    old_raw = raw[:86122*24] + raw[len(rows)*24:len(rows)*24+86122*24]
    old_phases = parent().decode(old_raw, rows[:86122])
    need(old_phases == [phase[:86122] for phase in phases],
         "the complete original eight-export decoder still validates every original word")
    return phases, dict(schema="heptatorch.device-value.dependent-raw-readback.v1",
        status="PASS_COMPLETE_ACTUAL_DEPENDENT_PARSER_STREAM",
        phases=proofs, raw=identity(raw), original_eight_export_calls_per_phase=86122,
        all_original_raw_words_retained=True, exact_EOF=True,
        actual_state_forwarding_reconstructed=True, native_executed_by_reader=False)


def decode(raw, rows):
    return replay(raw, rows)[0]


def decode_proof(raw, rows):
    return replay(raw, rows)[1]
