#!/usr/bin/env python3
"""Read every original object, linked byte and stack path for one exact R53 image."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import re
import struct
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
FROZEN_SHA256 = "e1b2d94ca0ee2a3201a0a87fcd97fee383680a634abafec3b74767ffea51ef1a"


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def prefix(source, image_bytes, step, close, maximum_stack):
    """Evaluate the complete pinned straight-line f6 and its byte-access helpers."""
    functions = {m[1]: m[0] for m in re.finditer(r"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n", source, re.M)}
    body = functions["f6"]
    need(hashlib.sha256(body.encode()).hexdigest() == "fc7dd39224b7f8c0c3e69f4a306a61342836d15aebf9e1ebcde0567f92ca1ed3", "complete exact startup function")
    output, workspace = bytearray(4096), bytearray(112)
    for offset, value in ((64, image_bytes), (88, step), (96, close), (104, maximum_stack)):
        struct.pack_into("<Q", workspace, offset, value)
    values, writes, reads = {"v0": output, "v1": workspace}, [], []
    statements = body.splitlines()
    need(statements[1] == "block b0(v0:mutbuf,v1:mutbuf)" and statements[-1] == "end", "single complete startup block")
    for line in statements[2:-1]:
        if line.startswith("  ret("):
            need(line == "  ret(v2)" and values["v2"] == 0, "original startup success return")
            continue
        match = re.fullmatch(r"  (v\d+):u64 = ([a-z.]+)\(([^)]*)\)(.*)", line)
        need(match is not None, "every original startup instruction")
        name, operation, operands, attrs = match.groups()
        need(name not in values, "unique startup SSA definition")
        args = [values[item] for item in operands.split(",")] if operands else []
        attributes = json.loads(attrs) if attrs.strip() else {}
        if operation == "const":
            need(not args and set(attributes) == {"value"}, "exact constant")
            result = attributes["value"]
        elif operation in ("int.add.wrap", "int.sub.wrap"):
            need(len(args) == 2 and not attrs, "exact wrapping arithmetic")
            result = (args[0] + args[1] if operation == "int.add.wrap" else args[0] - args[1]) & ((1 << 64) - 1)
        else:
            need(operation == "call" and set(attributes) == {"function"}, "exact helper call")
            helper = attributes["function"]
            if helper == "f13":
                need(len(args) == 2 and args[0] is workspace and args[1] in (64, 88, 96, 104), "complete startup workspace read")
                result = struct.unpack_from("<Q", workspace, args[1])[0]
                reads.append({"offset": args[1], "value": result})
            else:
                need(helper in ("f14", "f15") and args[0] is output, "original byte store helper")
                width = args[3] if helper == "f14" else 8
                need(len(args) == (4 if helper == "f14" else 3) and 0 <= width <= 8
                     and 0 <= args[1] <= 4096 - width, "full byte-store extent")
                output[args[1]:args[1] + width] = args[2].to_bytes(8, "little")[:width]
                writes.append({"offset": args[1], "bytes": width, "value": args[2]})
                result = 0
        need(isinstance(result, int) and 0 <= result < 1 << 64, "u64 startup result")
        values[name] = result
    need(len(writes) == 191 and len(reads) == 5, "all original startup writes and reads")
    return bytes(output), {"function": pin(body.encode()), "writes": writes, "reads": reads,
                           "helpers": {name: pin(functions[name].encode()) for name in ("f13", "f14", "f15")}}


def stack_paths(units):
    exports = {}
    for number, unit in enumerate(units):
        for name, ordinal in unit["exports"].items():
            need(name not in exports, "unique graph export")
            exports[name] = (number, ordinal)
    edges, weights = {}, {}
    for number, unit in enumerate(units):
        for ordinal, record in enumerate(unit["records"]):
            node = (number, ordinal)
            edges[node] = ({exports[record["name"]]} if record["imported"] else {(number, target) for target in record["calls_from_source"]})
            weights[node] = 0 if record["imported"] else record["decoded_frame"] + 16
    done, active = {}, set()
    for first in sorted(edges):
        if first in done:
            continue
        active.add(first)
        work = [(first, iter(sorted(edges[first])))]
        while work:
            node, children = work[-1]
            target = next(children, None)
            if target is None:
                done[node] = weights[node] + max((done[t] for t in edges[node]), default=0)
                active.remove(node)
                work.pop()
            elif target not in done:
                need(target not in active, "acyclic complete stack graph")
                active.add(target)
                work.append((target, iter(sorted(edges[target]))))
    need(len(done) == len(edges), "all original graph nodes")
    return {"maximum_path_bytes": max(done.values()), "reserved_helper_and_startup_bytes": 4096,
            "required_stack_bytes": max(done.values()) + 4096, "sum_all_frames_bytes": sum(weights.values()),
            "per_function_path_bytes": {str(a) + ":" + str(b): value for (a, b), value in sorted(done.items())}}, {
            "nodes": len(edges), "edges": sum(map(len, edges.values())),
            "adjacency": {str(a) + ":" + str(b): [str(x) + ":" + str(y) for x, y in sorted(targets)] for (a, b), targets in sorted(edges.items())}}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("candidate", "composition-index", "binary", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--source-index-sha256", required=True)
    parser.add_argument("--expected-sha256", required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize, "use unoptimized Python -I -S -B")
    frozen_raw = (HERE / "FROZEN_INPUTS.json").read_bytes()
    need(pin(frozen_raw)["sha256"] == FROZEN_SHA256, "complete pinned reader manifest")
    frozen = json.loads(frozen_raw)
    bound = {str(REPO / name): identity for name, identity in frozen["files"].items()}
    bound.update({str(HERE / "original" / name): identity for name, identity in frozen["original"].items()})
    bound.update({str(HERE / "FROZEN_INPUTS.json"): pin(frozen_raw), str(Path(__file__)): pin(Path(__file__).read_bytes())})
    need(all(pin(Path(name).read_bytes()) == identity for name, identity in bound.items()), "every reader input pinned")
    sys.path.insert(0, str(REPO / "tests/integrated_compat_r53_v1"))
    import common as C
    import verify as V
    original, _ = C.frozen_inputs()
    candidate, index, binary, build_path, output = [p.resolve() for p in
        (args.candidate, args.composition_index, args.binary, args.build_report, args.output)]
    need(not output.exists() and not output.is_relative_to(candidate), "fresh separate readback output")
    custody = V.build(candidate, index, args.source_index_sha256, binary, args.expected_sha256, build_path, original)
    bound.update(custody["bound_inputs"])
    bound.update(custody["build_artifacts"])
    build = C.read(build_path)
    stack_path = candidate / "source82/tools/stack_budget/inspect_stack.py"
    need(C.file_pin(stack_path) == frozen["stack_reader"], "unchanged original stack-table reader")
    stack_reader = C.load_module(stack_path, "_r53_original_stack_reader")
    elf_reader = C.load_module(HERE / "original/link_object_review.py", "_r53_original_object_reader")
    linker_source = (HERE / "original/image16-linker.hepta").read_text()
    lock = C.read(HERE / "original/native-lock.json")
    need(lock["entropy_source_sha256"] == pin(linker_source.encode())["sha256"]
         and lock["native"]["sha256"] == frozen["original_linker_sha256"] == build["linker_sha256"], "published exact source/native linker binding")
    request_path = build_path.parent / "link.request.bin"
    request = request_path.read_bytes()
    bound[str(request_path)] = pin(request)
    process = build["processes"][-1]
    need(pin(request) == {"bytes": process["input_bytes"], "sha256": process["input_sha256"]}, "actual complete linker input")
    need(request[:8] == b"HIACGS01" and struct.unpack_from("<3Q", request, 8) == (64, 4, 0)
         and request[32:36] == b"step", "unchanged 64-object session request")
    manifest = C.read(candidate / "source82/tools/current_runtime/source/manifest.json")
    objects, stacks, layout, raw_objects = [], [], [], []
    offset, cursor = 36, 4096
    for number, unit in enumerate(manifest["units"]):
        raw = (build_path.parent / (unit["name"] + ".o")).read_bytes()
        size = struct.unpack_from("<Q", request, offset)[0]
        offset += 8
        need(size == len(raw) and request[offset:offset + size] == raw, "all complete ordered object frames")
        offset += size
        source = (candidate / "source82/tools/current_runtime/source" / unit["path"]).read_bytes()
        current = None
        for line in source.decode().splitlines():
            if line.startswith("fn "):
                current = None if line.endswith("external()") else line[3:line.index("(")]
            elif line == "end":
                current = None
            elif current is not None:
                calls = re.findall(r'\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}', line)
                need(current not in calls, "direct self-call requires a separate verified tail-call rule")
        decoded = stack_reader.inspect(source, raw)
        obj = elf_reader.parse_elf(raw, unit["name"])
        for section in obj["sections"]:
            if not section["flags"] & 2:
                continue
            need(section["name"] == ".text" and section["type"] == 1 and section["flags"] == 6, "original RX text-only objects")
            alignment = section["alignment"] or 1
            start = (cursor + alignment - 1) & -alignment
            section["image_offset"] = start
            layout.append({"object": unit["name"], "object_index": number, "start": start, "bytes": section["size"], "padding": start - cursor})
            cursor = start + section["size"]
        objects.append(obj)
        stacks.append(decoded)
        raw_objects.append(raw)
    need(offset == len(request) and len(objects) == 64, "complete original link request consumed")
    stack, graph = stack_paths(stacks)
    need(stack == stack_reader.longest(stacks), "every independent DFS path equals the complete original queue result")
    need(set(build["stack"]) == {"maximum_path_bytes", "required_stack_bytes", "reserved_helper_and_startup_bytes", "sum_all_frames_bytes"}
         and {key: stack[key] for key in build["stack"]} == build["stack"], "all four original cold stack aggregates")
    need(stack["required_stack_bytes"] <= original["limits"]["stack_bytes"], "original complete stack limit")
    image_bytes = (cursor + 4095) & -4096
    need(image_bytes == custody["native"]["bytes"] <= original["limits"]["image_bytes"], "original complete image extent")
    globals_ = {}
    for obj in objects:
        for table in obj["symbol_tables"].values():
            for symbol in table:
                if symbol["binding"] == 1 and symbol["section"]:
                    need(symbol["name"] not in globals_, "unique original global symbols")
                    globals_[symbol["name"]] = obj["sections"][symbol["section"]]["image_offset"] + symbol["value"]
    need("step" in globals_ and "close" in globals_, "both original session exports")
    header, header_proof = prefix(linker_source, image_bytes, globals_["step"], globals_["close"], stack["maximum_path_bytes"])
    reconstructed = bytearray(image_bytes)
    reconstructed[:4096] = header
    for raw, obj in zip(raw_objects, objects):
        for section in obj["sections"]:
            if "image_offset" in section:
                at, source_at, size = section["image_offset"], section["offset"], section["size"]
                reconstructed[at:at + size] = raw[source_at:source_at + size]
    relocations, patch_ranges = [], []
    for obj in objects:
        for table in obj["symbol_tables"].values():
            need(all(symbol["name"] in globals_ for symbol in table if symbol["binding"] == 1 and not symbol["section"]), "all external symbols resolved")
        for relocation in obj["relocations"]:
            symbol = obj["symbol_tables"][relocation["table"]][relocation["symbol"]]
            target = (obj["sections"][symbol["section"]]["image_offset"] + symbol["value"]
                      if symbol["section"] else globals_[symbol["name"]])
            place = obj["sections"][relocation["section"]]["image_offset"] + relocation["offset"]
            displacement = target + relocation["addend"] - place
            need(-(1 << 31) <= displacement < 1 << 31, "signed PLT32 displacement")
            struct.pack_into("<i", reconstructed, place, displacement)
            patch_ranges.append((place, place + 4))
            relocations.append({"object": obj["name"], "symbol": symbol["name"], "place": place,
                                "target": target, "addend": relocation["addend"], "displacement": displacement})
    patch_ranges.sort()
    need(all(a[1] <= b[0] for a, b in zip(patch_ranges, patch_ranges[1:])), "all relocation writes disjoint")
    actual = binary.read_bytes()
    need(bytes(reconstructed) == actual, "every byte of the actual linked image equals its independent source/object reconstruction")
    need(not C.unchanged(bound), "all source, machine and verifier inputs remain unchanged")
    report = {"schema": "heptatorch.integrated-machine-readback.complete.r53.v1",
              "status": "PASS_ALL64_LINK_BYTES_AND_STACK", "native": custody["native"],
              "source_index": custody["source_index"], "build_report": custody["build_report"],
              "limits": custody["limits"], "objects": objects, "source_machine_stack_tables": stacks,
              "layout": layout, "global_symbols": globals_, "relocations": relocations,
              "stack": stack, "graph": graph, "complete_prefix": header_proof,
              "prefix": pin(header), "reconstructed_image": pin(reconstructed),
              "all_image_bytes_equal": True, "all_function_stack_paths_equal": True,
              "all_source_direct_self_calls": 0,
              "all_inputs_unchanged": True, "inputs": bound,
              "linker_source_native_binding": "published exact content lock; no toolchain rebuild by this reader",
              "native_execution_performed": False, "full_SOURCE_admission": False,
              "full_pytorch_rewrite_complete": False, "reader": C.file_pin(Path(__file__))}
    raw = C.json_bytes(report)
    packed = gzip.compress(raw, compresslevel=9, mtime=0)
    output.mkdir(parents=True)
    (output / "COMPLETE_READBACK.json.gz").write_bytes(packed)
    need(gzip.decompress((output / "COMPLETE_READBACK.json.gz").read_bytes()) == raw, "complete proof write/readback")
    summary = {"schema": "heptatorch.integrated-machine-readback.summary.r53.v1", "status": report["status"],
               "native": custody["native"], "source_index": custody["source_index"], "objects": 64,
               "global_symbols": len(globals_), "relocations": len(relocations),
               "stack_nodes": graph["nodes"], "stack_edges": graph["edges"],
               "maximum_stack_path_bytes": stack["maximum_path_bytes"], "required_stack_bytes": stack["required_stack_bytes"],
               "original_image_limit": original["limits"]["image_bytes"], "image_headroom": original["limits"]["image_bytes"] - len(actual),
               "complete_prefix_writes": len(header_proof["writes"]), "all_image_bytes_equal": True,
               "all_function_stack_paths_equal": True, "all_inputs_unchanged": True,
               "all_source_direct_self_calls": 0,
               "complete_record": {"compressed": pin(packed), "uncompressed": pin(raw)},
               "native_execution_performed": False, "full_SOURCE_admission": False, "full_pytorch_rewrite_complete": False,
               "reader": C.file_pin(Path(__file__)), "frozen_inputs": pin(frozen_raw)}
    C.write(output / "SUMMARY.json", summary)
    print(json.dumps(summary, sort_keys=True))


if __name__ == "__main__":
    main()
