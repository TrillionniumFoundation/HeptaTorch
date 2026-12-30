"""Create a bounded exact-input installer with a whole original inverse."""
import ast
import base64
import hashlib
import json
import lzma
from pathlib import Path

BASE = Path(__file__).resolve().parent
REPO = BASE / "repository"
HERE = REPO / "tests/r54_smallint_classify_v1"
OUT = BASE / "installation"
H = "/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1"
ROOT = H + "/r54-smallint-classify-comparison-controls-v1"


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def git(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def main():
    OUT.mkdir(exist_ok=True)
    manifest_path = HERE / "COMPLETE_SOURCE_INPUTS.json"
    manifest = json.loads(manifest_path.read_bytes())
    files = {}
    for name, identity in manifest["files"].items():
        raw = (REPO / name).read_bytes()
        assert pin(raw) == identity
        files["repository/" + name] = raw
    files["repository/tests/r54_smallint_classify_v1/COMPLETE_SOURCE_INPUTS.json"] = manifest_path.read_bytes()
    for name, local in [("NATIVE_REQUEST.unbound.json", "NATIVE_REQUEST.unbound.json"),
                        ("REFERENCE_REQUESTS.unbound.json", "REFERENCE_REQUESTS.unbound.json"),
                        ("SOURCE_PREPARATION_REPORT.json", "STATIC_PREPARATION_REPORT.json")]:
        files[name] = (BASE / local).read_bytes()
    rows = [{"name": name, "path": ROOT + "/" + name, **pin(raw), "git_blob": git(raw),
             "whole_utf8": raw.decode("utf-8")} for name, raw in sorted(files.items())]
    bundle = {"schema": "r54.smallint-classify.comparison-source-bundle.v1", "root": ROOT, "files": rows}
    bundle_raw = enc(bundle)
    compressed = lzma.compress(bundle_raw, format=lzma.FORMAT_XZ, preset=6)
    d = lzma.LZMADecompressor(format=lzma.FORMAT_XZ, memlimit=64 << 20)
    assert d.decompress(compressed, max_length=len(bundle_raw) + 1) == bundle_raw and d.eof and not d.unused_data
    transport_raw = enc({"schema": "r54.smallint-classify.comparison-source-transport.v1", "encoding": "xz+base64",
                         "data_base64": base64.b64encode(compressed).decode()})
    fixed = {"root": ROOT, "transport": pin(transport_raw), "compressed": pin(compressed),
             "manifest": pin(bundle_raw),
             "files": {name: {**pin(raw), "git_blob": git(raw)} for name, raw in sorted(files.items())}}
    old = (BASE.parent / "smallint-supervised65-v1/prepared/INSTALL.py").read_bytes()
    assert pin(old) == {"bytes": 6579, "sha256": "8fe7fd8f3e6cb59ef6a895faf15b105b527fffc8307a2e5cf564e87e69aac3ec"}
    current = old
    edits = []

    def edit(before, after):
        nonlocal current
        before, after = before.encode(), after.encode()
        assert current.count(before) == 1
        at = current.index(before); previous = current
        current = current[:at] + after + current[at + len(before):]
        assert current[:at] + before + current[at + len(after):] == previous
        edits.append({"offset": at, "before_utf8": before.decode(), "after_utf8": after.decode(),
                      "whole_before": pin(previous), "whole_after": pin(current)})

    edit('"""Install exactly eight frozen smallint original65 controls and parse complete syntax."""',
         '"""Install the complete frozen classification comparison sources; syntax only."""')
    edit("import ast,hashlib,json,os,resource,signal,stat,sys", "import ast,base64,hashlib,json,lzma,os,resource,signal,stat,sys")
    fixed_line = next(line for line in current.decode().splitlines() if line.startswith("FIXED="))
    edit(fixed_line, "FIXED=json.loads(" + repr(json.dumps(fixed, sort_keys=True, separators=(",", ":"))) + ")")
    edit(' need(str(PurePosixPath(name))==name and "/"not in name and name not in(".",".."),"fixed filename")\n p=ordinary(root/name)\n',
         ' pth=PurePosixPath(name);need(str(pth)==name and not pth.is_absolute()and all(x not in(".","..")for x in pth.parts),"fixed canonical relative filename")\n p=ordinary(root/name);p.parent.mkdir(mode=0o700,parents=True,exist_ok=True)\n')
    old_tail = current.decode()[current.decode().index("resource.setrlimit"):]
    edit(old_tail, (BASE / "installer_body.py").read_text())
    reverse = current
    for e in reversed(edits):
        a, b, at = e["before_utf8"].encode(), e["after_utf8"].encode(), e["offset"]
        assert pin(reverse) == e["whole_after"] and reverse[at:at + len(b)] == b
        reverse = reverse[:at] + a + reverse[at + len(b):]
        assert pin(reverse) == e["whole_before"]
    assert reverse == old
    ast.parse(current); compile(current, "INSTALL.py", "exec")
    inverse = {"schema": "r54.smallint-classify.comparison-installer.whole-inverse.v1",
        "before": {**pin(old), "git_blob": git(old), "whole_utf8": old.decode()},
        "after": {**pin(current), "whole_utf8": current.decode()}, "edits": edits,
        "original_resources": {"cpu_seconds": 15, "alarm_seconds": 30,
                               "outer_timeout_seconds": 35, "memory_max_bytes": 268435456},
        "unchanged_helpers": []}
    old_lines, new_lines = old.decode().splitlines(keepends=True), current.decode().splitlines(keepends=True)
    old_functions = {n.name: "".join(old_lines[n.lineno - 1:n.end_lineno]) for n in ast.parse(old).body if isinstance(n, ast.FunctionDef)}
    new_functions = {n.name: "".join(new_lines[n.lineno - 1:n.end_lineno]) for n in ast.parse(current).body if isinstance(n, ast.FunctionDef)}
    for name in ("need", "pin", "unique", "parse", "ordinary", "fsync_dir"):
        assert old_functions[name] == new_functions[name]
        inverse["unchanged_helpers"].append({"name": name, **pin(old_functions[name].encode()), "whole_utf8": old_functions[name]})
    prior_launch = json.loads((BASE.parent / "smallint-supervised65-v1/prepared/INSTALL_LAUNCH.json").read_bytes())
    launch = dict(prior_launch)
    launch["args"] = ["-I", "-S", "-B", "-c", current.decode()]
    launch["stdin"] = transport_raw.decode()
    launch["idempotency_key"] = "r54-smallint-classify-comparison-controls-install-v1"
    assert {k: v for k, v in launch.items() if k not in ("args", "stdin", "idempotency_key")} == {
        k: v for k, v in prior_launch.items() if k not in ("args", "stdin", "idempotency_key")}
    launch_inverse = {"schema": "r54.smallint-classify.comparison-installer-launch.inverse.v1",
        "before_utf8": (BASE.parent / "smallint-supervised65-v1/prepared/INSTALL_LAUNCH.json").read_text(),
        "after_utf8": enc(launch).decode(), "only_changed_fields": ["args", "stdin", "idempotency_key"],
        "complete_original_other_fields_equal": True}
    for name, raw in {"INSTALL.py": current, "REQUEST.json": transport_raw,
        "LAUNCH.json": enc(launch), "COMPLETE_INSTALLER_INVERSE.json": enc(inverse),
        "COMPLETE_INSTALL_LAUNCH_INVERSE.json": enc(launch_inverse),
        "COMPLETE_SOURCE_BUNDLE.json": bundle_raw,
        "ORIGINAL_INSTALL.py": old}.items():
        (OUT / name).write_bytes(raw)
    report = {"status": "PASS_FROZEN_COMPARISON_INSTALL_PREPARATION_ONLY", "files": len(files),
        "file_bytes": sum(len(raw) for raw in files.values()), "compressed": pin(compressed),
        "manifest": pin(bundle_raw), "transport": pin(transport_raw), "controller": pin(current),
        "whole_installer_inverse_steps": len(edits), "unchanged_helpers": len(inverse["unchanged_helpers"]),
        "Torch_executed": False, "native_executed": False, "H_executed": False}
    (OUT / "PREPARED_REPORT.json").write_bytes(enc(report))
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
