"""Read the fixed failed link request and every original ELF relocation without running tools."""
from collections import Counter
import hashlib
import re
import struct

SECTION_NAMES = b"\0.text\0.symtab\0.strtab\0.shstrtab\0.note.GNU-stack\0.rela.text\0.hia.interface\0.hia.stack\0"


def require(ok, reason):
    if not ok:
        raise AssertionError("complete original ELF readback: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def interval(raw, offset, size):
    require(type(offset) is int and type(size) is int and 0 <= offset <= len(raw)
            and 0 <= size <= len(raw) - offset, "complete bounded physical interval")
    return raw[offset:offset + size]


def words(raw, offset, count):
    return list(struct.unpack("<" + "Q" * count, interval(raw, offset, count * 8)))


def cstring(raw, offset):
    require(0 <= offset < len(raw), "string-table offset")
    end = raw.find(b"\0", offset)
    require(end >= offset, "complete NUL-terminated symbol name")
    return raw[offset:end].decode("ascii", "strict")


def source_calls(source):
    current, complete, imported, order = None, {}, set(), []
    for line in source.decode("utf-8", "strict").splitlines():
        if line.startswith("fn "):
            require(current is None and "(" in line, "complete source function boundary")
            current = line[3:line.index("(")]
            require(current not in order, "unique complete unit source function")
            order.append(current)
            if line.endswith("external()"):
                imported.add(current)
                current = None
            else:
                complete[current] = Counter()
        elif current is not None:
            if line == "end":
                current = None
            else:
                for target in re.findall(r'\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}', line):
                    complete[current][target] += 1
    require(current is None, "all source bodies completely ended")
    return order, imported, complete


def decode_object(raw, source, plan, inspector, ordinal):
    require(64 <= len(raw) <= 1048576, "original one-MiB native object budget")
    header = struct.unpack("<16sHHIQQQIHHHHHH", interval(raw, 0, 64))
    ident, elf_type, machine, version, entry, phoff, shoff, flags, ehsize, phentsize, phnum, shentsize, count, strings = header
    require(ident[:7] == b"\x7fELF\x02\x01\x01" and ident[7] in (0, 3) and ident[8:] == bytes(8)
            and (elf_type, machine, version, entry, phoff, flags, ehsize, phnum, shentsize, count, strings)
            == (1, 62, 1, 0, 0, 0, 64, 0, 64, 9, 4),
            "complete original 64-bit little-endian relocatable module header")
    require(shoff >= 64 and shoff + count * 64 == len(raw), "complete final ELF section table")
    sections = [struct.unpack("<IIQQQQIIQQ", interval(raw, shoff + i * 64, 64)) for i in range(count)]
    require(sections[0] == (0,) * 10, "complete zero section header")
    expected = [(1, 1, 6, 16, 0), (7, 2, 0, 8, 24), (15, 3, 0, 1, 0),
                (23, 3, 0, 1, 0), (33, 1, 0, 1, 0), (49, 4, 0, 8, 24),
                (60, 1, 0, 8, 0), (75, 1, 0, 8, 0)]
    for i, (section, spec) in enumerate(zip(sections[1:], expected), 1):
        require((section[0], section[1], section[2], section[8], section[9]) == spec
                and section[3] == 0, "all original module section kinds, flags, alignment and entries")
        interval(raw, section[4], section[5])
        require(section[6:8] == ((3, 2) if i == 2 else (2, 1) if i == 6 else (0, 0)),
                "all original module section link and info fields")
    content = [interval(raw, s[4], s[5]) for s in sections]
    text, symtab, stringtab, names, note, relas, interfaces, stack = content[1:]
    require(text and sections[1][4] == 64 and sections[2][4] == (64 + len(text) + 7) // 8 * 8
            and sections[3][4] == sections[2][4] + len(symtab)
            and sections[4][4] == sections[3][4] + len(stringtab)
            and names == SECTION_NAMES and len(note) == 0
            and sections[5][4] == sections[4][4] + len(names)
            and sections[6][4] == (sections[4][4] + len(names) + 7) // 8 * 8
            and len(relas) % 24 == 0
            and sections[7][4] == sections[6][4] + len(relas)
            and sections[8][4] == sections[7][4] + len(interfaces)
            and shoff == sections[8][4] + len(stack), "all original complete section offsets and extents")
    require(len(symtab) > 0 and len(symtab) % 24 == 0 and stringtab[:1] == b"\0"
            and len(interfaces) >= 64 and len(stack) >= 64, "complete symbol, interface and stack sections")
    meta = words(interfaces, 0, 8)
    require(interfaces[:8] == b"HIAOBJ01" and meta[1] == 3 and 1 <= meta[2] <= 256
            and meta[2] <= meta[3] <= 256 and 1 <= meta[4] <= meta[2]
            and meta[5] == meta[2] - meta[4] and meta[6:] == [256, 0]
            and len(interfaces) == 64 + meta[2] * 256
            and len(symtab) // 24 == meta[2] + 2,
            "entire original interface header and exact signature count")
    order, imported, call_counts = source_calls(source)
    require(len(order) == plan["signatures"] == meta[3]
            and list(call_counts) == plan["complete_defined_function_order"]
            and imported == set(plan["imports"]), "complete original source function and import census")
    symbols, contracts, string_cursor = [], [], 1
    for i in range(len(symtab) // 24):
        at = i * 24
        name_at, info, other, section, value, size = struct.unpack("<IBBHQQ", symtab[at:at + 24])
        symbol_name = cstring(stringtab, name_at)
        symbols.append(dict(ordinal=i, complete_record_hex=symtab[at:at + 24].hex(),
            name_offset=name_at, name=symbol_name, binding=info >> 4, kind=info & 15,
            visibility=other, section=section, value=str(value), size=str(size)))
        if i == 0:
            require(symtab[:24] == bytes(24), "original zero symbol")
        elif i == 1:
            require((name_at, info, other, section, value, size) == (0, 3, 0, 1, 0, 0),
                    "original sole local complete text symbol")
        else:
            row = words(interfaces, 64 + (i - 2) * 256, 32)
            is_imported = i >= meta[4] + 2
            require(row[0] == i and row[1] == int(is_imported)
                    and (info, other, section) == (18, 0, 0 if is_imported else 1)
                    and name_at == string_cursor
                    and re.fullmatch("[A-Za-z_][A-Za-z_0-9]*", symbol_name) is not None,
                    "every original canonical named symbol/interface record")
            require((is_imported and value == size == 0) or
                    (not is_imported and size > 0 and value + size <= len(text)),
                    "complete original imported/defined function interval")
            require(row[2] <= 16 and row[3] <= 3 and row[4] & ~15 == 0
                    and row[24] < len(order) and not any(row[25:]),
                    "original signature parameter/result/effect/function ordinal bounds")
            result_types = [row[5], row[22], row[23]]
            require(all((1 <= t <= 16 and t not in (6, 7)) if j < row[3] else t == 0
                        for j, t in enumerate(result_types))
                    and all((1 <= t <= 15) if j < row[2] else t == 0 for j, t in enumerate(row[6:22])),
                    "every original parameter and result type word")
            require(order[row[24]] == symbol_name, "interface ordinal binds complete unit source")
            contracts.append(dict(symbol_ordinal=i, name=symbol_name, imported=is_imported,
                complete_record_hex=interfaces[64 + (i - 2) * 256:64 + (i - 1) * 256].hex(),
                complete_u64_words=[str(x) for x in row]))
            string_cursor += len(symbol_name.encode()) + 1
    require(string_cursor == len(stringtab), "complete symbol string table, without unused suffix")
    require([s["name"] for s in symbols[2:meta[4] + 2]] == plan["exports"]
            and {s["name"] for s in symbols[meta[4] + 2:]} == imported,
            "all actual exports and imports equal the complete fixed unit plan")
    view = inspector.inspect(source, raw)
    require(view["function_count"] == len(order)
            and set(view["exports"]) == set(plan["exports"])
            and set(view["imports"]) == imported, "original independent stack/source inspector full result")
    local_ranges = [(row["offset"], row["offset"] + row["size"], row["name"])
                    for row in view["records"] if not row["imported"]]
    relocations, previous, actual_counts = [], -1, {}
    for i in range(len(relas) // 24):
        offset, packed, addend = struct.unpack("<QQq", relas[i * 24:(i + 1) * 24])
        kind, symbol = packed & 0xffffffff, packed >> 32
        require(offset > previous and kind == 4 and addend == -4
                and meta[4] + 2 <= symbol < meta[2] + 2
                and 1 <= offset <= len(text) - 4 and text[offset - 1] == 232
                and text[offset:offset + 4] == bytes(4),
                "every actual original module relocation, call opcode and unpatched operand")
        owners = [n for lo, hi, n in local_ranges if lo <= offset - 1 and offset + 4 <= hi]
        require(len(owners) == 1, "actual relocation has exactly one complete caller function")
        caller, target = owners[0], symbols[symbol]["name"]
        actual_counts.setdefault(caller, Counter())[target] += 1
        relocations.append(dict(unit_ordinal=ordinal, local_relocation_ordinal=i,
            complete_record_hex=relas[i * 24:(i + 1) * 24].hex(),
            text_operand_offset=offset, kind=kind, symbol_ordinal=symbol, addend=str(addend),
            caller=caller, target=target, complete_call_bytes_hex=text[offset - 1:offset + 4].hex()))
        previous = offset
    expected_counts = {caller: Counter({target: count for target, count in calls.items() if target in imported})
                       for caller, calls in call_counts.items()}
    require(all(actual_counts.get(caller, Counter()) == targets for caller, targets in expected_counts.items())
            and set(actual_counts) <= set(expected_counts),
            "every actual relocation matches each complete source caller/target multiplicity")
    section_reports = []
    labels = ("name_offset", "kind", "flags", "address", "offset", "bytes", "link", "info", "alignment", "entry_bytes")
    for i, section in enumerate(sections):
        item = dict(ordinal=i, name="" if i == 0 else cstring(names, section[0]),
            complete_header_hex=raw[shoff + i * 64:shoff + (i + 1) * 64].hex(),
            complete_values={key: str(value) for key, value in zip(labels, section)},
            content_identity=identity(content[i]))
        if i != 1:
            item["complete_content_hex"] = content[i].hex()
        section_reports.append(item)
    return dict(schema="heptatorch.current3424.link-failure.complete-original-ELF.v1",
        status="PASS_COMPLETE_ORIGINAL_OBJECT_READBACK", unit=plan["name"], ordinal=ordinal,
        source_identity=identity(source), object_identity=identity(raw),
        complete_ELF_header_hex=raw[:64].hex(), complete_sections=section_reports,
        complete_symbols=symbols, complete_interfaces=contracts, original_inspect_stack=view,
        complete_relocations=relocations, relocation_count=len(relocations),
        complete_per_caller_external_source_counts={k: dict(sorted(v.items())) for k, v in expected_counts.items()},
        all_actual_relocations_equal_source_multiplicities=True,
        original_linker_machine_instruction_decoder_replayed=False,
        compiler_executed=False, native_executed=False, qualification="HOLD")


def inspect_request(request, build, plan, source_read, inspector):
    require(identity(request) == dict(bytes=build["processes"][-1]["input_bytes"],
            sha256=build["processes"][-1]["input_sha256"])
            and len(request) <= 33554432, "actual recorded whole original linker stdin and input32 budget")
    require(request[:8] == b"HIACGS01" and words(request, 8, 3) == [62, 4, 0]
            and request[32:36] == b"step", "complete original link frame and entry name")
    roster = plan["unit_roster"]
    require(len(roster) == len(build["units"]) == 62 and len(build["processes"]) == 63,
            "complete exact original first cold process census")
    output, intervals, cursor, global_count, object_bytes = [], [], 36, 0, 0
    for i, (unit, actual, process) in enumerate(zip(roster, build["units"], build["processes"][:-1])):
        require(unit["name"] == actual["name"] == process["name"] and process["exit_code"] == 0
                and process["started"] is True and process["stdout_EOF"] is True
                and process["stderr_EOF"] is True and process["stderr_bytes"] == 0
                and process["input_sha256"] == unit["source"]["sha256"]
                and process["input_bytes"] == unit["source"]["bytes"],
                "each original actual successful compiler child and full planned source")
        size = words(request, cursor, 1)[0]
        frame_offset, cursor = cursor, cursor + 8
        raw = interval(request, cursor, size)
        object_pin = identity(raw)
        require(object_pin == dict(bytes=actual["object_bytes"], sha256=actual["object_sha256"])
                == dict(bytes=process["stdout_bytes"], sha256=process["stdout_sha256"]),
                "every complete actual ELF slice equals its original compiler stdout")
        source = source_read("cold/a/native/" + unit["name"] + ".hepta", unit["source"])
        require(identity(source) == unit["source"], "whole original HIA source, independently read")
        try:
            report = decode_object(raw, source, unit, inspector, i)
        except (AssertionError, ValueError, UnicodeError, struct.error, KeyError, IndexError) as error:
            report = dict(schema="heptatorch.current3424.link-failure.complete-original-ELF.v1",
                status="OBSERVED_ORIGINAL_OBJECT_READER_REFUSAL", unit=unit["name"], ordinal=i,
                source_identity=identity(source), object_identity=object_pin,
                complete_object_hex=raw.hex(), error_type=type(error).__name__, error=str(error),
                complete_relocations=[], relocation_count=None, compiler_executed=False,
                native_executed=False, qualification="HOLD")
        for row in report["complete_relocations"]:
            row["global_relocation_ordinal"] = global_count
            global_count += 1
        intervals.append(dict(ordinal=i, unit=unit["name"], size_word_offset=frame_offset,
            payload_offset=cursor, payload_end=cursor + size, object_identity=object_pin,
            source_identity=unit["source"], relocations=report["relocation_count"]))
        output.append(report)
        cursor += size
        object_bytes += size
    require(cursor == len(request) and object_bytes + 36 + 62 * 8 == len(request),
            "entire link request partitioned exactly, no prefix/suffix/omitted object")
    failures = [row["unit"] for row in output if row["status"] != "PASS_COMPLETE_ORIGINAL_OBJECT_READBACK"]
    if failures:
        return output, dict(schema="heptatorch.current3424.link-failure.complete-original-request.v1",
            status="COMPLETE_ORIGINAL_REQUEST_WITH_OBJECT_READER_REFUSALS",
            request_identity=identity(request), complete_request_intervals=intervals,
            complete_object_count=62, complete_object_bytes=object_bytes,
            object_reader_refusals=failures, complete_actual_relocation_count=None,
            original_relocation_capacity=32768, first_native_linker_refusal_proven=False,
            full_ELF_bytes_preserved_in_complete_link_request=True,
            refused_objects_preserved_in_full_hex=True, compiler_executed=False,
            native_executed=False, failure_reclassified=False, runtime_qualified=False,
            qualification="HOLD")
    views = [item["original_inspect_stack"] for item in output]
    independent_stack = inspector.longest(views)
    require({key: independent_stack[key] for key in build["stack"]} == build["stack"]
            and independent_stack["required_stack_bytes"] <= 8388608,
            "whole original stack/DAG inspector rerun agrees with complete actual build report")
    global_symbols, duplicate_symbols = {}, []
    for report in output:
        for symbol in report["complete_symbols"]:
            if symbol["binding"] and symbol["section"]:
                if symbol["name"] in global_symbols:
                    duplicate_symbols.append(symbol["name"])
                global_symbols[symbol["name"]] = dict(unit=report["unit"], symbol=symbol)
    unresolved = sorted({row["target"] for report in output for row in report["complete_relocations"]}
                        - set(global_symbols))
    imported_signatures, exported_signatures = [], {}
    for report in output:
        for row in report["complete_interfaces"]:
            signature = row["complete_u64_words"][2:24]
            if row["imported"]:
                imported_signatures.append((report["unit"], row["name"], signature))
            else:
                exported_signatures[row["name"]] = signature
    signature_mismatches = [dict(unit=unit, target=target, actual=signature,
            exporter=exported_signatures.get(target))
        for unit, target, signature in imported_signatures
        if exported_signatures.get(target) != signature]
    first_over_limit = next((row for report in output for row in report["complete_relocations"]
                            if row["global_relocation_ordinal"] == 32768), None)
    summary = dict(schema="heptatorch.current3424.link-failure.complete-original-request.v1",
        status="PASS_COMPLETE_ORIGINAL_REQUEST_AND_RELOCATION_READBACK",
        request_identity=identity(request), complete_request_intervals=intervals,
        complete_object_count=62, complete_object_bytes=object_bytes,
        complete_actual_relocation_count=global_count, original_relocation_capacity=32768,
        complete_actual_relocation_capacity_exceeded=global_count > 32768,
        first_record_above_original_relocation_capacity=first_over_limit,
        source_prediction_relocation_count=32848,
        actual_relocation_count_equals_previous_source_prediction=global_count == 32848,
        complete_symbol_count=sum(len(r["complete_symbols"]) for r in output),
        original_symbol_capacity=32768, complete_global_export_count=len(global_symbols),
        original_global_capacity=8192, duplicate_global_names=duplicate_symbols,
        unresolved_relocation_targets=unresolved, complete_signature_mismatches=signature_mismatches,
        original_inspect_stack_complete_result=independent_stack,
        original_native_linker_exit_code=build["processes"][-1]["exit_code"],
        original_native_linker_stderr_bytes=build["processes"][-1]["stderr_bytes"],
        first_native_linker_refusal_proven=False,
        first_refusal_remaining_boundary="The original native machine-instruction scanner and every earlier linker predicate have not been replayed. Complete actual relocation overflow is a necessary rejection condition, not proof that it was the first refusal.",
        full_ELF_bytes_preserved_in_complete_link_request=True,
        compiled_code_or_linker_executed=False, compiler_executed=False, native_executed=False,
        failure_reclassified=False, runtime_qualified=False, qualification="HOLD")
    return output, summary
