#!/usr/bin/env python3
"""Read all logical147 raw frames and captured Owners against the immutable actual reference."""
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
import json
import lzma
from pathlib import Path
import struct
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import entry
base, image = entry.base, entry.image


def save(path, value):
    with Path(path).open("xb") as stream:
        stream.write(image.json_bytes(value))


def framed(raw, magic):
    at, rows = 0, []
    while at < len(raw):
        base.need(at + 16 <= len(raw) and raw[at:at + 8] == magic, "complete original raw frame header")
        size = struct.unpack_from("<Q", raw, at + 8)[0]
        base.need(32 <= size <= 1 << 20 and at + 16 + size <= len(raw), "bounded entire original frame")
        rows.append(raw[at + 16:at + 16 + size])
        at += 16 + size
    base.need(at == len(raw), "complete raw framed stream through EOF")
    return rows


def commands(raw):
    base.need(raw[:8] == b"HTORCH03" and len(raw) >= 32, "original tensor request envelope")
    count, size, reserved = struct.unpack_from("<3Q", raw, 8)
    base.need(size == len(raw) and reserved == 0 and 32 + 64 * count <= size, "entire original command table")
    return [struct.unpack_from("<8Q", raw, 32 + 64 * n) for n in range(count)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("admission-config", "qualification-directory", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    base.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
              "isolated unoptimized pure replay")
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    report = dict(schema="heptatorch.exact2662.original-logical147.complete-raw-replay.v1",
        status="FAIL_INCOMPLETE", native_executed=False, Torch_executed=False,
        every_native_frame_has_both_Owner_endpoints=False,
        scope="Every complete original frame; both captured endpoints of every selected logical/control frame; all retained complete Owners")
    inputs = None
    code = 1
    try:
        admission, profile, cases, native, qualifier, observer, final = entry.install(args.admission_config)
        inputs = qualifier.Inputs()
        inputs.bind(Path(__file__).resolve())
        profile.admit_build(profile.build_directory, inputs.bind)
        folder = args.qualification_directory.resolve(strict=True)
        initial = {}
        census = sorted(str(p.relative_to(folder)) for p in folder.rglob("*") if p.is_file())
        for name in census:
            path = folder / name
            inputs.bind(path)
            initial[str(path)] = dict(inputs.rows[str(path)])
        actual = json.loads(inputs.bind(folder / "report.json"))
        build_sha = base.sha(inputs.bind(profile.build_directory / "build.json"))
        population = final.qualify_logical(actual, build_sha, folder, inputs)
        native_report = json.loads(inputs.bind(folder / "native/report.json", actual["native_report_sha256"]))
        reference = json.loads(inputs.bind(folder / "reference.json", actual["reference_sha256"]))
        base.need([row["spec"] for row in reference["rows"]] == list(cases.CASES)
            and len(reference["rows"]) == 147, "all original reference values and ordered literal cases")
        wire = native.load_wire(profile.repository)
        folders = ["case-%03d" % n for n in range(147)] + ["packet-controls", "allocation-118", "allocation-119"]
        base.need({str(p.parent.parent.relative_to(folder / "native")) for p in (folder / "native").glob("*/raw/transport.json")}
            == set(folders), "complete exact150 native child census")
        totals = dict(frames=0, selected_frames=0, owners=0, owner_logical_bytes=0, rollback_pairs=0,
                      literal_reference_cases=0, packet_controls=0, allocation_controls=0)
        summaries = []
        for number, name in enumerate(folders):
            root = folder / "native" / name
            ledger = json.loads(inputs.bind(root / "raw/transport.json"))
            observed = json.loads(inputs.bind(root / "observations.json"))
            requests = framed(inputs.bind(root / "raw/requests.frames.bin"), b"HTOWNR01")
            responses = framed(inputs.bind(root / "raw/responses.frames.bin"), b"HTOWNS01")
            cmd = [commands(raw) for raw in requests]
            parsed = [wire.parse(raw) for raw in responses]
            base.need(len(requests) == len(responses) == len(ledger["rows"]) == ledger["frames"] == observed["frames"]
                and ledger["exit_code"] == observed["exit_code"] == 0 and observed["stdout_EOF"] is True
                and observed["stderr_EOF"] is True and ledger["executable_sha256"] == image.IMAGE
                and ledger["responses_before_stdin_eof"] is True, "whole original raw transport and both EOFs")
            for index, (response, row) in enumerate(zip(responses, ledger["rows"]), 1):
                base.need(row == dict(frame=index, pid=ledger["pid"], response_bytes=len(response), stdin_open=True),
                          "each complete raw response matches its original live-input ledger row")
            selected = [n for n, rows in enumerate(cmd) if any(row[0] in cases.OPERATIONS.values() for row in rows)]
            journal = observed["journal"]
            base.need(len(selected) == len(journal), "every selected logical/control frame has both captured endpoints")
            declared = {row[key] for row in journal for key in ("owner_before_sha256", "owner_after_sha256")}
            base.need(declared == {p.name[:-9] for p in root.glob("*.owner.xz")}, "all and only captured original Owners")
            owner_identities = {}

            def owner(digest):
                compressed = inputs.bind(root / (digest + ".owner.xz"))
                decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
                raw = decoder.decompress(compressed)
                base.need(decoder.eof and not decoder.unused_data and base.sha(raw) == digest,
                          "entire original Owner XZ stream, SHA and EOF")
                return raw

            for digest in sorted(declared):
                raw = owner(digest)
                snapshot = observer.decode_owner(raw, 0)
                observer.verify_snapshot(snapshot)
                owner_identities[digest] = dict(bytes=len(raw), sha256=digest)
                totals["owners"] += 1
                totals["owner_logical_bytes"] += len(raw)
            for at, row in zip(selected, journal):
                base.need(row["request_sha256"] == base.sha(requests[at])
                    and row["response_sha256"] == base.sha(responses[at]) and row["status"] == parsed[at][0],
                    "complete selected request/response/journal identity")
                before, after = owner(row["owner_before_sha256"]), owner(row["owner_after_sha256"])
                if row["status"]:
                    base.need(row["complete_owner_rollback"] is True and before == after and parsed[at][1] == [],
                              "complete original failed-frame rollback and empty records")
                    totals["rollback_pairs"] += 1
            groups = []
            for at, rows in enumerate(cmd):
                if len(rows) == 1 and rows[0][0] == 13:
                    token = rows[0][1]
                    base.need(at + 2 < len(cmd) and len(cmd[at + 1]) == len(cmd[at + 2]) == 1
                        and cmd[at + 1][0][:3] == (96, token, 0) and cmd[at + 2][0][:3] == (98, token, 0),
                        "complete actual metadata/dtype/raw-value response group")
                    base.need(all(parsed[k][0] == 0 and len(parsed[k][1]) == 1 for k in (at, at + 1, at + 2)),
                              "all actual tensor readback responses")
                    groups.append((at, token))

            def tensor(group, captured_owner):
                at, token = group
                meta = wire.meta(parsed[at][1][0])
                dtype, width, incarnation, leaf = struct.unpack("<4Q", parsed[at + 1][1][0]["payload"])
                data = parsed[at + 2][1][0]["payload"]
                node = native.node(captured_owner, token)
                base.need(len(data) == meta["numel"] * width and cmd[at + 2][0][3] == meta["numel"]
                    and node[72] == dtype and node[40] == incarnation and node[28] == meta["version_id"]
                    and node[27] == meta["storage_id"], "complete raw tensor replies and captured84Q descriptor identity")
                value = dict(dtype={0:"torch.float32", 1:"torch.bool", 2:"torch.int64", 3:"torch.float64"}[dtype],
                    shape=meta["shape"][:meta["rank"]], strides=meta["strides"][:meta["rank"]],
                    numel=meta["numel"], element_size=width, storage_bytes=meta["storage_bytes"],
                    storage_offset=meta["storage_offset"] // width, version=meta["version"],
                    requires_grad=bool(meta["requires_grad"]), is_leaf=bool(leaf), is_view=bool(node[51]),
                    grad_fn=None if node[5] == 0 else "NATIVE_HISTORY_PRESENT", logical_bytes_hex=data.hex())
                return value, node

            if number < 147:
                row = reference["rows"][number]
                saved = json.loads(inputs.bind(root / "report.json"))
                base.need(saved == native_report["rows"][number] and saved["status"] == "PASS"
                    and saved["name"] == row["spec"]["name"] and len(journal) == 1
                    and journal[0]["label"] == "logical-reduction", "complete ordered original native case receipt")
                at = selected[0]
                source_token = cmd[at][0][1]
                command = native.Native.command(types.SimpleNamespace(wire=wire), row["spec"], source_token)
                base.need(wire.packet([command]) == requests[at], "unchanged original command and complete original input recipe")
                expected_status = native.expected_status(row)
                base.need(parsed[at][0] == expected_status == saved["reference_error_status"]
                    and saved["accepted"] == (expected_status == 0), "unchanged actual-reference error mapping")
                before_owner = owner(journal[0]["owner_before_sha256"])
                after_owner = owner(journal[0]["owner_after_sha256"])
                base.need(native.node(before_owner, source_token) == native.node(after_owner, source_token),
                          "all84 original input descriptor words unchanged across the actual logical frame")
                base.need(len(groups) == (4 if expected_status == 0 else 2)
                    and groups[0][1] == groups[1][1] == source_token
                    and groups[0][0] < at < groups[1][0], "all original input and output readback groups in order")
                before_value, source_node = tensor(groups[0], before_owner)
                after_value, unused = tensor(groups[1], after_owner)
                base.need({k:v for k,v in before_value.items() if k != "grad_fn"}
                    == {k:v for k,v in row["input"].items() if k != "grad_fn"}
                    and after_value == before_value, "all original literal input fields and complete unchanged readback")
                if expected_status == 0:
                    records = parsed[at][1]
                    base.need(len(records) == 1 and groups[2][1] == groups[3][1] == records[0]["value"],
                              "one actual output and both complete output readbacks")
                    actual_value, result_node = tensor(groups[2], after_owner)
                    retained_value, unused = tensor(groups[3], after_owner)
                    base.need(actual_value == row["result"] and retained_value == actual_value,
                              "complete literal actual-Torch result and retained actual response values")
                    base.need(records[0]["value"] != source_token and result_node[27] != source_node[27]
                        and result_node[28] != source_node[28], "original fresh Tensor/Storage/Version identities")
                    no_edges = (32,40,48,56,72,80,88,176,184,280,288,296,312,360,384,392,400,408,584,592,600,608,616,624,640,648,656,664)
                    base.need([result_node[o // 8] for o in no_edges] == [0] * len(no_edges),
                              "original output has no gradient, Saved, view or input edges")
                    releases = [(n, rec[1]) for n, rows in enumerate(cmd) for rec in rows if rec[0] == 41]
                    snapshot = observer.decode_owner(before_owner, 0)
                    original_tokens = {node[24] for node in snapshot["nodes"].values() if node[25]}
                    base.need(len(releases) == len(original_tokens) + 1
                        and {token for n, token in releases[:-1]} == original_tokens
                        and all(groups[2][0] < n < groups[3][0] for n, token in releases[:-1])
                        and releases[-1][1] == records[0]["value"] and releases[-1][0] > groups[3][0],
                        "retained result is actually queried after every original input-release frame")
                rng = [parsed[n][1][0]["payload"] for n, rows in enumerate(cmd) if len(rows) == 1 and rows[0][0] == 63]
                base.need(len(rng) == 2 and len(rng[0]) == 5056 and rng[0] == rng[1], "complete original RNG response unchanged")
                totals["literal_reference_cases"] += 1
            elif name == "packet-controls":
                base.need(len(journal) == 18 and [row["label"] for row in journal] == native_report["packet_controls"]["names"],
                          "all18 original packet controls in order")
                base.need([row["status"] for row in journal] == [7,7,7,7,7,1,2,7] * 2 + [1,1],
                          "unchanged original reserved, dtype, keepdim, axes, handle and atomicity refusals")
                totals["packet_controls"] = 18
            else:
                original_control = native_report["allocation_controls"][number - 148]
                attempts = journal[:-1]
                base.need(original_control["status"] == "PASS" and original_control["full_owner_rollback"] is True
                    and original_control["same_request_after_restore"] is True and 1 <= len(attempts) <= 32
                    and [row["status"] for row in attempts] == [row["status"] for row in original_control["attempts"]]
                    and [row["status"] for row in attempts] == [0] * (len(attempts) - 1) + [3]
                    and journal[-1]["label"] == "identical-request-after-limit-restore" and journal[-1]["status"] == 0
                    and requests[selected[-2]] == requests[selected[-1]], "both real original OOM failures and identical-request retries")
                base.need(len(groups) == 1 and parsed[selected[-1]][1][0]["value"] == groups[0][1],
                          "complete restored-allocation result readback")
                value, unused = tensor(groups[0], owner(journal[-1]["owner_after_sha256"]))
                base.need(value["shape"] == [262144] and value["logical_bytes_hex"] == "00" * 262144,
                          "complete original allocation-retry literal output")
                rng = [parsed[n][1][0]["payload"] for n, rows in enumerate(cmd) if len(rows) == 1 and rows[0][0] == 63]
                base.need(len(rng) == 3 and len(rng[0]) == 5056 and rng[0] == rng[1] == rng[2],
                          "whole original RNG response across failure and retry")
                totals["allocation_controls"] += 1
            totals["frames"] += len(requests)
            totals["selected_frames"] += len(selected)
            summaries.append(dict(folder=name, frames=len(requests), selected_frames=len(selected), owners=owner_identities))
        base.need(totals["frames"] == population["frames"] and totals["literal_reference_cases"] == 147
            and totals["packet_controls"] == 18 and totals["allocation_controls"] == 2, "entire original147/18/2 finite population")
        base.need(census == sorted(str(p.relative_to(folder)) for p in folder.rglob("*") if p.is_file()), "complete captured-file census unchanged")
        inputs.recheck()
        base.need(all(inputs.rows[path] == pin for path, pin in initial.items()), "all captured raw bytes and modes unchanged")
        report.update(status="PASS_COMPLETE_LOGICAL147_REFERENCE_RAW_FRAMES_AND_CAPTURED_OWNERS",
            source_sha256=image.SOURCE, native_sha256=image.IMAGE, original_qualifier_result=population,
            totals=totals, sessions=summaries, complete_original_files=len(census),
            complete_original_bytes=sum(row["bytes"] for row in initial.values()), checked_inputs=inputs.rows,
            all_original_files_and_modes_unchanged=True,
            retained_descriptor_source="Operation-end captured Owner; retained values and metadata come from their later actual response frames")
        code = 0
    except BaseException as error:
        report.update(error_type=type(error).__name__, error=str(error), traceback=traceback.format_exc())
        if inputs is not None:
            report["partial_inputs"] = inputs.rows
    save(out / "report.json", report)
    print(json.dumps({k:v for k,v in report.items() if k not in {"checked_inputs", "partial_inputs", "sessions", "traceback"}}, sort_keys=True))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
