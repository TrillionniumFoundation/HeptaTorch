#!/usr/bin/env python3
"""Restore complete original Int64 reports with unchanged lossless reader primitives; no numerical execution."""
import argparse,ast,base64,decimal,hashlib,json,stat,sys,textwrap,zlib
from pathlib import Path
BOUND={}
EMPTY=hashlib.sha256(b"").hexdigest()
def need(ok, message):
    if not ok:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def stable(path):
    path = Path(path)
    a = path.lstat()
    need(path.is_absolute() and path.resolve() == path and not path.is_symlink()
         and stat.S_ISREG(a.st_mode) and a.st_nlink == 1, "ordinary complete input " + str(path))
    raw = path.read_bytes()
    b = path.lstat()
    need(len(raw) == a.st_size and all(getattr(a, k) == getattr(b, k) for k in
         ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "stable whole read " + str(path))
    return raw

def bind(path, wanted=None):
    path = Path(path).absolute()
    raw = stable(path)
    got = pin(raw)
    need(wanted is None or got == wanted, "complete fixed bytes " + str(path))
    need(str(path) not in BOUND or BOUND[str(path)] == got, "input identity changed " + str(path))
    BOUND[str(path)] = got
    return raw

def reject_constant(value):
    raise ValueError("non-finite JSON token " + value)

def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON object member " + key)
        result[key] = value
    return result

def parse(raw, exact_numbers=False):
    return json.loads(raw, parse_int=int,
                      parse_float=decimal.Decimal if exact_numbers else float,
                      parse_constant=reject_constant, object_pairs_hook=unique_pairs)

def save(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as output:
        output.write(raw)
    need(stable(path) == raw, "complete output readback " + str(path))

def save_json(path, value):
    save(path, (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode())

def process_ok(receipt, label):
    need(receipt.get("started") is True and receipt.get("exit_code") == 0
         and receipt.get("stdout_EOF") is True and receipt.get("stderr_EOF") is True
         and receipt.get("stderr_bytes") == 0 and receipt.get("stderr_sha256") == EMPTY,
         "complete original successful process " + label)
    need(not any(receipt.get(k) for k in ("timed_out", "forced_cleanup", "execution_error",
         "resource_violation", "cleanup_errors", "terminated_process_groups",
         "running_descendants_after_cleanup")), "original process limits and cleanup " + label)

def stream_ok(raw, receipt, stream, label):
    need(pin(raw) == dict(bytes=receipt[stream + "_bytes"], sha256=receipt[stream + "_sha256"]),
         "entire original process " + stream + " " + label)

def unwrap_response(raw):
    response = parse(raw)
    need(not response.get("isError"), "successful original tool response")
    if isinstance(response.get("structuredContent"), dict):
        return response["structuredContent"]
    values = [x["text"] for x in response["content"] if x["type"] == "text"]
    need(len(values) == 1, "one complete original response payload")
    return parse(values[0])

def function(raw, name):
    source = raw.decode()
    nodes = [node for node in ast.parse(source).body
             if isinstance(node, ast.FunctionDef) and node.name == name]
    need(len(nodes) == 1, "one complete original function " + name)
    return ast.get_source_segment(source, nodes[0]).encode()

def big_integer_count(value):
    count = 0
    pending = [value]
    while pending:
        current = pending.pop()
        if type(current) is int:
            count += abs(current) > (1 << 53)
        elif isinstance(current, dict):
            pending.extend(current.values())
        elif isinstance(current, list):
            pending.extend(current)
    return count


def relative(root, name):
    need(isinstance(name, str) and name and "\\" not in name, "bounded relative source name")
    path = Path(name)
    need(not path.is_absolute() and ".." not in path.parts and "." not in path.parts
         and path.as_posix() == name, "canonical relative source name")
    return root / path


def simple(value):
    return {key: value[key] for key in ("bytes", "sha256")}


def restore_reference(root, cfg, output, original94):
    raw = bind(relative(root, cfg["mapping"]["path"]), simple(cfg["mapping"]))
    mapping = parse(raw)
    need(mapping == cfg["mapping_values"] and len(mapping) == len(set(mapping.values())) == 26,
         "all26 exact original reference report and source files")
    prefix = "/data/heptatorch-int64-matmul92-fixed-reference-v1/actual92/"
    locations, recovered = {}, {}
    for old, name in mapping.items():
        need(name in cfg["files"], "whole fixed reference member")
        data = bind(relative(root, cfg["input_prefix"] + "/" + name), cfg["files"][name])
        target = (relative(output / "actual92", old[len(prefix):]) if old.startswith(prefix)
                  else relative(output / "relocated", name))
        save(target, data)
        locations[old] = str(target)
        recovered[old] = dict(path=str(target), **pin(data))
    raw = bind(relative(root, cfg["custody_manifest"]["path"]), simple(cfg["custody_manifest"]))
    manifest = parse(raw)
    need(manifest["schema"] == "heptatorch.complete-private-custody-portable-transport.r146.v1"
         and len(manifest["parts"]) == 43 and manifest["parts"] == cfg["custody_parts"]
         and manifest["gzip"] == cfg["gzip"], "one exact complete original custody transport")
    compressed = bytearray()
    intervals = []
    for index, row in enumerate(manifest["parts"]):
        need(row["path"] == "parts/custody-part-%04d.b64" % index, "original contiguous43 part order")
        encoded = bind(relative(root, cfg["custody_prefix"] + "/" + row["path"]), simple(row))
        need(encoded.endswith(b"\n") and b"\n" not in encoded[:-1], "one whole original base64 line")
        part = base64.b64decode(encoded[:-1], validate=True)
        need(base64.b64encode(part) + b"\n" == encoded and pin(part) == simple(row["raw"])
             and len(part) == min(45000, cfg["gzip"]["bytes"] - len(compressed)),
             "whole original interval and canonical base64 padding")
        intervals.append(dict(index=index, offset=len(compressed), encoded=pin(encoded), raw=pin(part)))
        compressed.extend(part)
    need(pin(compressed) == simple(cfg["gzip"]), "complete original compressed SHA")
    decoder = zlib.decompressobj(31)
    custody_raw = decoder.decompress(compressed, cfg["custody"]["bytes"] + 1)
    need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
         and decoder.flush() == b"" and pin(custody_raw) == cfg["custody"],
         "original gzip CRC32 EOF and every full custody byte")
    custody = parse(custody_raw, True)
    need(custody["files"] == len(custody["whole_private_installation"]) == 17467
         and custody["official_members"] == len(custody["whole_official_member_comparisons"]) == 12567
         and custody["logical_bytes"] == 1143467578
         and custody["original_file_modes_and_all_single_links_checked"] is True
         and custody["all_complete_inputs_unchanged"] is True,
         "whole original private file and official member custody")
    custody_path = output / "custody/complete-private-custody.json"
    save(custody_path, custody_raw)
    del custody, custody_raw, compressed
    suite = parse(bind(output / "actual92/report.json", cfg["suite"]), True)
    for side in ("before", "after"):
        need(simple(suite[side]) == cfg["custody"], "both original complete custody endpoint pins")
        locations[suite[side]["path"]] = str(custody_path)
    names = set(suite["inputs"]) | set(suite["fixed_sources"]) | {
        suite["before"]["path"], suite["after"]["path"]}
    need(names <= set(locations) and len(names) == 21, "all eight inputs, eleven fixed sources and both custody endpoints")
    relocations = {name: locations[name] for name in sorted(names)}
    for group in ("inputs", "fixed_sources"):
        for name, expected in suite[group].items():
            bind(Path(locations[name]), simple(expected))
    relocation_path = output / "reference-relocations.json"
    save_json(relocation_path, relocations)
    plan_raw = bind(original94, cfg["original94_fixture"])
    plan = parse(plan_raw, True)
    need(len(plan["cases"]) == 94 and plan["success_cases"] == 80 and plan["refusal_cases"] == 14,
         "same entire original94 literal cases")
    block = bind(Path(__file__).with_name("historical-reference-block.py"), cfg["reference_block"])
    original_reference_reads = {}
    def bound_reference(path, expected=None):
        selected = Path(relocations.get(str(path), str(path)))
        data = bind(selected, simple(expected) if expected is not None else None)
        original_reference_reads[str(path)] = dict(path=str(selected), **pin(data))
        return data
    import types
    scope = dict(need=need, pin=pin, simple=simple, bind=bound_reference,
        json=types.SimpleNamespace(loads=lambda value: parse(value, True)),
        a=types.SimpleNamespace(reference=output / "actual92"), relocations=relocations, plan=plan)
    exec(compile(textwrap.dedent(block.decode("ascii")),
         "<complete-original-fixed92-reference-and-custody-block>", "exec",
         dont_inherit=True, optimize=0), scope)
    need(scope["suite"] == suite and scope["t"]["cases"] == 92
         and scope["t"]["actual_process"]["pid"] == suite["process"]["pid"],
         "actual complete unchanged provenance block finished")
    for path, expected in list(BOUND.items()):
        need(pin(stable(path)) == expected, "whole reference recovery input/output unchanged")
    return dict(status="PASS_COMPLETE_ORIGINAL_FIXED92_REFERENCE_AND_CUSTODY",
        original_actual_Torch_reference_received=True,
        original_actual_Torch_reference_admission_complete=True,
        Torch_executed_this_run=False, native_executed_this_run=False,
        current_private_installation_scanned=False, original_private_files=17467,
        original_official_members=12567, original_reference_cases=92,
        original_reference_pid=suite["process"]["pid"], complete_suite=cfg["suite"],
        complete_custody=cfg["custody"], complete_gzip=simple(cfg["gzip"]),
        complete_custody_intervals=intervals, complete_reference_inputs=original_reference_reads,
        complete_recovered_files=recovered, reference_directory=str(output / "actual92"),
        reference_relocations=dict(path=str(relocation_path), **pin(stable(relocation_path))),
        entire_original_reference_block=cfg["reference_block"],
        original94_fixture=pin(plan_raw), new_numeric_qualification=False, qualification="HOLD")


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.version_info[:2] == (3, 12), "CPython3.12 -I -S -B complete historical data recovery")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("source-root", "original94", "config", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--config-sha256", required=True)
    args = parser.parse_args()
    root = args.source_root.absolute()
    need(root.resolve(strict=True) == root and not root.is_symlink(), "canonical fixed original reference checkout")
    raw = bind(args.config)
    need(pin(raw)["sha256"] == args.config_sha256, "whole immutable reference configuration")
    cfg = parse(raw)
    bind(Path(__file__).resolve(), cfg["reader"])
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    need(output.resolve(strict=True) == output, "fresh canonical reference recovery output")
    result = dict(status="FAIL_COMPLETE_ORIGINAL_FIXED92_REFERENCE_RECOVERY",
        original_actual_Torch_reference_received=False,
        original_actual_Torch_reference_admission_complete=False,
        Torch_executed_this_run=False, native_executed_this_run=False, qualification="HOLD")
    try:
        result = restore_reference(root, cfg, output, args.original94.absolute())
    except BaseException as error:
        import traceback
        result["error"] = dict(type=type(error).__name__, message=str(error))
        save(output / "failure.txt", traceback.format_exc().encode("utf-8"))
        raise
    finally:
        result["complete_recovery_inputs"] = dict(sorted(BOUND.items()))
        save_json(output / "report.json", result)
        print(json.dumps({key: result.get(key) for key in
            ("status", "original_actual_Torch_reference_received",
             "original_actual_Torch_reference_admission_complete",
             "Torch_executed_this_run", "native_executed_this_run", "qualification")}), flush=True)
if __name__ == "__main__":
    main()
