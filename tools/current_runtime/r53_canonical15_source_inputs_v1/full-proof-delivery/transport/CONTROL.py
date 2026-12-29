import base64, hashlib, json, math, os, resource, stat, subprocess, sys, time, zlib
from pathlib import Path

def need(ok, message):
    if not ok:
        raise ValueError(message)

def strict(raw):
    def pairs(values):
        result = {}
        for key, value in values:
            need(key not in result, "duplicate JSON key " + key)
            result[key] = value
        return result
    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs)

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=True) + "\n").encode("utf-8")

def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def read_exact(row):
    path = Path(row["path"])
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "single regular file")
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(fd, "rb") as stream:
        opened = os.fstat(stream.fileno())
        raw = stream.read(row["bytes"] + 1)
        after = os.fstat(stream.fileno())
    need((before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns) ==
         (opened.st_dev,opened.st_ino,opened.st_size,opened.st_mtime_ns) ==
         (after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns), "stable whole file")
    need(identity(raw) == {"bytes":row["bytes"], "sha256":row["sha256"]}, "whole identity " + str(path))
    return raw

def put(path, raw):
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    row = {"path":str(path), **identity(raw)}
    need(read_exact(row) == raw, "create-only complete readback")
    return row

def decode_identity(raw, expected):
    decoder = zlib.decompressobj()
    digest = hashlib.sha256()
    size = 0
    for offset in range(0, len(raw), 65536):
        data = raw[offset:offset+65536]
        while data:
            block = decoder.decompress(data, 1048576)
            data = decoder.unconsumed_tail
            size += len(block)
            need(size <= expected["bytes"], "decoded size bound")
            digest.update(block)
    need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,
         "complete exact single zlib stream")
    result = {"bytes":size, "sha256":digest.hexdigest()}
    need(result == expected, "complete decoded identity")
    return result

def main():
    wall, cpu = time.monotonic(), time.process_time()
    request_raw = sys.stdin.buffer.read(1048576)
    q = strict(request_raw)
    need(set(q) == {"schema","controller","source_report","proofs","output","resource","part_bytes"}, "request shape")
    need(q["schema"] == "r53.canonical15.exact-proof-transport-request.v1", "request schema")
    need(q["resource"] == {"cpu_seconds":30,"timeout_seconds":120,"memory_max_bytes":536870912}, "transport resource")
    resource.setrlimit(resource.RLIMIT_CPU, (30,30))
    need(q["part_bytes"] == 1048576, "fixed exact compressed part size")
    controller_raw = read_exact(q["controller"])
    need(Path(q["controller"]["path"]).resolve() == Path(__file__).resolve(), "actual controller")
    out = Path(q["output"])
    need(out.is_absolute() and not out.exists(), "new isolated output")
    out.mkdir(mode=0o700)
    incoming = out / "incoming"
    incoming.mkdir(mode=0o700)
    originals = out / "original-compressed"
    originals.mkdir(mode=0o700)
    parts = out / "exact-base64-parts"
    parts.mkdir(mode=0o700)
    request_row = put(out/"REQUEST.actual.json", request_raw)
    controller_row = put(out/"CONTROLLER.actual.py", controller_raw)
    source_rows = [q["source_report"]] + [q["proofs"][name]["compressed"] for name in sorted(q["proofs"])]
    need(len(source_rows) == 9 and len({Path(r["path"]).name for r in source_rows}) == 9, "all eight proofs plus report")
    for row in source_rows:
        need(set(row) == {"path","bytes","sha256"} and row["path"].startswith("/home/qian-qi/HeptaTorch-work/r53-canonical-source-adapter-v1/proposal-v1/"), "fixed original proof root")
    args = ["/usr/bin/scp","-q","-B","-oBatchMode=yes","-oStrictHostKeyChecking=yes"]
    args += ["desktop-ts:" + row["path"] for row in source_rows]
    args += [str(incoming) + "/"]
    transfer_start = time.monotonic()
    copied = subprocess.run(args, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60, check=False)
    transfer = {"args":args,"returncode":copied.returncode,"elapsed_seconds":time.monotonic()-transfer_start,
                "stdout":put(out/"SCP.stdout",copied.stdout),"stderr":put(out/"SCP.stderr",copied.stderr)}
    put(out/"SCP_RESULT.json",encode(transfer))
    need(copied.returncode == 0 and not copied.stdout and not copied.stderr, "strict SCP terminal")
    need(sorted(p.name for p in incoming.iterdir()) == sorted(Path(r["path"]).name for r in source_rows), "exact incoming set")
    copied_rows = {}
    for row in source_rows:
        local = {"path":str(incoming/Path(row["path"]).name),"bytes":row["bytes"],"sha256":row["sha256"]}
        raw = read_exact(local)
        final = originals/Path(row["path"]).name
        need(not final.exists(), "absent final raw copy")
        os.rename(local["path"], final)
        copied_rows[row["path"]] = {"path":str(final),"bytes":row["bytes"],"sha256":row["sha256"]}
        need(read_exact(copied_rows[row["path"]]) == raw, "identical SCP copy")
    report_raw = read_exact(copied_rows[q["source_report"]["path"]])
    report = strict(report_raw)
    actual = {name:value for name,value in report["proofs"].items() if "compressed" in value}
    need(actual == q["proofs"] and len(actual) == 8, "all actual proof rows")
    entries = {}
    for name, proof in sorted(actual.items()):
        raw = read_exact(copied_rows[proof["compressed"]["path"]])
        decoded = decode_identity(raw, proof["decoded"])
        count = math.ceil(len(raw)/q["part_bytes"])
        rows = []
        for i in range(count):
            offset = i*q["part_bytes"]
            piece = raw[offset:offset+q["part_bytes"]]
            envelope = {"schema":"r53.canonical15.exact-zlib-base64-part.v1",
                        "source_compressed":proof["compressed"],"source_decoded":decoded,
                        "index":i,"part_count":count,"offset":offset,
                        "part":identity(piece),"encoding":"base64",
                        "data_base64":base64.b64encode(piece).decode("ascii")}
            envelope_raw = encode(envelope)
            row = put(parts/(name+".part%04d.json"%i),envelope_raw)
            check = strict(read_exact(row))
            need(base64.b64decode(check["data_base64"],validate=True) == piece, "whole exact part")
            rows.append({"envelope":row,"index":i,"offset":offset,"part":identity(piece)})
        need(sum(r["part"]["bytes"] for r in rows) == proof["compressed"]["bytes"], "complete compressed coverage")
        entries[name] = {"source_compressed":proof["compressed"],"source_decoded":decoded,
                         "actual_copy":copied_rows[proof["compressed"]["path"]],
                         "exact_compressed_bytes_preserved":True,"complete_decoded_identity_checked":True,
                         "parts":rows}
    need(not list(incoming.iterdir()), "all incoming copied without leftover")
    result = {"schema":"r53.canonical15.exact-proof-transport-result.v1",
              "status":"PASS_ALL_EIGHT_EXACT_COMPRESSED_PROOFS_AND_COMPLETE_DECODED_IDENTITIES",
              "request":request_row,"controller":controller_row,"source_report":q["source_report"],
              "actual_report_copy":copied_rows[q["source_report"]["path"]],"proofs":entries,
              "compressed_bytes":sum(p["compressed"]["bytes"] for p in actual.values()),
              "decoded_bytes":sum(p["decoded"]["bytes"] for p in actual.values()),
              "envelope_count":sum(len(p["parts"]) for p in entries.values()),
              "transfer":transfer,"resource":q["resource"],
              "elapsed_seconds":time.monotonic()-wall,"cpu_seconds":time.process_time()-cpu,
              "maximum_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
              "source_model_executed":False,"compiler_executed":False,"native_executed":False,
              "full_SOURCE_admission":None,"native3043_qualification":None,"full_PyTorch_qualification":None}
    result_row = put(out/"REPORT.json",encode(result))
    print(json.dumps({"status":result["status"],"report":result_row,"compressed_bytes":result["compressed_bytes"],
                      "decoded_bytes":result["decoded_bytes"],"envelope_count":result["envelope_count"]},sort_keys=True),flush=True)

if __name__ == "__main__":
    main()
