#!/usr/bin/env python3
"""Complete original fifteen-export fixture followed by actual registration and raw ABI calls."""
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
ORIGINAL = ROOT / "tests/device_value_qualification_v1/cases.py"
ORIGINAL_PIN = {"bytes":10825,"sha256":"d9e8184726caba866ac63c4dc7146c01e6f263706b8d1f04cd2e68d46e192673"}
METADATA_PIN = {"bytes":5257,"sha256":"c82744372ed9c995628f301580c426391cc5e7e869b007204a707ac59e73dd91"}
SYMBOLS = ("heptatorch_can_cast", "heptatorch_promote_types", "heptatorch_dtype_bind",
           "heptatorch_dtype_keyword", "heptatorch_dtype_finish",
           "heptatorch_native_can_cast", "heptatorch_native_promote_types",
           "heptatorch_dtype_property", "heptatorch_device_parse_step",
           "heptatorch_device_parse_finish", "heptatorch_device_from_parts",
           "heptatorch_device_explicit_index", "heptatorch_device_property",
           "heptatorch_device_format_byte", "heptatorch_device_compare",
           "heptatorch_device_registration")
ARITIES = (2, 2, 7, 2, 3, 2, 2, 3, 2, 1, 3, 3, 2, 3, 3, 2)
MAGIC = b"HIADOB01"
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


def original():
    return module(ORIGINAL, "public_device_complete_original_fifteen_cases", ORIGINAL_PIN)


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
    previous = original()
    old_wire, old_rows, old_population = previous.fixtures(
        public_rows, primary_rows, native_packed, property_packed, property_population, device_actual)
    need(previous.SYMBOLS == SYMBOLS[:15] and previous.ARITIES == ARITIES[:15]
         and len(old_rows) == old_population["total_native_calls_per_load"]
         and old_population["total_foreign_calls"] == 8*len(old_rows)
         and old_population["original_eight_export_calls_per_load"] == 86122
         and old_population["original_eight_export_foreign_calls"] == 688976,
         "every original fifteen-export actual/control gate executes and remains the complete prefix")
    metadata = module(HERE / "metadata.py", "public_device_actual_registration", METADATA_PIN)
    appended, added = metadata.fixtures(device_actual)
    rows = old_rows + appended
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
    need(rows[:len(old_rows)] == old_rows and len(wire) == 16+72*len(rows)
         and previous.MAGIC + struct.pack("<Q", len(old_rows)) +
             wire[16:16+72*len(old_rows)] == old_wire,
         "every byte of the complete original fifteen-export request prefix is unchanged")
    population = dict(old_population)
    population.update(complete_original_fifteen_export_population=old_population,
        original_fifteen_export_calls_per_load=len(old_rows),
        original_fifteen_export_foreign_calls=old_population["total_foreign_calls"],
        complete_original_fifteen_export_wire=identity(old_wire),
        complete_original_fifteen_fixture_source=ORIGINAL_PIN,
        complete_actual_registration_population=added,
        registration_calls_per_load=len(appended),
        registration_actual_calls_per_load=added["registration_actual_calls_per_load"],
        registration_raw_controls_per_load=added["registration_raw_controls_per_load"],
        registration_foreign_calls=8*len(appended),
        registration_actual_foreign_calls=added["registration_actual_foreign_calls"],
        registration_raw_foreign_calls=added["registration_raw_foreign_calls"],
        total_native_calls_per_load=len(rows), total_foreign_calls=8*len(rows),
        whole_receiving_wire=identity(wire),
        original_fifteen_export_calls_not_replaced_or_selected=True,
        metadata_expectations_from_actual_reference_only=True,
        no_parser_intermediate_model_expectation=True,
        object_frontend_qualified_by_native_scalar_calls=False,
        old_image_qualification_transferred=False, public_qualification="HOLD")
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
    starts = [index for index,row in enumerate(rows)
              if row["kind"] == "device-object-registration/actual"]
    need(starts and starts[0] > 86122
         and all(row["symbol"] == 15 and row["kind"].startswith("device-object-registration/")
                 for row in rows[starts[0]:]),
         "the complete original device population precedes the whole metadata suffix")
    count = starts[0]
    original_raw = raw[:count*24] + raw[len(rows)*24:len(rows)*24+count*24]
    original_phases, original_proof = original().replay(original_raw, rows[:count])
    need(original_phases == [phase[:count] for phase in phases],
         "the whole unchanged fifteen-export independent reader validates both complete old prefixes")
    return phases, dict(schema="heptatorch.public-device-object.dependent-raw-readback.v1",
        status="PASS_COMPLETE_ACTUAL_DEVICE_REGISTRATION_PARSER_STREAM",
        original_fifteen_export_calls_per_phase=count,
        complete_original_fifteen_export_readback=original_proof,
        phases=proofs, raw=identity(raw), original_eight_export_calls_per_phase=86122,
        all_original_raw_words_retained=True, exact_EOF=True,
        actual_state_forwarding_reconstructed=True, native_executed_by_reader=False)


def decode(raw, rows):
    return replay(raw, rows)[0]


def decode_proof(raw, rows):
    return replay(raw, rows)[1]
