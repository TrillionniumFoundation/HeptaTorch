"""Fetch the ten exact original wheels once; retain every failed partial."""
import concurrent.futures, hashlib, json, os, signal, stat, sys, time, traceback, urllib.request, zipfile
from pathlib import Path

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def save(path, value):
    raw = (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()
    with Path(path).open("xb") as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())

def identity(path):
    p = Path(path)
    a = p.lstat()
    need(stat.S_ISREG(a.st_mode) and not p.is_symlink(), "regular immutable input")
    sha = hashlib.sha256()
    git = hashlib.sha1(b"blob " + str(a.st_size).encode() + b"\0")
    with p.open("rb") as f:
        while b := f.read(1 << 20):
            sha.update(b)
            git.update(b)
    z = p.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(tuple(getattr(a, k) for k in fields) == tuple(getattr(z, k) for k in fields), "input changed while fully hashing")
    return dict(bytes=z.st_size, sha256=sha.hexdigest(), git_blob_sha=git.hexdigest(),
                physical_decimal_strings=[str(getattr(z, k)) for k in fields])

def deadline(signum, frame):
    raise TimeoutError("original 180-second worker deadline")

def main():
    request_path = Path(sys.argv[1])
    req = json.loads(request_path.read_bytes())
    signal.signal(signal.SIGALRM, deadline)
    signal.alarm(req["limits"]["worker_wall_seconds"])
    lock_path = Path(req["archive_lock"])
    lock = json.loads(lock_path.read_bytes())
    need(identity(lock_path)["sha256"] == req["archive_lock_sha256"], "complete archive lock")
    need(sys.version == lock["python"]["version"], "original Python build")
    py = identity(Path(sys.executable).resolve())
    need((py["bytes"], py["sha256"]) == (lock["python"]["bytes"], lock["python"]["sha256"]), "original interpreter contents")
    out = Path(req["output"])
    out.mkdir(parents=True, exist_ok=False)
    (out / "archives").mkdir()
    (out / "records").mkdir()
    started = time.monotonic()
    def one(spec):
        name = spec["filename"]
        need(Path(name).name == name and name.endswith(".whl"), "canonical wheel basename")
        dest = out / "archives" / name
        rec = {"archive": spec, "request": {"method": "GET", "url": spec["url"],
               "headers": {"Accept-Encoding": "identity", "User-Agent": "HeptaTorch-exact-original10-restore/1"}},
               "attempts": 1, "automatic_retry": False}
        save(out / "records" / (spec["name"] + ".REQUEST.json"), rec["request"])
        try:
            sha = hashlib.sha256()
            size = 0
            with urllib.request.urlopen(urllib.request.Request(spec["url"], headers=rec["request"]["headers"]), timeout=30) as response:
                rec["response"] = {"status": response.status, "final_url": response.geturl(),
                                   "content_length": response.headers.get("Content-Length"),
                                   "etag": response.headers.get("ETag"),
                                   "content_encoding": response.headers.get("Content-Encoding", "identity")}
                need(response.status == 200 and response.geturl() == spec["url"], "exact original official URL and full response")
                need(rec["response"]["content_encoding"].lower() == "identity", "unencoded wheel bytes")
                need(int(rec["response"]["content_length"]) == spec["bytes"], "complete original wheel length")
                if "expected_etag" in spec:
                    need(rec["response"]["etag"] == spec["expected_etag"], "original Torch wheel ETag")
                with dest.open("xb") as f:
                    while b := response.read(1 << 20):
                        size += len(b)
                        need(size <= spec["bytes"], "no oversized body")
                        sha.update(b)
                        f.write(b)
                    f.flush()
                    os.fsync(f.fileno())
            need(size == spec["bytes"] and sha.hexdigest() == spec["sha256"], "whole original archive SHA256 and length")
            pin = identity(dest)
            need((pin["bytes"], pin["sha256"]) == (spec["bytes"], spec["sha256"]), "whole downloaded archive reread")
            members = []
            with zipfile.ZipFile(dest) as z:
                infos = z.infolist()
                need(len({i.filename for i in infos}) == len(infos), "unique complete ZIP census")
                if "expected_zip_members" in spec:
                    need(len(infos) == spec["expected_zip_members"], "original Torch ZIP population")
                for i in infos:
                    need(not (i.flag_bits & 1), "no encrypted member")
                    if i.is_dir():
                        members.append({"path": i.filename, "directory": True})
                        continue
                    h = hashlib.sha256()
                    n = 0
                    with z.open(i) as f:
                        while b := f.read(1 << 20):
                            n += len(b)
                            h.update(b)
                    need(n == i.file_size, "complete member read and CRC")
                    members.append({"path": i.filename, "bytes": n, "sha256": h.hexdigest(), "CRC": i.CRC,
                                    "mode": (i.external_attr >> 16) & 0o777})
            need(identity(dest) == pin, "archive stable after every ZIP member")
            save(out / "records" / (spec["name"] + ".ZIP_MEMBERS.json"), members)
            rec.update(status="PASS_EXACT_ORIGINAL_ARCHIVE_AND_ALL_ZIP_MEMBERS", identity=pin, zip_members=len(members))
        except BaseException as e:
            rec.update(status="FAIL_PRESERVED", error_type=type(e).__name__, error=str(e), traceback=traceback.format_exc(),
                       partial=identity(dest) if dest.is_file() else None)
        save(out / "records" / (spec["name"] + ".RESULT.json"), rec)
        print(json.dumps({"archive": spec["name"], "status": rec["status"]}), flush=True)
        return rec
    rows = []
    for spec in lock["archives"]:
        prior = req.get("reuse_archives", {}).get(spec["name"])
        if prior is None:
            rows.append(one(spec))
            continue
        original = json.loads(Path(prior["result_path"]).read_bytes())
        need(original["status"] == "PASS_EXACT_ORIGINAL_ARCHIVE_AND_ALL_ZIP_MEMBERS", "previous per-archive full completion")
        need(original["archive"] == spec, "same entire frozen archive specification")
        pin = identity(prior["archive_path"])
        need(pin == original["identity"], "entire successful archive physical identity unchanged")
        need((pin["bytes"], pin["sha256"]) == (spec["bytes"], spec["sha256"]), "whole original archive identity")
        members = json.loads(Path(prior["members_path"]).read_bytes())
        need(len(members) == original["zip_members"], "all original ZIP member records")
        rec = dict(status="PASS_EXACT_ORIGINAL_ARCHIVE_AND_ALL_ZIP_MEMBERS", archive=spec, identity=pin,
                   zip_members=len(members), origin="READ_ONLY_PRIOR_COMPLETE_ARCHIVE",
                   new_HTTP_requests=0, original_result=str(prior["result_path"]),
                   whole_previous_stage_status="FAIL", previous_stage_failure_preserved=True)
        save(out / "records" / (spec["name"] + ".RESULT.json"), rec)
        rows.append(rec)
        print(json.dumps({"archive": spec["name"], "status": rec["status"], "reused": True}), flush=True)
    success = all(r["status"] == "PASS_EXACT_ORIGINAL_ARCHIVE_AND_ALL_ZIP_MEMBERS" for r in rows)
    report = dict(schema="heptatorch.original10.download-and-zip-audit.v1",
                  status="PASS_ALL10_ORIGINAL_ARCHIVES_FULL_ZIP" if success else "FAIL_ARCHIVE_DOWNLOAD_PRESERVED",
                  archives=rows, elapsed_wall_seconds=time.monotonic()-started, python=py,
                  limits=req["limits"], original_resolution=lock["original_resolution"],
                  original_archive_audit=lock["original_archive_audit"],
                  torch_imported=False, numerical_reference_executed=False, installation_executed=False)
    save(out / "REPORT.json", report)
    signal.alarm(0)
    print(json.dumps({"status": report["status"], "passed": sum(r["status"].startswith("PASS") for r in rows),
                      "attempted": len(rows)}), flush=True)
    return 0 if success else 1

if __name__ == "__main__":
    raise SystemExit(main())
