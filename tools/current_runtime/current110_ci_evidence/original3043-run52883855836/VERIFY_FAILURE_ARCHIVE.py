"""Read-only full ZIP custody and bounded original3043 wire census.

No native, Torch, archived Python, or shell is executed. The two route failures
remain failures; the census does not grant any numerical admission.
"""
import argparse
import collections
import gzip
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import struct
import time
import zipfile

EXPECTED_SIZE = 273272619
EXPECTED_SHA = "b07b818361429de8c8040aa864119cb7e310f4093f72efa2d7a7096937096271"
ROUTES = ("original3043-canonical", "original3043-matching")

def need(x, message):
    if not x:
        raise AssertionError(message)

def enc(x):
    return (json.dumps(x, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()

def version(path):
    s = path.stat()
    return [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns]

def stream_pin(stream):
    h, n = hashlib.sha256(), 0
    for b in iter(lambda: stream.read(1 << 20), b""):
        h.update(b)
        n += len(b)
    return {"bytes": n, "sha256": h.hexdigest()}

def exact(stream, size, eof_ok=False):
    out = bytearray()
    while len(out) < size:
        b = stream.read(size - len(out))
        if not b:
            if eof_ok and not out:
                return None
            raise ValueError(("incomplete original frame", size, len(out)))
        out.extend(b)
    return bytes(out)

def wire(z, name, response=False):
    frames, records, status = 0, collections.Counter(), collections.Counter()
    magic_counts, body_lengths = collections.Counter(), collections.Counter()
    with z.open(name) as f:
        while True:
            header = exact(f, 16, True)
            if header is None:
                break
            magic, size = struct.unpack("<8sQ", header)
            need(magic == (b"HTOWNS01" if response else b"HTOWNR01"), "original wire magic")
            need(32 <= size <= 1 << 20, "original one MiB extent")
            body = exact(f, size)
            frames += 1
            body_lengths[str(size)] += 1
            magic_counts[body[:8].decode("ascii")] += 1
            if response:
                need(body[:8] == b"HTORSP03", "original response profile")
                _version, n, err = struct.unpack_from("<3Q", body, 8)
                need(_version == 3, "original response version")
                status[str(err)] += 1
                if err:
                    need(n == 0 and size == 32, "atomic refusal no results")
                    continue
                at = 32
                for _ in range(n):
                    need(at + 32 <= size, "complete response record")
                    op, error, value, length = struct.unpack_from("<4Q", body, at)
                    need(error == 0 and at + 32 + length <= size, "response payload extent")
                    records[str(op)] += 1
                    at += 32 + length
                need(at == size, "response exact exhaustion")
            else:
                n = struct.unpack_from("<Q", body, 8)[0]
                need(32 + 64 * n <= size, "all original request records")
                for i in range(n):
                    words = struct.unpack_from("<8Q", body, 32 + i * 64)
                    key = str(words[0])
                    if words[0] == 96:
                        key += ":query=" + str(words[2])
                        if words[2] == 7:
                            key += ":action=" + str(words[3])
                    records[key] += 1
    return {"frames": frames, "records": dict(records), "status": dict(status),
            "body_magics": dict(magic_counts), "body_lengths": dict(body_lengths)}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("archive", type=Path)
    p.add_argument("output", type=Path)
    q = p.parse_args()
    need(q.archive.is_file() and not q.archive.is_symlink(), "exact regular ZIP")
    before = version(q.archive)
    with q.archive.open("rb") as f:
        archive_pin = stream_pin(f)
    need(archive_pin == {"bytes": EXPECTED_SIZE, "sha256": EXPECTED_SHA}, "whole original artifact pin")
    q.output.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    rows, total = [], 0
    with zipfile.ZipFile(q.archive) as z:
        infos = z.infolist()
        names = [i.filename for i in infos]
        need(len(names) == len(set(names)) == 25772, "complete unique ZIP population")
        directories = {name[:-1] for name in names if name.endswith("/")}
        file_names = {name for name in names if not name.endswith("/")}
        for i in infos:
            n = i.filename
            path = PurePosixPath(n)
            need(n and "\\" not in n and "\0" not in n and not path.is_absolute()
                 and all(x not in ("", ".", "..") for x in n.rstrip("/").split("/"))
                 and ":" not in path.parts[0], "safe ZIP member path")
            mode = i.external_attr >> 16
            need(not stat.S_ISLNK(mode) and (not stat.S_IFMT(mode) or stat.S_ISREG(mode) or stat.S_ISDIR(mode)), "regular ZIP member")
            need(not i.flag_bits & 1, "unencrypted original member")
            need(all(str(parent) not in file_names for parent in path.parents if str(parent) != "."), "no file/parent collision")
            with z.open(i) as f:
                identity = stream_pin(f)
            need(identity["bytes"] == i.file_size, "entire member including CRC verified")
            rows.append({"path": n, **identity, "zip_crc32": i.CRC,
                         "compressed_bytes": i.compress_size, "timestamp": list(i.date_time),
                         "external_attr": i.external_attr, "flag_bits": i.flag_bits})
            total += identity["bytes"]
        need(total == 1468285441, "whole expanded ZIP byte population")
        byname = {r["path"]: r for r in rows}
        route_results = {}
        for route in ROUTES:
            prefix = route + "/result/"
            process = json.loads(z.read(prefix + "WORKER_PROCESS.json"))
            report = json.loads(z.read(prefix + "REPORT.json"))
            stdout = z.read(prefix + "worker.stdout")
            stderr = z.read(prefix + "worker.stderr")
            progress = [json.loads(line) for line in stdout.splitlines()]
            need(process["timed_out"] is True and process["exit_code"] == -9, "retain actual timeout failure")
            need(not stderr and len(progress) == 2 and [x["matched"] for x in progress] == [128, 256]
                 and all(x["mismatched"] == 0 for x in progress), "exact two completed batches")
            batches = []
            for b in range(3):
                bp = prefix + "actual/batches/" + str(b).zfill(4) + "/"
                sides = {}
                for side in ("native", "replay"):
                    sp = bp + side + "/"
                    terminal_name = sp + "transport.json"
                    terminal = json.loads(z.read(terminal_name)) if terminal_name in byname else None
                    wr = wire(z, sp + "requests.frames.bin")
                    rr = wire(z, sp + "responses.frames.bin", True)
                    # A timeout can leave a final request without response; do
                    # not reinterpret an incomplete replay as completed.
                    if terminal:
                        need(wr["frames"] == rr["frames"] == terminal["completed_frames"] == terminal["attempted_frames"], "all terminal frame populations")
                        for name in ("requests.frames.bin", "responses.frames.bin", "frames.jsonl"):
                            need(terminal[name] == {k: byname[sp + name][k] for k in ("bytes", "sha256")}, "complete terminal stream pin")
                    side_result = {"terminal": terminal, "request_census": wr, "response_census": rr}
                    if side == "native":
                        owners = json.loads(z.read(sp + "owners/index.json"))
                        side_result["owner_observations"] = len(owners)
                        side_result["owner_byte_total"] = sum(x["length"] for x in owners)
                        side_result["owner_unique_files"] = len(set(x["raw"] for x in owners))
                    else:
                        fn = sp + "full-owner-replay.json"
                        proof = json.loads(z.read(fn)) if fn in byname else None
                        if proof:
                            side_result["owner_replay"] = {k: v for k, v in proof.items() if k != "records"}
                            need(proof["status"] == "PASS" and proof["reads"] == proof["expected_reads"] == len(proof["records"]), "full completed Owner replay")
                        else:
                            side_result["owner_replay"] = None
                    sides[side] = side_result
                if b < 2:
                    for name in ("requests.frames.bin", "responses.frames.bin", "frames.jsonl"):
                        need({k: byname[bp + "native/" + name][k] for k in ("bytes", "sha256")} == {k: byname[bp + "replay/" + name][k] for k in ("bytes", "sha256")}, "completed replay exact three-stream bytes")
                batches.append(sides)
            route_results[route] = {"worker_process": process, "progress": progress,
                "result_report_pin": {k: byname[prefix + "REPORT.json"][k] for k in ("bytes", "sha256")},
                "resources": report.get("resources"), "batches": batches,
                "numerical_qualification": None, "complete3043": False}
    need(version(q.archive) == before, "original ZIP physical version unchanged")
    inventory_raw = b"".join(enc(r) for r in rows)
    packed = gzip.compress(inventory_raw, compresslevel=6, mtime=0)
    need(gzip.decompress(packed) == inventory_raw, "lossless full inventory")
    (q.output / "COMPLETE_MEMBER_INVENTORY.jsonl.gz").write_bytes(packed)
    result = {"schema": "heptatorch.original3043.failure-archive-independent-readback.v1",
        "archive": {"path": str(q.archive), **archive_pin, "physical_version": before},
        "members": len(rows), "expanded_bytes": total, "all_zip_crc_and_sha256": True,
        "inventory": {"bytes": len(inventory_raw), "sha256": hashlib.sha256(inventory_raw).hexdigest(),
                      "gzip_bytes": len(packed), "gzip_sha256": hashlib.sha256(packed).hexdigest()},
        "routes": route_results, "elapsed_seconds": time.monotonic() - start,
        "native_executed_by_auditor": False, "original_full_qualification": None}
    (q.output / "REPORT.json").write_bytes(enc(result))
    print(json.dumps({k: result[k] for k in ("members", "expanded_bytes", "all_zip_crc_and_sha256", "elapsed_seconds")}, sort_keys=True))

if __name__ == "__main__":
    main()
