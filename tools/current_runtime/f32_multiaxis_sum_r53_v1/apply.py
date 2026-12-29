#!/usr/bin/env python3
"""Compose the R51 HIA multi-axis F32 sum and its two protocol clients."""

import argparse
import gc
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys


REPOSITORY = Path(__file__).resolve().parents[3]
R51_INDEX = "04598cc6ccb905c4cfb2b6abbc9e6c6a42ff45668328366b32d2c7c6fae9036e"
SUM_SELECTOR = 0x53554D
REDUCTION = "f32_multiaxis_reduce_nograd_r46_v1"
DISPATCH = "softmin_protocol_previous_command"
TOKEN = "R53_CURRENT_OPERATION"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def replace_once(raw, before, after):
    require(raw.count(before) == 1, "expected one unchanged source fragment")
    return raw.replace(before, after, 1)


def patch_reduction(raw):
    text = raw.decode("ascii")
    text = replace_once(text,
        '  mean_supported:bool = compare.eq(v1,mean_code)\n',
        '  r53_mean_supported:bool = compare.eq(v1,mean_code)\n'
        '  r53_sum_code:u64 = const() {"value":7}\n'
        '  r53_sum_supported:bool = compare.eq(v1,r53_sum_code)\n'
        '  mean_supported:bool = bool.or(r53_mean_supported,r53_sum_supported)\n')
    original = ('block real_mean_sum_kind(sum_s:mutbuf,sum_public:u64,sum_keep:u64,'
                'sum_input_count:u64,sum_axis_count:u64,sum_tracking:u64)\n')
    replacement = original + (
        '  r53_sum_kind:u64 = const() {"value":7}\n'
        '  r53_is_sum:bool = compare.eq(R53_CURRENT_OPERATION,r53_sum_kind)\n'
        '  branch r53_is_sum r53_sum_native(sum_s,sum_public,sum_keep,sum_axis_count) '
        'r53_mean_sum_kind(sum_s,sum_public,sum_keep,sum_input_count,sum_axis_count,sum_tracking)\n'
        'block r53_sum_native(r53_s:mutbuf,r53_public:u64,r53_keep:u64,r53_count:u64)\n'
        '  r53_workspace:u64 = const() {"value":2048}\n'
        '  r53_dtype:u64 = const() {"value":0}\n'
        '  r53_result:u64 = call(r53_s,r53_public,r53_count,r53_workspace,r53_keep,r53_dtype,r53_workspace) {"function":"sd_sum_tensor"}\n'
        '  r53_success:bool = compare.ne(r53_result,r53_dtype)\n'
        '  branch r53_success mean_done(r53_result) mean_cleanup_failed(r53_s)\n'
        'block r53_mean_sum_kind(sum_s:mutbuf,sum_public:u64,sum_keep:u64,'
        'sum_input_count:u64,sum_axis_count:u64,sum_tracking:u64)\n')
    text = replace_once(text, original, replacement)
    begin = text.index("block r53_mean_sum_kind(")
    end = text.index("\nblock ", begin)
    mean_branch = text[begin:end]
    for parameter in ("sum_s", "sum_public", "sum_keep", "sum_input_count", "sum_axis_count", "sum_tracking"):
        mean_branch = re.sub(r"\b" + parameter + r"\b", "r53_mean_" + parameter, mean_branch)
    text = text[:begin] + mean_branch + text[end:]

    # Preserve the native sum/mean operation through the existing validation,
    # exact dimension metadata, live-Owner checks and cleanup blocks. Entry
    # already receives it; all other blocks receive one extra scalar SSA value.
    entry = "real_mean_dims_entry"
    blocks = re.findall(r"^block ([A-Za-z_][A-Za-z_0-9]*)\(", text, re.M)
    require(len(set(blocks)) == len(blocks), "duplicate reduction block")
    operation = {name: ("mean_operation" if name == entry else "r53_op_" + name)
                 for name in blocks}
    lines = []
    current = None
    for line in text.splitlines():
        match = re.fullmatch(r"block ([A-Za-z_][A-Za-z_0-9]*)\((.*)\)", line)
        if match:
            current = match[1]
            if current != entry:
                params = match[2]
                line = "block " + current + "(" + params + ("," if params else "") + operation[current] + ":u64)"
        elif current is not None:
            line = line.replace(TOKEN, operation[current])
            if line.startswith(("  jump ", "  branch ")):
                def append(match):
                    target, args = match[1], match[2]
                    require(target in operation and target != entry,
                            "unexpected reduction control-flow target")
                    return target + "(" + args + ("," if args else "") + operation[current] + ")"
                line = re.sub(r"([A-Za-z_][A-Za-z_0-9]*)\(([^()]*)\)", append, line)
        lines.append(line)
    return ("\n".join(lines) + "\n").encode("ascii")


def patch_dispatch(raw):
    text = raw.decode("ascii")
    text = replace_once(text,
        '  branch r46_mean_selected r46_mean_multi(',
        '  r53_sum_selector:u64 = const() {"value":5461325}\n'
        '  r53_sum_selected:bool = compare.eq(v1093,r53_sum_selector)\n'
        '  r53_reduction_selected:bool = bool.or(r46_mean_selected,r53_sum_selected)\n'
        '  branch r53_reduction_selected r46_mean_multi(')
    text = replace_once(text,
        '  multi_mean_operation:u64 = const() {"value":8}\n',
        '  r53_selector:u64 = const() {"value":5461325}\n'
        '  r53_sum_operation:bool = compare.eq(multi_mean_subop,r53_selector)\n'
        '  r53_sum_tag:u64 = const() {"value":7}\n'
        '  r53_mean_tag:u64 = const() {"value":8}\n'
        '  multi_mean_operation:u64 = select(r53_sum_operation,r53_sum_tag,r53_mean_tag)\n')
    return text.encode("ascii")


def patch_client(raw, matching):
    text = raw.decode("utf-8")
    anchor = '            bounded_f64 = meta.dtype is float64 and rank <= 4 and meta.numel <= 256\n'
    route = '''            if (operation == 7 and isinstance(dim, (tuple, list))
                    and meta.dtype is float32 and rank <= 4 and meta.numel <= 262144):
                raw_axes = tuple(int(axis) if isinstance(axis, bool)
                                 else _integer(axis, "dim") for axis in dim)
                axes = tuple(_axis(axis, rank, scalar=True) for axis in raw_axes)
                if len(set(axes)) != len(axes):
                    raise RuntimeError("a reduction dimension appears more than once")
                mask = sum(1 << axis for axis in axes) if axes and rank else (1 << rank) - 1
                # Keep the original signed dimension order for native Saved metadata.
                packed = (1 << 63) | mask | (len(raw_axes) << 4)
                for index, axis in enumerate(raw_axes):
                    packed |= (axis & 255) << (8 + 8 * index)
                return RETURN_SUM_RESULT
'''
    call = ('wrap_result(native_command(20, 5461325, handle, packed, keep))'
            if matching else
            'self._session._wrap(self._session.native.command(20, 5461325, handle, packed, keep))')
    route = route.replace("RETURN_SUM_RESULT", call)
    return replace_once(text, anchor, route + anchor).encode("utf-8")


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--compiler", type=Path)
    parser.add_argument("--linker", type=Path)
    args = parser.parse_args()
    require(sys.version_info >= (3, 12) and not sys.flags.optimize,
            "Python 3.12 or newer with assertions enabled is required")
    require(bool(args.compiler) == bool(args.linker), "supply both compiler and linker")
    r50 = load(REPOSITORY / "tools/current_runtime/r50.py", "r50_f32_sum")
    output = r50.clean(args.output)
    require(not output.exists(), "output must be fresh")
    original, index_raw, archive_raw, payloads = r50.load_package(REPOSITORY / "runtime/retained_cast_r51")
    require(identity(index_raw)["sha256"] == R51_INDEX, "exact R51 source index required")
    original_payloads = dict(payloads)
    output.mkdir(parents=True)
    source_prefix = "source82/tools/current_runtime/source/"
    builder_name = "source82/tools/current_runtime/build.py"
    builder_path = output / "candidate" / builder_name
    builder_path.parent.mkdir(parents=True)
    builder_path.write_bytes(payloads[builder_name])
    builder = load(builder_path, "r53_original_builder")
    aggregate = builder.parse_source(payloads[source_prefix + "runtime.hepta"])
    changes = {REDUCTION: patch_reduction(aggregate["definitions"][REDUCTION]),
               DISPATCH: patch_dispatch(aggregate["definitions"][DISPATCH])}
    manifest = json.loads(payloads[source_prefix + "manifest.json"])
    unit_records = []
    runtime = payloads[source_prefix + "runtime.hepta"]
    for name, replacement in changes.items():
        runtime = replace_once(runtime, aggregate["definitions"][name], replacement)
    current = builder.parse_source(runtime)
    require(current["definitions"].keys() == aggregate["definitions"].keys(),
            "native function set changed")
    require(all(current["definitions"][name] == raw for name, raw in aggregate["definitions"].items()
                if name not in changes), "unrelated native function changed")
    payloads[source_prefix + "runtime.hepta"] = runtime
    for unit in manifest["units"]:
        filename = source_prefix + unit["path"]
        before = payloads[filename]
        parsed = builder.parse_source(before, unit=True)
        edited = [name for name in changes if name in parsed["definitions"]]
        if not edited:
            continue
        after = before
        for name in edited:
            after = replace_once(after, parsed["definitions"][name], changes[name])
        admitted = builder.parse_source(after, unit=True)
        require(parsed["exports"] == admitted["exports"] and parsed["imports"] == admitted["imports"],
                "native ABI or import set changed")
        payloads[filename] = after
        unit["sha256"] = identity(after)["sha256"]
        unit_records.append({"name": unit["name"], "functions_changed": edited,
                             "before": identity(before), "after": identity(after),
                             "functions_including_imports": len(admitted["signatures"]),
                             "blocks": admitted["blocks"], "instructions": admitted["instructions"]})
    require(len(unit_records) == 2, "expected two changed native units")
    manifest["name"] = "current_f32_multiaxis_sum_r53_v1"
    manifest["runtime"] = {"path": "runtime.hepta", "sha256": identity(runtime)["sha256"],
                           **{key: current[key] for key in ("functions", "blocks", "instructions")}}
    payloads[source_prefix + "manifest.json"] = builder.json_bytes(manifest)
    for client in ("client14", "canonical-client14"):
        filename = client + "/heptatorch/_tensor.py"
        payloads[filename] = patch_client(payloads[filename], client == "client14")
    for name, raw in payloads.items():
        target = output / "candidate" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
    candidate_index = {"schema": "heptatorch.f32-multiaxis-sum.r53.source.v1",
                       "files": {name: identity(raw) for name, raw in payloads.items()}}
    write_json(output / "SOURCE_INDEX.json", candidate_index)
    report = {"schema": "heptatorch.f32-multiaxis-sum.r53.entry.v1", "status": "PASS_SOURCE_COMPOSITION",
              "base_source_index": identity(index_raw), "base_source_archive": identity(archive_raw),
              "source_files": len(payloads), "unchanged_native_functions": current["functions"] - len(changes),
              "source": manifest["runtime"], "changed_units": unit_records,
              "changed_files": [name for name in payloads if payloads[name] != original_payloads[name]],
              "limits": builder.LIMITS, "native_functions_added": 0, "sum_selector": SUM_SELECTOR,
              "runtime_qualified": False, "full_pytorch_rewrite_complete": False, "processes": [],
              "implementation": identity(Path(__file__).read_bytes())}
    # Native compilation has its own complete source reader. Keep only the
    # immutable file identities while it runs, instead of retaining both full
    # assemblies and parsed aggregate bodies in the waiting parent process.
    del original_payloads, payloads, aggregate, current, runtime, changes
    del parsed, admitted, before, after, raw, index_raw, archive_raw, original
    gc.collect()
    status = Path("/proc/self/status")
    if status.exists():
        for line in status.read_text().splitlines():
            if line.startswith("VmRSS:"):
                report["entry_resident_kib_before_cold"] = int(line.split()[1])
    if args.compiler:
        command = [sys.executable, "-I", "-S", "-B", str(builder_path),
                   "--source-root", str(output / "candidate" / source_prefix),
                   "--manifest", str(output / "candidate" / source_prefix / "manifest.json"),
                   "--compiler", str(r50.clean(args.compiler)), "--linker", str(r50.clean(args.linker)),
                   "--output", str(output / "native")]
        report["status"] = "BUILDING"
        write_json(output / "REPORT.json", report)
        try:
            r50.run_stage(command, "cold-build", output, report)
        except BaseException as error:
            report.update(status="FAIL", error={"type": type(error).__name__, "message": str(error)})
            write_json(output / "REPORT.json", report)
            raise
        build_raw = r50.read_regular(output / "native/build.json")
        build = r50.parse(build_raw)
        require(build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["limits"] == builder.LIMITS
                and not build["objects_reused"] and build["all_inputs_unchanged"], "invalid cold build")
        require(len(build["processes"]) == 65 and len(build["units"]) == 64
                and all(p["exit_code"] == 0 and p["stdout_EOF"] and p["stderr_EOF"]
                        and p["stderr_bytes"] == 0 for p in build["processes"]), "incomplete native children")
        report.update(status="PASS_NATIVE_BUILD_ONLY",
                      native=identity(r50.read_regular(output / "native/heptatorch")),
                      build_record=identity(build_raw), native_processes=65)
    require(all(identity(r50.read_regular(output / "candidate" / name)) == entry
                for name, entry in candidate_index["files"].items()),
            "candidate source changed during processing")
    report["all110_source_files_rechecked"] = True
    write_json(output / "REPORT.json", report)
    print(json.dumps({"status": report["status"], "report": str(output / "REPORT.json"),
                      "changed_units": unit_records, "native": report.get("native")}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
