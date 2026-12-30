"""Create a bounded, create-only installer for both complete reference routes."""
import ast
import base64
import hashlib
import importlib.util
import json
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
ROUTE = HERE / "route-v2"
OUT = HERE / "installer-v1"
H = "/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1"


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def git(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def function(source, name):
    lines = source.splitlines(keepends=True)
    found = [n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == name]
    assert len(found) == 1
    n = found[0]
    return "".join(lines[n.lineno - 1:n.end_lineno])


def main():
    assert not OUT.exists()
    report = json.loads((ROUTE / "SOURCE_PREPARATION_REPORT.json").read_bytes())
    assert report["original_cases"] == report["original_calls"] == 731
    assert report["added_cases"] == report["added_calls"] == 244
    files = {"repository/" + n: (ROUTE / "repository" / n).read_bytes() for n in report["complete_local_files"]}
    for name in ("COMPLETE_SOURCE_RELATIONS.json", "SOURCE_PREPARATION_REPORT.json", "REFERENCE_REQUESTS.unbound.json",
                 "REMOTE_COPY_INPUTS.json", "ORIGINAL731_FIXED_INPUT.json", "ADDITIONAL244_PROJECTED_INPUT.json", "ORIGINAL67_INPUTS.json"):
        files[name] = (ROUTE / name).read_bytes()
    assert len(files) == 91
    copies = {"repository/" + n: r for n, r in report["remote_complete_copies"].items()}
    root = H + "/r54-logical-not-comparison-controls-v1"
    rows = [dict(name=n, path=root + "/" + n, **pin(b), git_blob=git(b), whole_utf8=b.decode()) for n, b in sorted(files.items())]
    bundle = enc(dict(schema="r54.logical-not.complete-reference-source.installation-bundle.v1", files=rows,
                      file_count=len(files), total_bytes=sum(map(len, files.values())), copies=copies,
                      Torch_executed=False, native_executed=False))
    packed = zlib.compress(bundle, 6)
    transport = enc(dict(schema="r54.logical-not.reference-source.exact-zlib-transport.v1", compressed=pin(packed),
                         decoded=pin(bundle), base64=base64.b64encode(packed).decode()))
    assert len(transport) <= 1048576 and zlib.decompress(packed) == bundle
    relations = json.loads(files["COMPLETE_SOURCE_RELATIONS.json"])
    fixed = dict(root=root, files={n: dict(pin(b), git_blob=git(b)) for n, b in files.items()}, copies=copies,
                 bundle=pin(bundle), compressed=pin(packed), transport=pin(transport),
                 source_relations={n: len(v["steps"]) for n, v in relations.items()},
                 original67=json.loads(files["ORIGINAL67_INPUTS.json"]), original731=pin(files["ORIGINAL731_FIXED_INPUT.json"]),
                 additional244=pin(files["repository/tests/r54_logical_not_smallint_v1/ADDITIONAL244_CASES.json"]),
                 environment=json.loads(files["repository/tests/rankn_logical_not_v2/REFERENCE_ENVIRONMENT.json"]))
    old_path = WORK / "numeric-recovery-v2/logical-not-machine-next-v2/prepared/INSTALL.py"
    old = old_path.read_text()
    reader_path = WORK / "numeric-recovery-v2/page-stack-probe-reference-binding-prepared-v1/ORIGINAL_BINDING_RUNNER.py"
    reader = reader_path.read_text()
    source_path = WORK / "numeric-recovery-v2/logical-not-source110-v1/prepared/MATERIALIZE_LOGICAL_NOT_SOURCE110.py"
    source = source_path.read_text()
    added_helpers = "\n".join(function(reader, n) for n in ("identity", "read")) + "\n" + "\n".join(function(source, n) for n in ("relative", "write"))
    body = (HERE / "INSTALL_REFERENCE_BODY.py").read_text()
    exact_old_fixed = next(line for line in old.splitlines(keepends=True) if line.startswith("FIXED=json.loads("))
    before_body = old[old.index("resource.setrlimit(resource.RLIMIT_CPU,"):]
    edits = [
        ('"""Install12 complete frozen logical-not machine controls; execute no verifier."""',
         '"""Install the complete logical_not reference sources; execute no Torch or native."""'),
        ('import ast,base64,hashlib,json,os,resource,signal,stat,sys,zlib\n',
         'import ast,base64,hashlib,json,os,pathlib,resource,signal,stat,sys,zlib\n'),
        (exact_old_fixed, "FIXED=json.loads(" + repr(json.dumps(fixed, separators=(",", ":"), allow_nan=False)) + ")\n"),
        (before_body, added_helpers + "\n" + body),
    ]
    spec = importlib.util.spec_from_file_location("route_derivation", HERE / "PREPARE_REFERENCE_ROUTES.py")
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    whole = {}
    current = helper.derive("reference_installer", old, edits, whole)
    ast.parse(current)
    compile(current, "INSTALL.py", "exec")
    inherited = []
    for name in ("need", "pin", "unique", "parse", "ordinary", "fsync_dir", "put"):
        assert function(current, name) == function(old, name)
        inherited.append(dict(name=name, source="original-machine-installer", **pin(function(current, name).encode())))
    for name in ("identity", "read"):
        assert function(current, name) == function(reader, name)
        inherited.append(dict(name=name, source="original-complete-binding-runner", **pin(function(current, name).encode())))
    for name in ("relative", "write"):
        assert function(current, name) == function(source, name)
        inherited.append(dict(name=name, source="original-source110-materializer", **pin(function(current, name).encode())))
    previous_launch = json.loads((WORK / "numeric-recovery-v2/logical-not-machine-next-v2/prepared/INSTALL_LAUNCH.json").read_bytes())
    launch = dict(previous_launch)
    launch.update(args=["-I", "-S", "-B", "-c", current], stdin=transport.decode(),
                  idempotency_key="r54-logical-not-comparison-input-install-1")
    assert launch["host"] == "ai395" and launch["cwd"] == H and launch["timeout_seconds"] == 35
    assert launch["memory_max_bytes"] == 268435456 and launch["nice"] == 19 and launch["env"] == {}
    assert set(k for k in launch if launch[k] != previous_launch[k]) == {"args", "stdin", "idempotency_key"}
    launch_inverse = dict(before=dict(pin(enc(previous_launch)), whole_utf8=enc(previous_launch).decode()),
                          after=dict(pin(enc(launch)), whole_utf8=enc(launch).decode()),
                          changed_fields=[dict(name=n, before=previous_launch[n], after=launch[n]) for n in ("args", "stdin", "idempotency_key")])
    preparation = dict(schema="r54.logical-not.reference-installation.preparation.v1", status="PREPARED_SOURCE_INSTALLATION_NOT_EXECUTED",
        root=root, payload_files=92, inline_files=91, physical_copies=1, python_AST=71, complete_repository_files=85,
        original_files=67, original_unchanged_files=65, original_files_with_whole_inverse=2,
        original_cases=731, original_calls=731, additional_cases=244, additional_calls=244, original_gradient_cases=93,
        source_relations=8, source_edits=sum(len(v["steps"]) for v in relations.values()), installer_edits=4,
        original_complete_helpers=inherited, copied_manifest=copies, source_preparation=pin(files["SOURCE_PREPARATION_REPORT.json"]),
        resource=dict(cpu_seconds=15, alarm_seconds=30, outer_seconds=35, memory_bytes=268435456, nice=19),
        installer=pin(current.encode()), transport=pin(transport), bundle=pin(bundle), launch=pin(enc(launch)),
        Torch_executed=False, native_executed=False, installation_actual=None, reference_qualification=None, native_qualification=None)
    outputs = {
        "INSTALL.py": current.encode(), "BUNDLE.json": bundle, "TRANSPORT.json": transport, "INSTALL_LAUNCH.json": enc(launch),
        "FIXED.json": enc(fixed), "INSTALLER_WHOLE_INVERSE.json": enc(whole["reference_installer"]),
        "INSTALL_LAUNCH_WHOLE_INVERSE.json": enc(launch_inverse), "PREPARATION.json": enc(preparation),
        "ORIGINAL_INSTALL.py": old.encode(), "ORIGINAL_BINDING_RUNNER.py": reader.encode(),
        "ORIGINAL_SOURCE_MATERIALIZER.py": source.encode(), "ORIGINAL_INSTALL_LAUNCH.json": enc(previous_launch),
    }
    OUT.mkdir()
    for name, b in outputs.items():
        (OUT / name).write_bytes(b)
    print(json.dumps(dict(status=preparation["status"], files=len(outputs), payload_files=92, Python_AST=71,
                         bundle=pin(bundle), transport=pin(transport), launch=pin(enc(launch)), original_helpers=len(inherited)), sort_keys=True))


if __name__ == "__main__":
    main()
