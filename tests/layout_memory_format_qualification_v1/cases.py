#!/usr/bin/env python3
"""Retain the complete nine-export population and append independent actual layout/format observations."""
import hashlib
import importlib.util
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parents[2]
PARENT = ROOT / "tests/public_dtype_object_v1/cases.py"
PARENT_PIN = dict(bytes=8240, sha256="d907c6e292917719c732fbb9eef9eaa70cce48f8c9428f0790c6411d1a659619")
SYMBOLS = ("heptatorch_can_cast", "heptatorch_promote_types", "heptatorch_dtype_bind",
           "heptatorch_dtype_keyword", "heptatorch_dtype_finish",
           "heptatorch_native_can_cast", "heptatorch_native_promote_types",
           "heptatorch_dtype_property", "heptatorch_dtype_object",
           "heptatorch_layout_value", "heptatorch_memory_format_value")
ARITIES = (2, 2, 7, 2, 3, 2, 2, 3, 3, 3, 3)
MAGIC = b"HIALMF01"
U64 = 2**64-1
INVALID_OPERATIONS = (11, 12, 255, 2**32-1, 2**32, 2**63-1, 2**63, U64)
CONTROL_INDICES = (0, 1, 7, 8, 15, 16, 17, 23, 24, 63, 64,
                   2**32-1, 2**32, 2**63-1, 2**63, U64)


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def parent():
    raw = PARENT.read_bytes()
    need(identity(raw) == PARENT_PIN, "whole independently qualified nine-export fixture constructor")
    spec = importlib.util.spec_from_file_location("layout_format_complete_original_nine_export_cases", PARENT)
    result = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(PARENT), "exec", dont_inherit=True, optimize=0), result.__dict__)
    need(PARENT.read_bytes() == raw, "complete original fixture source unchanged while loading")
    return result


def metadata_rows(packed, population):
    need(type(packed) is bytes and len(packed) % 48 == 0
         and population["public_objects"] == 12 and population["actual_namespace_names"] == 13
         and population["actual_family_counts"] == [8, 4]
         and population["actual_metadata_lengths"] == 48
         and population["actual_metadata_scalars"] == 36
         and population["all_values_from_fresh_actual_python_and_CPP_records"] is True
         and population["HIA_or_source_result_table_read"] is False,
         "all independently observed layout/format names, streams, repr and object facts")
    actual = list(struct.iter_unpack("<6Q", packed))
    records = population["complete_actual_metadata_expansion"]
    lengths = population["lengths"]
    scalars = population["scalars"]
    need(len(actual) == len(records) == population["actual_metadata_ABI_requests"]
         == 48 + population["actual_metadata_bytes"] + 36
         and len(lengths) == len(scalars) == 2
         and [len(row) for row in lengths] == [8, 4]
         and [len(row) for row in scalars] == [8, 4]
         and all(len(row) == 4 for family in lengths for row in family)
         and all(len(row) == 3 for family in scalars for row in family),
         "every actual string and scalar retains a complete independent input/result record")
    result, seen = [], set()
    for index, (entry, row) in enumerate(zip(actual, records)):
        position, family, operation, value, offset, word = entry
        need(position == row["index"] == index and family == row["family"]
             and row["request"] == [operation, value, offset] and row["actual_packed"] == word
             and family in (0, 1) and 0 <= value < (8, 4)[family] and 0 <= operation < 11
             and 0 <= word < 2**32,
             "each complete actual reference observation is bound to its ordered ABI request")
        key = (family, operation, value, offset)
        need(key not in seen, "one actual metadata observation for each semantic request")
        seen.add(key)
        if operation < 8:
            text = bytes.fromhex(row["actual_complete_text_hex"])
            need(len(text) == lengths[family][value][operation//2]
                 and (offset == 0 and word == len(text) if operation % 2 == 0
                      else offset < len(text) and word == text[offset]),
                 "every length and byte reconstructed from complete actual reference text")
        else:
            need(row["actual_complete_text_hex"] is None
                 and offset == 0 and row["actual_observed_scalar"] == word
                 == scalars[family][value][operation-8],
                 "every scalar reconstructed from its complete actual Python observation")
        result.append(dict(label="layout-format-actual-"+str(index), symbol=9+family,
            args=[operation, value, offset], expected=word, reference_index=None,
            layout_memory_format_reference_index=index, kind="layout-memory-format/actual-reference"))
    wanted = {(family, operation, value, offset)
              for family, count in enumerate((8, 4)) for value in range(count)
              for operation in range(11)
              for offset in (range(lengths[family][value][operation//2])
                             if operation < 8 and operation % 2 else (0,))}
    need(seen == wanted
         and all(1 <= row[0] < 63 and 0 <= row[1] < 63
                 and 1 <= row[2] < 63 and 1 <= row[3] < 63
                 for family in lengths for row in family),
         "all twelve values, every actual string byte and all three object facts are present")
    return result, lengths


def metadata_controls(lengths):
    result = []
    def invalid_values(limit):
        return (limit, limit+1, 15, 16, 255, 65535, 2**32-1, 2**32,
                2**63-1, 2**63, U64)
    def add(kind, family, operation, value, index, status):
        result.append(dict(label="layout-format-control-"+str(len(result)), symbol=9+family,
            args=[operation, value, index], expected=status << 32, reference_index=None,
            layout_memory_format_reference_index=None, kind="layout-memory-format/raw-"+kind))
    for family, limit in enumerate((8, 4)):
        for operation in INVALID_OPERATIONS:
            for value in tuple(range(limit)) + invalid_values(limit):
                for index in CONTROL_INDICES:
                    add("operation", family, operation, value, index, 2)
    need(len(result) == 4352, "all full-width invalid-operation precedence inputs")
    for family, limit in enumerate((8, 4)):
        for operation in range(11):
            for value in invalid_values(limit):
                for index in CONTROL_INDICES:
                    add("enum", family, operation, value, index, 1)
    need(len(result) == 8224, "all full-width invalid-enum precedence inputs")
    for family, limit in enumerate((8, 4)):
        for operation in (0, 2, 4, 6, 8, 9, 10):
            for value in range(limit):
                for index in CONTROL_INDICES[1:]:
                    add("scalar-index", family, operation, value, index, 3)
    need(len(result) == 9484, "all nonzero length/scalar indices refuse atomically")
    for family, limit in enumerate((8, 4)):
        for operation in (1, 3, 5, 7):
            for value in range(limit):
                length = lengths[family][value][operation//2]
                for index in (length, length+1, 63, 64, 2**32-1, 2**32,
                              2**63-1, 2**63, U64):
                    add("text-index", family, operation, value, index, 3)
    need(len(result) == len({(row["symbol"], *row["args"]) for row in result}) == 9916,
         "all9916 distinct raw ABI controls include empty aliases and every uint64 upper boundary")
    return result


def fixtures(public_rows, primary_rows, native_packed, property_packed, property_population,
             object_packed, object_population, layout_packed, layout_population):
    original = parent()
    old_wire, old_rows, old_population = original.fixtures(public_rows, primary_rows,
        native_packed, property_packed, property_population, object_packed, object_population)
    need(original.SYMBOLS == SYMBOLS[:9] and original.ARITIES == ARITIES[:9]
         and len(old_rows) == 96669 and old_population["total_foreign_calls"] == 773352
         and old_population["property_raw_ABI_controls_per_load"] == 11500
         and old_population["metadata_raw_ABI_controls_per_load"] == 9710,
         "every original dtype, property, metadata and raw-control call remains mandatory")
    actual, lengths = metadata_rows(layout_packed, layout_population)
    controls = metadata_controls(lengths)
    result = old_rows + actual + controls
    wire = MAGIC + struct.pack("<Q", len(result)) + b"".join(
        struct.pack("<9Q", row["symbol"], *(row["args"]+[0]*(7-len(row["args"]))), row["expected"])
        for row in result)
    need(result[:len(old_rows)] == old_rows
         and original.MAGIC + struct.pack("<Q", len(old_rows)) +
             wire[16:16+72*len(old_rows)] == old_wire,
         "all original nine-export wire bytes, order and expected words remain an unchanged prefix")
    population = dict(old_population)
    population.update(complete_original_nine_export_population=old_population,
        original_nine_export_calls_per_load=len(old_rows),
        original_nine_export_foreign_calls=8*len(old_rows),
        layout_memory_format_semantic_calls_per_load=len(actual),
        layout_memory_format_raw_ABI_controls_per_load=len(controls),
        layout_memory_format_semantic_foreign_calls=8*len(actual),
        layout_memory_format_raw_ABI_foreign_calls=8*len(controls),
        layout_memory_format_foreign_calls=8*(len(actual)+len(controls)),
        total_native_calls_per_load=len(result), total_foreign_calls=8*len(result),
        complete_original_nine_export_wire=identity(old_wire), whole_receiving_wire=identity(wire),
        complete_actual_layout_memory_format_population=layout_population,
        complete_nine_export_fixture_source=PARENT_PIN,
        layout_memory_format_values_from_source_model=False,
        raw_layout_memory_format_controls_passed_to_Torch=0,
        complete_Python_layout_memory_format_object_API_qualified=False,
        public_acceptance_promoted=False, public_qualification="HOLD")
    return wire, result, population


def decode(raw, rows):
    return parent().decode(raw, rows)
