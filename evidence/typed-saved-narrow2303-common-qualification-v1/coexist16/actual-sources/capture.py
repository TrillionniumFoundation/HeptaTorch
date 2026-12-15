"""Exact own-child transport/whole-Owner journal and a nonexecuting replay."""
import gzip, hashlib, json, stat, struct
from pathlib import Path

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def dump(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    with Path(path).open("xb") as f:
        f.write(raw)

def read_regular(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, ("regular single-link input", str(path)))
    raw = path.read_bytes()
    signature = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mode, s.st_mtime_ns, s.st_ctime_ns, s.st_nlink)
    need(signature(before) == signature(path.lstat()) and len(raw) == before.st_size, "stable whole input")
    return raw

class CaptureSession:
    def __init__(self, original, binary, directory):
        self.directory = Path(directory)
        self.inner = original(binary, directory=self.directory)
        self.cas = self.directory / "whole-owner"
        self.cas.mkdir()
        self.journal = (self.directory / "owner-journal.jsonl").open("xb")
        self.owner_reads = 0
        self.finished = False

    def __getattr__(self, name):
        return getattr(self.inner, name)

    def owner(self, read_bytes=True):
        need(read_bytes, "every Owner observation contains all bytes")
        result = self.inner.owner(read_bytes=True)
        need(result["live"] == 1 and result["length"] == len(result["bytes"]), "complete live own-child Owner")
        digest = sha(result["bytes"])
        target = self.cas / (digest + ".bin.gz")
        if not target.exists():
            with target.open("xb") as f:
                f.write(gzip.compress(result["bytes"], compresslevel=1, mtime=0))
        self.owner_reads += 1
        row = dict(index=self.owner_reads, frame=self.frames, pointer=result["pointer"], length=result["length"],
                   live=result["live"], sha256=digest, file="whole-owner/" + target.name)
        self.journal.write((json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n").encode())
        self.journal.flush()
        return result

    def finish(self, expected=0):
        need(not self.finished, "one actual child completion")
        try:
            self.inner.finish(expected)
        finally:
            self.journal.close()
        self.finished = True

class ReplaySession:
    """Consumes only original byte streams; it never starts an executable."""
    def __init__(self, directory, binary_sha256):
        self.directory = Path(directory).resolve(strict=True)
        report = json.loads(read_regular(self.directory / "transport.json"))
        need(report["exit_code"] == 0 and report["responses_before_stdin_eof"] is True
             and report["executable_sha256"] == binary_sha256, "actual original successful transport")
        self.pid = report["pid"]
        self.total_frames = report["frames"]
        self.frames = 0
        self.exit_code = None
        self.owner_reads = 0
        self.finished = False
        self.requests = self.split(read_regular(self.directory / "requests.frames.bin"), b"HTOWNR01")
        self.responses = self.split(read_regular(self.directory / "responses.frames.bin"), b"HTOWNS01")
        need(len(self.requests) == len(self.responses) == self.total_frames
             and len(report["rows"]) == self.total_frames, "all original framed streams")
        for i, (raw, row) in enumerate(zip(self.responses, report["rows"]), 1):
            need(row == dict(frame=i, pid=self.pid, response_bytes=len(raw), stdin_open=True),
                 "all original physical transport row fields")
        self.journal = [json.loads(line) for line in read_regular(self.directory / "owner-journal.jsonl").splitlines()]
        self.cache = {}
        files = set()
        for i, row in enumerate(self.journal, 1):
            need(set(row) == {"index", "frame", "pointer", "length", "live", "sha256", "file"}
                 and row["index"] == i and 0 <= row["frame"] <= self.total_frames
                 and row["live"] == 1 and 0 <= row["length"] <= 64 << 20
                 and ((row["pointer"] == 0) == (row["length"] == 0)), "complete exact Owner receipt")
            need(row["file"] == "whole-owner/" + row["sha256"] + ".bin.gz", "exact content-addressed Owner path")
            files.add(row["file"])
            if row["sha256"] not in self.cache:
                raw = gzip.decompress(read_regular(self.directory / row["file"]))
                need(len(raw) == row["length"] and sha(raw) == row["sha256"], "whole original Owner CAS")
                self.cache[row["sha256"]] = raw
            need(len(self.cache[row["sha256"]]) == row["length"], "all repeated Owner sizes")
        actual = set()
        for path in self.directory.rglob("*"):
            mode = path.lstat().st_mode
            if stat.S_ISDIR(mode):
                continue
            read_regular(path)
            actual.add(path.relative_to(self.directory).as_posix())
        need(actual == files | {"transport.json", "requests.frames.bin", "responses.frames.bin", "owner-journal.jsonl"},
             "complete original transport directory census")

    @staticmethod
    def split(raw, magic):
        result = []
        at = 0
        while at < len(raw):
            need(at + 16 <= len(raw) and raw[at:at+8] == magic, "complete frame header")
            size = struct.unpack_from("<Q", raw, at+8)[0]
            at += 16
            need(32 <= size <= 1 << 20 and at + size <= len(raw), "bounded whole frame")
            result.append(raw[at:at+size])
            at += size
        need(at == len(raw), "framed stream EOF")
        return result

    def exchange(self, request):
        need(not self.finished and self.frames < self.total_frames, "declared original frame remains")
        need(bytes(request) == self.requests[self.frames], "complete regenerated original packet equality")
        response = self.responses[self.frames]
        self.frames += 1
        return response

    def owner(self, read_bytes=True):
        need(read_bytes and not self.finished and self.owner_reads < len(self.journal), "declared original whole Owner remains")
        row = self.journal[self.owner_reads]
        need(row["frame"] == self.frames, "Owner observation exact frame position")
        self.owner_reads += 1
        return dict(pointer=row["pointer"], length=row["length"], live=row["live"], bytes=self.cache[row["sha256"]])

    def poll(self):
        return self.exit_code

    def finish(self, expected=0):
        need(not self.finished and expected == 0 and self.frames == self.total_frames
             and self.owner_reads == len(self.journal), "all original frames and Owner observations exhausted")
        self.exit_code = 0
        self.finished = True
