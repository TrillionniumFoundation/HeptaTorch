#!/usr/bin/env python3
"""Keep every original eight-export call and append complete actual dtype metadata."""
import hashlib
import importlib.util
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parents[2]
PARENT = ROOT / "tests/dtype_properties_qualification_v1/cases.py"
PARENT_PIN = dict(bytes=9579, sha256="e0973941bbd26b1f13f25e670c1384bbc3f399df61f9d2f53203fb12e96ac862")
SYMBOLS = ("heptatorch_can_cast", "heptatorch_promote_types", "heptatorch_dtype_bind",
           "heptatorch_dtype_keyword", "heptatorch_dtype_finish",
           "heptatorch_native_can_cast", "heptatorch_native_promote_types",
           "heptatorch_dtype_property", "heptatorch_dtype_object")
ARITIES = (2, 2, 7, 2, 3, 2, 2, 3, 3)
MAGIC = b"HIADOB01"
U64 = 2**64-1
INVALID_DTYPES = (47, 48, 63, 64, 255, 65535, 2**32-1, 2**32, 2**63-1, 2**63, U64)
INVALID_OPERATIONS = (6, 7, 255, 2**32-1, 2**32, 2**63-1, 2**63, U64)
CONTROL_INDICES = (0, 1, 7, 8, 15, 16, 17, 63, 64, 2**32-1, 2**32, 2**63, U64)


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def parent():
    raw = PARENT.read_bytes()
    need(identity(raw) == PARENT_PIN, "whole original actual property/native/public fixture constructor")
    spec = importlib.util.spec_from_file_location("dtype_object_complete_original_eight_export_cases", PARENT)
    result = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(PARENT), "exec", dont_inherit=True, optimize=0), result.__dict__)
    need(PARENT.read_bytes() == raw, "whole original fixture source remains unchanged")
    return result


def metadata_rows(packed, population):
    need(type(packed) is bytes and len(packed) % 40 == 0
         and population["public_objects"] == 47 and population["actual_namespace_names"] == 57
         and population["actual_metadata_lengths"] == 141
         and population["all_values_from_fresh_actual_python_and_CPP_records"] is True
         and population["HIA_or_source_result_table_read"] is False,
         "complete independently observed Python names and official C++ enum text")
    actual = list(struct.iter_unpack("<5Q", packed))
    records = population["complete_actual_metadata_expansion"]
    lengths = population["lengths"]
    need(len(actual) == len(records) == population["actual_metadata_ABI_requests"]
         == 141 + population["actual_metadata_bytes"]
         and len(lengths) == 47 and all(len(row) == 3 for row in lengths),
         "all actual metadata lengths and bytes retain one complete input/result record")
    result, seen = [], set()
    for index, (entry, row) in enumerate(zip(actual, records)):
        position, operation, scalar, offset, word = entry
        need(position == row["index"] == index and row["request"] == [operation, scalar, offset]
             and row["actual_packed"] == word and 0 <= operation < 6 and 0 <= scalar < 47,
             "every ordered actual metadata result remains bound to its original observation")
        key = (operation, scalar, offset)
        need(key not in seen, "one complete actual semantic request per metadata scalar/byte")
        seen.add(key)
        value = bytes.fromhex(row["actual_complete_text_hex"])
        need(len(value) == lengths[scalar][operation//2]
             and (offset == 0 and word == len(value) if operation % 2 == 0
                  else offset < len(value) and word == value[offset]),
             "every length and byte is reconstructed from complete actual reference text")
        result.append(dict(label="object-metadata-actual-"+str(index), symbol=8,
            args=[operation, scalar, offset], expected=word, reference_index=None,
            object_metadata_reference_index=index, kind="object-metadata/actual-reference"))
    wanted = {(operation, scalar, offset) for scalar in range(47) for operation in range(6)
              for offset in (range(lengths[scalar][operation//2]) if operation % 2 else (0,))}
    need(seen == wanted and all(1 <= row[0] <= 16 and 0 <= row[1] <= 7
         and 1 <= row[2] <= 16 for row in lengths),
         "all47 primary, alias and enum text lengths and every actual byte are present")
    return result, lengths


def metadata_controls(lengths):
    result = []
    def add(kind, operation, scalar, index, status):
        result.append(dict(label="object-metadata-control-"+str(len(result)), symbol=8,
            args=[operation, scalar, index], expected=status << 32, reference_index=None,
            object_metadata_reference_index=None, kind="object-metadata/raw-"+kind))
    for operation in INVALID_OPERATIONS:
        for scalar in tuple(range(47)) + INVALID_DTYPES:
            for index in CONTROL_INDICES:
                add("operation", operation, scalar, index, 2)
    need(len(result) == 6032, "all complete invalid-operation precedence inputs")
    for operation in range(6):
        for scalar in INVALID_DTYPES:
            for index in CONTROL_INDICES:
                add("dtype", operation, scalar, index, 1)
    need(len(result) == 6890, "all complete invalid-dtype precedence inputs")
    for operation in (0, 2, 4):
        for scalar in range(47):
            for index in CONTROL_INDICES[1:]:
                add("length-index", operation, scalar, index, 3)
    need(len(result) == 8582, "all complete nonzero length-operation indices")
    for operation in (1, 3, 5):
        for scalar in range(47):
            length = lengths[scalar][operation//2]
            for index in (length, length+1, 63, 64, 2**32-1, 2**32, 2**63, U64):
                add("text-index", operation, scalar, index, 3)
    need(len(result) == len({tuple(row["args"]) for row in result}) == 9710,
         "all9710 distinct metadata ABI controls, including every empty alias byte refusal")
    return result


def fixtures(public_rows, primary_rows, native_packed, property_packed, property_population,
             object_packed, object_population):
    original = parent()
    old_wire, old_rows, old_population = original.fixtures(public_rows, primary_rows,
        native_packed, property_packed, property_population)
    need(original.SYMBOLS == SYMBOLS[:8] and original.ARITIES == ARITIES[:8]
         and old_population["original_seven_export_foreign_calls"] == 592576
         and old_population["property_raw_ABI_controls_per_load"] == 11500,
         "every complete original five/native-domain/property call remains independently required")
    actual, lengths = metadata_rows(object_packed, object_population)
    controls = metadata_controls(lengths)
    result = old_rows + actual + controls
    wire = MAGIC + struct.pack("<Q", len(result)) + b"".join(
        struct.pack("<9Q", row["symbol"], *(row["args"]+[0]*(7-len(row["args"]))), row["expected"])
        for row in result)
    need(result[:len(old_rows)] == old_rows
         and original.MAGIC + struct.pack("<Q", len(old_rows)) +
             wire[16:16+72*len(old_rows)] == old_wire,
         "the complete original eight-export wire, order and expected words are an unchanged prefix")
    population = dict(old_population)
    population.update(complete_original_eight_export_population=old_population,
        original_eight_export_calls_per_load=len(old_rows),
        original_eight_export_foreign_calls=8*len(old_rows),
        metadata_semantic_calls_per_load=len(actual), metadata_raw_ABI_controls_per_load=len(controls),
        metadata_semantic_foreign_calls=8*len(actual), metadata_raw_ABI_foreign_calls=8*len(controls),
        metadata_foreign_calls=8*(len(actual)+len(controls)),
        total_native_calls_per_load=len(result), total_foreign_calls=8*len(result),
        complete_original_eight_export_wire=identity(old_wire), whole_receiving_wire=identity(wire),
        complete_actual_object_metadata_population=object_population,
        complete_eight_export_fixture_source=PARENT_PIN, metadata_values_from_source_model=False,
        raw_metadata_controls_passed_to_Torch=0, complete_Python_dtype_object_API_qualified=False,
        public_acceptance_promoted=False, public_qualification="HOLD")
    return wire, result, population


def decode(raw, rows):
    return parent().decode(raw, rows)
