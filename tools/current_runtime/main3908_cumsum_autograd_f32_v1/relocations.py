"""Enumerate all actual candidate ELF relocations and every original/new machine stack frame."""
import hashlib
from pathlib import Path
import sys
import types
HERE = Path(__file__).resolve().parent
_common_path = HERE / "common.py"
_common_raw = _common_path.read_bytes()
if hashlib.sha256(_common_raw).hexdigest() != "54f3849ccdd8899cc50a1c168f9e6a45c3819dfa94d135cf751e3ab075022445":
    raise ValueError("whole fixed local common module changed")
common = types.ModuleType("public32_complete_common")
common.__file__ = str(_common_path)
exec(compile(_common_raw, str(_common_path), "exec", dont_inherit=True, optimize=0), common.__dict__)
if _common_path.read_bytes() != _common_raw:
    raise ValueError("common source changed during import")
need, identity, read, decode, save = common.need, common.identity, common.read, common.decode, common.save

import collections
import re
import struct

STACK_PATH = "tools/stack_budget/inspect_stack.py"
GLOBAL_LIMIT = 32768
EXPECTED_ALL_CALLS = 43627
EXPECTED_EXTERNAL_CALLS = 32760
CUMSUM_AD_FUNCTIONS = ("cumsumad_f32_v1_check", "cumsumad_f32_v1_back", "cumsumad_f32_v1_getw", "cumsumad_f32_v1_make")
ROW_COLUMNS = ("ordinal", "file_offset", "text_offset", "symbol_index",
               "relocation_type", "signed_addend", "target")
SECTION_COLUMNS = ("name_offset", "type", "flags", "address", "offset", "bytes",
                   "link", "info", "alignment", "entry_bytes")


def bounded(raw, at, size, reason):
    need(type(at) is int and type(size) is int and 0 <= at <= len(raw)
         and 0 <= size <= len(raw) - at, reason)
    return raw[at:at + size]


def audit_object(raw, parsed, expected):
    need(len(raw) <= 1048576 and bounded(raw, 0, 7, "complete ELF identification") == b"\x7fELF\x02\x01\x01",
         "unchanged bounded64-bit little-endian ELF")
    need(struct.unpack_from("<HHI", raw, 16) == (1, 62, 1)
         and struct.unpack_from("<H", raw, 52)[0] == 64
         and struct.unpack_from("<HHH", raw, 58) == (64, 9, 4),
         "original canonical ET_REL x86-64 nine-section header")
    table = struct.unpack_from("<Q", raw, 40)[0]
    need(table >= 64 and table % 8 == 0 and table + 9 * 64 == len(raw),
         "entire original ELF section table ends at EOF")
    bounded(raw, table, 9 * 64, "whole section table")
    sections = [struct.unpack_from("<IIQQQQIIQQ", raw, table + i * 64) for i in range(9)]
    need(sections[0] == (0,) * 10, "whole zero null section")
    exact_sections = ((1, 1, 1, 6, 16, 0), (2, 7, 2, 0, 8, 24),
                      (3, 15, 3, 0, 1, 0), (4, 23, 3, 0, 1, 0),
                      (5, 33, 1, 0, 1, 0), (6, 49, 4, 0, 8, 24),
                      (7, 60, 1, 0, 8, 0), (8, 75, 1, 0, 8, 0))
    for ordinal, name, kind, flags, alignment, entry in exact_sections:
        row = sections[ordinal]
        need((row[0], row[1], row[2], row[3], row[8], row[9]) ==
             (name, kind, flags, 0, alignment, entry), "original canonical section fields")
        bounded(raw, row[4], row[5], "whole declared section")
        need(row[4] + row[5] <= table, "section is before complete section table")
    need(sections[2][6:8] == (3, 2) and sections[6][6:8] == (2, 1)
         and all(row[6:8] == (0, 0) for i, row in enumerate(sections) if i not in (2, 6)),
         "original symtab and relocation section links")
    text_at, text_bytes = sections[1][4:6]
    symbol_at, symbol_bytes = sections[2][4:6]
    string_at, string_bytes = sections[3][4:6]
    names_at, names_bytes = sections[4][4:6]
    rela_at, rela_bytes = sections[6][4:6]
    metadata_at, metadata_bytes = sections[7][4:6]
    stack_at, stack_bytes = sections[8][4:6]
    align8 = lambda value: (value + 7) & ~7
    need(text_at == 64 and text_bytes > 0 and symbol_at == align8(text_at + text_bytes)
         and symbol_bytes % 24 == 0 and string_at == symbol_at + symbol_bytes
         and names_at == string_at + string_bytes and names_bytes == 86
         and sections[5][4:6] == (names_at + 86, 0)
         and rela_at == align8(names_at + 86) and rela_bytes % 24 == 0
         and metadata_at == rela_at + rela_bytes and stack_at == metadata_at + metadata_bytes
         and table == stack_at + stack_bytes and metadata_bytes >= 64 and stack_bytes >= 64,
         "entire original section layout without unexplained trailing bytes")
    need(raw[names_at:names_at + names_bytes] ==
         b"\0.text\0.symtab\0.strtab\0.shstrtab\0.note.GNU-stack\0.rela.text\0.hia.interface\0.hia.stack\0",
         "whole fixed original section names")
    need(raw[text_at + text_bytes:symbol_at] == b"\0" * (symbol_at - text_at - text_bytes)
         and raw[names_at + names_bytes:rela_at] == b"\0" * (rela_at - names_at - names_bytes),
         "original alignment padding")
    symbols = [struct.unpack_from("<IBBHQQ", raw, symbol_at + i * 24)
               for i in range(symbol_bytes // 24)]
    need(len(symbols) == len(parsed["exports"]) + len(parsed["imports"]) + 2
         and symbols[0] == (0, 0, 0, 0, 0, 0) and symbols[1] == (0, 3, 0, 1, 0, 0),
         "complete original interface symbol count and local text symbol")
    strings = bounded(raw, string_at, string_bytes, "whole symbol strings")
    need(strings[:1] == b"\0", "leading null string")
    names, cursor = {}, 1
    exports, imports = set(parsed["exports"]), set(parsed["imports"])
    for ordinal, row in enumerate(symbols[2:], 2):
        name_at, info, other, section, value, extent = row
        need(name_at == cursor and 0 < cursor < len(strings), "contiguous original symbol names")
        end = strings.find(b"\0", cursor)
        need(end > cursor, "complete terminated interface name")
        name = strings[cursor:end].decode("ascii", "strict")
        need(re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*", name) is not None
             and name not in names.values() and info == 18 and other == 0,
             "unique complete original global function interface")
        imported = ordinal >= len(parsed["exports"]) + 2
        need(section == (0 if imported else 1)
             and name in (imports if imported else exports),
             "source-bound actual import or export")
        if imported:
            need(value == extent == 0, "original undefined imported function symbol")
        else:
            need(extent > 0 and value <= text_bytes and extent <= text_bytes - value,
                 "complete defined function machine-code range")
        names[ordinal] = name
        cursor = end + 1
    need(cursor == len(strings) and set(names.values()) == exports | imports,
         "complete original string and interface population")
    actual, rows, previous = collections.Counter(), [], -1
    for ordinal in range(rela_bytes // 24):
        at = rela_at + ordinal * 24
        offset, combined, addend = struct.unpack_from("<QQq", raw, at)
        kind, symbol = combined & 0xffffffff, combined >> 32
        need(kind == 4 and addend == -4 and len(parsed["exports"]) + 2 <= symbol < len(symbols),
             "only exact original imported call PLT32/-4 relocation")
        need(0 < offset and offset > previous and offset + 4 <= text_bytes
             and raw[text_at + offset - 1] == 0xe8
             and raw[text_at + offset:text_at + offset + 4] == b"\0\0\0\0",
             "strictly ordered unique actual call operand and original zero displacement")
        target = names[symbol]
        need(target in imports, "all actual relocations name an actual source import")
        rows.append([ordinal, at, offset, symbol, kind, addend, target])
        actual[target] += 1
        previous = offset
    need(dict(sorted(actual.items())) == dict(sorted(expected.items())),
         "every actual imported call relocation equals the full source-call multiset")
    return dict(section_table_offset=table, section_columns=list(SECTION_COLUMNS),
                complete_sections=[list(row) for row in sections],
                symbol_table_bytes=dict(offset=symbol_at, bytes=symbol_bytes),
                complete_symbol_names={str(key):value for key,value in names.items()},
                relocation_columns=list(ROW_COLUMNS), complete_relocation_rows=rows,
                relocation_table=dict(offset=rela_at, bytes=rela_bytes, entry_bytes=24),
                actual_relocation_count=len(rows), actual_imported_calls=dict(sorted(actual.items())),
                whole_ELF_EOF_checked=True, original_canonical_PLT32_calls_only=True)


def audit(directory, base, contract, plan, original_report):
    inputs = common.bind_inputs(base, contract)
    builder = inputs.module(common.relative(common.ROOT, contract["affinity_builder_path"]),
                            "forwarder3908_unchanged_source_builder",
                            contract["repository_inputs"][contract["affinity_builder_path"]])
    stack = inputs.module(base / STACK_PATH, "forwarder3908_unchanged_stack_inspector",
                          contract["base_inputs"][STACK_PATH])
    need(len(plan["unit_roster"]) == 64 and plan["total_call_sites"] == EXPECTED_ALL_CALLS
         and plan["predicted_external_call_sites"] == EXPECTED_EXTERNAL_CALLS,
         "entire frozen64-object full source prediction")
    metrics = {row["name"]:row for row in plan["complete_unit_call_metrics"]}
    need(len(metrics) == 64 and len(original_report["units"]) == 64,
         "all source and actual object records")
    whole = dict(schema="heptatorch.main3908.cumsum-autograd-f32.actual-entire-relocation-and-stack-audit.v1",
                 status="IN_PROGRESS_ACTUAL_ELF_AUDIT", source=common.SOURCE,
                 original_strict_global_relocation_limit=GLOBAL_LIMIT,
                 complete_objects=[], complete_forwarder_frame_records=[], complete_cumsum_AD_frame_records=[],
                 actual_native_qualification=False)
    snapshots, inspected, all_calls, external_calls = {}, [], 0, 0
    report_path = directory / "relocation-audit.json"
    for ordinal, (row, actual_row) in enumerate(zip(plan["unit_roster"], original_report["units"])):
        name = row["name"]
        need(actual_row["name"] == name, "actual native unit order equals entire source plan")
        source_path, object_path = directory / (name + ".hepta"), directory / (name + ".o")
        source, source_fact = read(source_path, row["source"])
        raw, object_fact = read(object_path)
        need(identity(raw)["sha256"] == actual_row["object_sha256"]
             and identity(raw)["bytes"] == actual_row["object_bytes"],
             "whole actual ELF equals the original independently checked native report")
        parsed = builder.parse_source(source, unit=True)
        expected = collections.Counter()
        count = 0
        for body in parsed["definitions"].values():
            for name_bytes in builder.CALL.findall(body):
                target = name_bytes.decode("ascii")
                count += 1
                if target in parsed["imports"]:
                    expected[target] += 1
                else:
                    need(target in parsed["definitions"], "complete original locally resolved callee")
        need(count == metrics[name]["all_call_sites"]
             and sum(expected.values()) == metrics[name]["predicted_external_call_sites"],
             "whole-source actual call occurrence count; no unique-edge substitution")
        detail = audit_object(raw, parsed, expected)
        stack_record = stack.inspect(source, raw)
        need(stack_record["source_sha256"] == row["source"]["sha256"]
             and stack_record["object_sha256"] == object_fact["sha256"]
             and set(stack_record["exports"]) == set(row["exports"])
             and set(stack_record["imports"]) == set(row["imports"]),
             "original independently decoded machine frames and complete source interfaces")
        for frame in stack_record["records"]:
            if frame["name"].startswith("main3884calls_getw_") and not frame["imported"]:
                need(frame["name"] in contract["complete_forwarder_names"],
                     "only explicit reviewed forwarding definition")
                whole["complete_forwarder_frame_records"].append(
                    dict(unit=name, source=row["source"], object=identity(raw),
                         complete_actual_record=frame))
            if frame["name"] in CUMSUM_AD_FUNCTIONS and not frame["imported"]:
                whole["complete_cumsum_AD_frame_records"].append(
                    dict(unit=name, source=row["source"], object=identity(raw),
                         complete_actual_record=frame))
        need(read(source_path) == (source, source_fact) and read(object_path) == (raw, object_fact),
             "all original actual source/ELF bytes and physical state unchanged after decoding")
        snapshots[name] = (source_fact, object_fact)
        whole["complete_objects"].append(dict(ordinal=ordinal, name=name, source=row["source"],
            object=identity(raw), source_physical=source_fact, object_physical=object_fact,
            all_source_call_sites=count, complete_expected_imported_calls=dict(sorted(expected.items())),
            complete_original_machine_frame_inspection=stack_record, complete_ELF_relocations=detail))
        inspected.append(stack_record)
        all_calls += count
        external_calls += detail["actual_relocation_count"]
        # Checkpoint the entire population observed so far; failures remain IN_PROGRESS.
        save(report_path, whole)
    need(all_calls == EXPECTED_ALL_CALLS and external_calls == EXPECTED_EXTERNAL_CALLS
         and external_calls < GLOBAL_LIMIT, "actual complete ELF rows obey the original strict global gate")
    names = [row["complete_actual_record"]["name"] for row in whole["complete_forwarder_frame_records"]]
    need(len(names) == 24 and len(set(names)) == 24 and set(names) == set(contract["complete_forwarder_names"]),
         "every new real forwarding machine frame exactly once")
    new_names = [row["complete_actual_record"]["name"] for row in whole["complete_cumsum_AD_frame_records"]]
    need(len(new_names) == len(set(new_names)) == 4 and set(new_names) == set(CUMSUM_AD_FUNCTIONS),
         "all four candidate AD machine frames present exactly once; original24 forwarding frames stay separate")
    complete_stack = stack.longest(inspected)
    need({key:value for key,value in complete_stack.items() if key != "per_function_path_bytes"} == original_report["stack"]
         and complete_stack["maximum_path_bytes"] <= contract["limits"]["stack_path_bytes"]
         and complete_stack["required_stack_bytes"] <= contract["limits"]["stack_bytes"]
         and complete_stack["reserved_helper_and_startup_bytes"] == contract["limits"]["stack_reserve_bytes"],
         "unchanged full original actual machine-stack path and reserve gates")
    for row in plan["unit_roster"]:
        name = row["name"]
        source, source_fact = read(directory / (name + ".hepta"), row["source"])
        raw, object_fact = read(directory / (name + ".o"))
        need((source_fact, object_fact) == snapshots[name],
             "entire actual source/object population remains physically unchanged")
    whole.update(status="PASS_COMPLETE_ACTUAL_ELF_ROWS_AND_ORIGINAL_MACHINE_STACK",
                 actual_all_source_calls=all_calls, actual_ELF_relocation_rows=external_calls,
                 all_actual_ELF_relocation_rows_received=True, strict_global_relocation_accepted=True,
                 complete_original_stack=complete_stack,
                 no_original_compiler_linker_or_stack_predicate_changed=True,
                 complete_fixed_inputs=inputs.finish(), actual_numeric_or_performance_claimed=False)
    # The full report remains lossless; compact serialization keeps the original export cap.
    report_raw = (common.canonical(whole) + "\n").encode("utf-8")
    temporary = report_path.with_name(report_path.name + ".final.tmp")
    common.write_new(temporary, report_raw)
    temporary.replace(report_path)
    need(read(report_path)[0] == report_raw, "whole independently persisted actual relocation report")
    return dict(report=identity(report_raw), actual_ELF_relocation_rows=external_calls,
                all_source_calls=all_calls, strict_limit=GLOBAL_LIMIT,
                original_machine_stack=complete_stack,
                complete_forwarder_frame_records=whole["complete_forwarder_frame_records"],
                complete_cumsum_AD_frame_records=whole["complete_cumsum_AD_frame_records"],
                status=whole["status"])

def readback(directory, contract, plan, original_report, expected):
    """Bind the entire previously produced audit to all unchanged actual objects without executing them."""
    raw, report_fact = read(directory / "relocation-audit.json", expected["report"])
    report = decode(raw)
    need(report["schema"] == "heptatorch.main3908.cumsum-autograd-f32.actual-entire-relocation-and-stack-audit.v1"
         and report["status"] == "PASS_COMPLETE_ACTUAL_ELF_ROWS_AND_ORIGINAL_MACHINE_STACK"
         and report["source"] == common.SOURCE
         and report["original_strict_global_relocation_limit"] == GLOBAL_LIMIT
         and report["all_actual_ELF_relocation_rows_received"] is True
         and report["strict_global_relocation_accepted"] is True
         and report["no_original_compiler_linker_or_stack_predicate_changed"] is True
         and report["actual_native_qualification"] is False
         and report["actual_numeric_or_performance_claimed"] is False,
         "whole actual audit and its exact build-only scope")
    rows = report["complete_objects"]
    need(len(rows) == len(plan["unit_roster"]) == len(original_report["units"]) == 64,
         "complete actual object population")
    all_calls = external_calls = 0
    for ordinal, (row, unit, old) in enumerate(zip(rows, plan["unit_roster"], original_report["units"])):
        need(row["ordinal"] == ordinal and row["name"] == unit["name"] == old["name"]
             and row["source"] == unit["source"]
             and row["object"] == dict(bytes=old["object_bytes"], sha256=old["object_sha256"]),
             "whole original source/object identities in the audit")
        source, source_fact = read(directory / (unit["name"] + ".hepta"), unit["source"])
        object_raw, object_fact = read(directory / (unit["name"] + ".o"), row["object"])
        need(source_fact == row["source_physical"] and object_fact == row["object_physical"],
             "complete current objects retain the physical identities actually audited")
        detail = row["complete_ELF_relocations"]
        need(detail["relocation_columns"] == list(ROW_COLUMNS)
             and detail["section_columns"] == list(SECTION_COLUMNS)
             and detail["actual_relocation_count"] == len(detail["complete_relocation_rows"])
             and detail["whole_ELF_EOF_checked"] is True
             and detail["original_canonical_PLT32_calls_only"] is True
             and detail["actual_imported_calls"] == row["complete_expected_imported_calls"],
             "full original row census and no replaced summary-only relocation record")
        all_calls += row["all_source_call_sites"]
        external_calls += detail["actual_relocation_count"]
    need(all_calls == report["actual_all_source_calls"] == EXPECTED_ALL_CALLS
         and external_calls == report["actual_ELF_relocation_rows"] == EXPECTED_EXTERNAL_CALLS < GLOBAL_LIMIT,
         "all actual rows retain the original strict global threshold")
    stack = report["complete_original_stack"]
    need({key:value for key,value in stack.items() if key != "per_function_path_bytes"} == original_report["stack"]
         and stack["maximum_path_bytes"] <= contract["limits"]["stack_path_bytes"]
         and stack["required_stack_bytes"] <= contract["limits"]["stack_bytes"]
         and stack["reserved_helper_and_startup_bytes"] == contract["limits"]["stack_reserve_bytes"],
         "entire original machine-stack result remains bound")
    forwarders = report["complete_forwarder_frame_records"]
    names = [row["complete_actual_record"]["name"] for row in forwarders]
    need(len(names) == 24 and len(set(names)) == 24
         and set(names) == set(contract["complete_forwarder_names"]),
         "all real added forwarding frames remain present")
    new_frames = report["complete_cumsum_AD_frame_records"]
    new_names = [row["complete_actual_record"]["name"] for row in new_frames]
    need(len(new_names) == len(set(new_names)) == 4 and set(new_names) == set(CUMSUM_AD_FUNCTIONS),
         "all four exact new AD frames retained without replacing original24")
    for frame in new_frames:
        owner = [row for row in rows if row["name"] == frame["unit"]]
        need(len(owner) == 1 and frame["source"] == owner[0]["source"]
             and frame["object"] == owner[0]["object"]
             and frame["complete_actual_record"] in owner[0]["complete_original_machine_frame_inspection"]["records"]
             and frame["complete_actual_record"]["imported"] is False,
             "whole exact new frame belongs to its independently audited current object")
    summary = dict(report=identity(raw), actual_ELF_relocation_rows=external_calls,
                   all_source_calls=all_calls, strict_limit=GLOBAL_LIMIT,
                   original_machine_stack=stack, complete_forwarder_frame_records=forwarders,
                   complete_cumsum_AD_frame_records=new_frames,
                   status=report["status"])
    need(summary == expected and read(directory / "relocation-audit.json") == (raw, report_fact),
         "entire audited report and exact cold summary remain unchanged")
    return summary
