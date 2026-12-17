#!/usr/bin/env python3
"""Read every captured original resource Owner, snapshot, rollback and wire byte."""
import sys
_EARLY_PROCESS_ATTEMPTS=[]
def _original9_earliest_pure_audit(event,arguments):
    if event.startswith(('subprocess.','os.exec','os.spawn','os.posix_spawn')) or event in ('os.system','os.fork','os.forkpty','pty.fork'):
        _EARLY_PROCESS_ATTEMPTS.append(event)
        raise RuntimeError('no process during original complete pure replay: '+event)
    if event=='import' and arguments and (arguments[0]=='torch' or arguments[0].startswith('torch.')):
        _EARLY_PROCESS_ATTEMPTS.append('import:'+arguments[0])
        raise RuntimeError('no Torch during original complete pure replay')
sys.addaudithook(_original9_earliest_pure_audit)
import argparse
import gzip
import json
import lzma
from pathlib import Path
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import entry
base, image = entry.base, entry.image


def save(path, value):
    with Path(path).open("xb") as stream:
        stream.write(image.json_bytes(value))


def references(value):
    if isinstance(value, dict):
        if {"path", "bytes", "sha256", "archive_sha256"} <= set(value):
            yield value
        for item in value.values():
            yield from references(item)
    elif isinstance(value, list):
        for item in value:
            yield from references(item)


def frames(raw, magic):
    at, rows = 0, []
    while at < len(raw):
        base.need(at + 16 <= len(raw) and raw[at:at + 8] == magic, "entire original framed stream")
        size = struct.unpack_from("<Q", raw, at + 8)[0]
        base.need(size <= 1 << 20 and at + 16 + size <= len(raw), "complete bounded original frame")
        rows.append(raw[at + 16:at + 16 + size])
        at += 16 + size
    base.need(at == len(raw), "exact complete framed stream EOF")
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("admission-config", "native-directory", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    base.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
              "isolated original predicates with no native execution")
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    report = dict(schema="heptatorch.exact2662.original-resource7.complete-captured-owner-read.v1",
        status="FAIL_INCOMPLETE", native_executed=False, Torch_executed=False,
        every_native_frame_has_both_Owner_endpoints=False,
        scope="All original captured Owners, complete snapshots, declared rollback pairs, negatives and every framed request/response")
    inputs = None
    code = 1
    try:
        admission, profile, source, resource, adapter_module, coordinator, qualifier = entry.install(args.admission_config)
        inputs = source.Inputs()
        inputs.bind(Path(__file__).resolve())
        source.verify(inputs, profile.repository)
        profile.admit_build(profile.build_directory, inputs.bind)
        native = args.native_directory.resolve(strict=True)
        census = sorted(str(p.relative_to(native)) for p in native.rglob("*") if p.is_file())
        initial = {}
        for relative in census:
            path = native / relative
            base.need(not path.is_symlink(), "no substituted captured-file symlink")
            inputs.bind(path)
            initial[str(path)] = dict(inputs.files[str(path)])
        actual = json.loads(inputs.bind(native / "report.json"))
        build_sha = base.sha(inputs.bind(profile.build_directory / "build.json"))
        population = qualifier.qualify_resource7(actual, build_sha, native, inputs)
        base.need(population["cases"] == population["native_sessions"] == 7
            and population["allocation_controls"] == 3, "entire original7 final qualifier")
        complete_owners = owner_bytes = snapshot_count = rollbacks = negatives = frame_count = 0
        suites = []
        for suite in ("r4", "backward", "r3"):
            adapter = adapter_module.Adapter(profile.repository, profile.build_directory,
                out / (suite + "-observer"), build_sha)
            adapter.package_checks(suite)
            adapter.owners(suite)
            observer = sys.modules["owner_view05"]
            state_module = sys.modules["owner_state"]
            directory = native / suite / "actual"
            observed = json.loads(inputs.bind(directory / "report.json"))
            original_root = profile.repository / (adapter_module.R3 if suite == "r3" else adapter_module.R4)
            protocol = adapter.plain(original_root / "protocol.py", "resource7_pure_protocol_" + suite)
            cases = []
            for case in observed["cases"]:
                root = directory / case["name"]
                expected = {}
                for row in references(case):
                    path = Path(row["path"])
                    base.need(path.name == str(path) and path.name.endswith(".owner.xz"), "original case-local complete Owner path")
                    base.need(path.name not in expected or expected[path.name] == row, "same complete Owner metadata")
                    expected[path.name] = row
                owner_paths = {p.name for p in root.glob("*.owner.xz")}
                base.need(owner_paths == set(expected), "every and only captured Owner has complete declared metadata")

                def owner(row):
                    compressed = inputs.bind(root / row["path"], row["archive_sha256"])
                    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
                    raw = decoder.decompress(compressed)
                    base.need(decoder.eof and not decoder.unused_data and len(raw) == row["bytes"]
                        and base.sha(raw) == row["sha256"] and row["path"] == row["sha256"] + ".owner.xz",
                        "whole original Owner XZ stream, length, hash and EOF")
                    return raw

                for row in expected.values():
                    raw = owner(row)
                    snapshot = observer.decode_owner(raw, 0)
                    observer.verify_snapshot(snapshot)
                    if raw:
                        state_module.State(raw).partition()
                    complete_owners += 1
                    owner_bytes += len(raw)
                declared_snapshots = set()
                for row in case["snapshots"]:
                    name = row["snapshot_file"]
                    base.need(Path(name).name == name and name not in declared_snapshots, "unique original snapshot path")
                    declared_snapshots.add(name)
                    zipped = inputs.bind(root / name)
                    full = gzip.decompress(zipped)
                    base.need(base.sha(full) == row["snapshot_sha256"], "entire original snapshot gzip and SHA")
                    snapshot = json.loads(full)
                    raw = owner(row["owner"])
                    decoded = observer.decode_owner(raw, snapshot["pointer"])
                    base.need(observer.canonical(decoded) == full and decoded == snapshot,
                              "every original full snapshot is exactly decoded from its captured complete Owner")
                    base.need(observer.verify_snapshot(decoded) == row["result"], "complete original Owner predicate result")
                    snapshot_count += 1
                base.need(declared_snapshots == {p.name for p in root.glob("*.snapshot.json.gz")},
                          "all captured full snapshots replayed")
                local_rollbacks = 0
                for row in case["events"]:
                    if "before" in row or "after" in row:
                        base.need("before" in row and "after" in row, "both declared rollback endpoints")
                        before, after = owner(row["before"]), owner(row["after"])
                        base.need(before == after and row["status"] == row["expected"],
                                  "complete original rollback bytes and unchanged expected refusal")
                        local_rollbacks += len(before)
                        rollbacks += 1
                base.need(local_rollbacks == case["rollback_bytes"], "complete original rollback byte denominator")
                declared_negatives = set()
                for row in case["negative_controls"]:
                    name = row["file"]
                    base.need(Path(name).name == name and name not in declared_negatives, "unique copied negative snapshot")
                    declared_negatives.add(name)
                    raw = gzip.decompress(inputs.bind(root / name))
                    base.need(base.sha(raw) == row["input_sha256"] and row["status"] == "PASS_EXPECTED_REJECTION",
                              "complete original negative-control bytes")
                    try:
                        observer.verify_snapshot(json.loads(raw))
                    except AssertionError as error:
                        base.need(error.args[0]["observer_rule"] == row["rule"], "same original copied-corruption refusal")
                    else:
                        raise ValueError("original negative snapshot was admitted")
                    negatives += 1
                base.need(declared_negatives == {p.name for p in root.glob("*.negative.json.gz")},
                          "all original copied-corruption snapshots replayed")
                transport = root / "transport"
                ledger = json.loads(inputs.bind(transport / "transport.json"))
                requests = frames(inputs.bind(transport / "requests.frames.bin"), b"HTOWNR01")
                responses = frames(inputs.bind(transport / "responses.frames.bin"), b"HTOWNS01")
                base.need(len(requests) == len(responses) == len(ledger["rows"]) == ledger["frames"]
                    == case["frames_before_EOF"] and ledger["exit_code"] == case["EOF_exit_code"] == 0
                    and ledger["executable_sha256"] == image.IMAGE and ledger["responses_before_stdin_eof"] is True,
                    "complete exact-image original native transport")
                for index, (request, response, row) in enumerate(zip(requests, responses, ledger["rows"]), 1):
                    base.need(row == dict(frame=index, pid=ledger["pid"], response_bytes=len(response), stdin_open=True),
                              "every original raw response and live-input ledger row")
                    protocol.parse(response)
                    if request[:8] == b"HTORCH03":
                        base.need(len(request) >= 32, "complete original request header")
                        count = struct.unpack_from("<Q", request, 8)[0]
                        base.need(32 + 64 * count <= len(request), "whole original command table")
                        opcodes = [struct.unpack_from("<Q", request, 32 + 64 * n)[0] for n in range(count)]
                        base.need(not set(opcodes).intersection({3, 115, 116, 117, 118, 119}),
                                  "actual complete original source-route opcode domain")
                frame_count += len(requests)
                cases.append(dict(name=case["name"], owners=len(expected), snapshots=len(declared_snapshots),
                    frames=len(requests), rollback_bytes=local_rollbacks, negatives=len(declared_negatives)))
            adapter.finish()
            suites.append(dict(suite=suite, cases=cases))
        base.need(frame_count == population["frames"], "all original native frames independently read")
        base.need(census == sorted(str(p.relative_to(native)) for p in native.rglob("*") if p.is_file()),
                  "complete frozen native file census unchanged")
        checked = inputs.recheck()
        base.need(all(checked[path] == pin for path, pin in initial.items()), "every original native byte and mode unchanged")
        report.update(status="PASS_ALL_CAPTURED_ORIGINAL_RESOURCE7_OWNERS_AND_WIRE_BYTES",
            source_sha256=image.SOURCE, native_sha256=image.IMAGE, original_qualifier_result=population,
            complete_original_files=len(census), complete_original_bytes=sum(r["bytes"] for r in initial.values()),
            complete_owner_files=complete_owners, complete_owner_logical_bytes=owner_bytes,
            complete_snapshots=snapshot_count, rollback_pairs=rollbacks, negative_snapshots=negatives,
            complete_frames=frame_count, suites=suites, checked_inputs=checked,
            all_original_source_predicates_retained=True, all_original_files_and_modes_unchanged=True)
        code = 0
    except BaseException as error:
        report.update(error_type=type(error).__name__, error=str(error), traceback=traceback.format_exc())
        if inputs is not None:
            report["partial_inputs"] = inputs.files
    save(out / "report.json", report)
    print(json.dumps({k: v for k, v in report.items() if not isinstance(v, (dict, list)) and k != "traceback"}, sort_keys=True))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
