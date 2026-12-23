#!/usr/bin/env python3
"""Compile every declared current program in both exact checkouts before all HIA stages."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import traceback

FIELDS = ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")


def need(value, message):
    if not value:
        raise ValueError("complete unified preflight: "+message)


def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())


def whole(path, expected=None):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path and path.is_file() and not path.is_symlink(),
         "one canonical complete source pathname")
    before = path.stat()
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        raw = stream.read()
        after = os.fstat(stream.fileno())
    final = path.stat()
    need(len(raw) == before.st_size
         and all(getattr(before,k) == getattr(opened,k) == getattr(after,k) == getattr(final,k) for k in FIELDS),
         "complete stable source descriptor and pathname")
    pin = identity(raw)
    if expected is not None:
        need(pin == {k:expected[k] for k in ("blob_sha","bytes","sha256")}, "all source identities: "+str(path))
    return raw, dict(path=str(path),identity=pin,physical={k:getattr(final,k) for k in FIELDS})


def embedded_python(raw, path, indent):
    rows, tag, lines, start = [], None, [], None
    for number, line in enumerate(raw.decode("utf-8").splitlines(keepends=True),1):
        if tag is None:
            matched = re.search(r"<<'(PY|PROOF_SOURCE)'\s*$",line)
            if matched:
                tag, start, lines = matched.group(1), number+1, []
        elif line.strip() == tag:
            body = "".join(lines).encode("utf-8")
            compile(body,str(path)+":"+str(start),"exec",dont_inherit=True,optimize=0)
            rows.append(dict(path=str(path),start_line=start,delimiter=tag,identity=identity(body)))
            tag, lines = None, []
        else:
            margin = " "*indent
            need(line.startswith(margin) or not line.strip(), "whole embedded Python has exact source indentation")
            lines.append(line[indent:] if line.startswith(margin) else line)
    need(tag is None, "all original embedded Python blocks are completely closed")
    return rows


def inline_python_commands(raw, path):
    expected = (
        b"import json; w=json.load(open(\"compatibility/pytorch-oracle-lock.json\"))[\"oracle\"][\"wheel\"]; print(w[\"url\"]+\"#sha256=\"+w[\"sha256\"])",
        b"import json; print(json.load(open(\"compatibility/pytorch-oracle-lock.json\"))[\"oracle\"][\"wheel\"][\"filename\"])",
    )
    found = []
    for number, line in enumerate(raw.decode("utf-8").splitlines(),1):
        for matched in re.finditer(r"\bpython3\.12\b[^\n]*?\s-c\s+'([^']*)'",line):
            found.append((number,matched.group(1).encode("utf-8")))
    need(tuple(body for number,body in found) == expected,
         "exact two complete original inline Python command bodies")
    rows = []
    for number,body in found:
        compile(body,str(path)+":inline-command:"+str(number),"exec",dont_inherit=True,optimize=0)
        rows.append(dict(path=str(path),start_line=number,identity=identity(body),
                         complete_body_compiled=True,inline_command_executed=False))
    return rows


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--manifest-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and __debug__ and not sys.flags.optimize, "actual isolated unoptimized CPython3.12")
    workspace = Path(os.environ["GITHUB_WORKSPACE"]).resolve(strict=True)
    public, active = workspace/".frontend", workspace/".native-active"
    output = args.output.absolute()
    need(Path.cwd().resolve(strict=True) == public and output.parent.resolve(strict=True) == output.parent
         and not output.exists(), "same current frontend and fresh receipt")
    report = dict(schema="heptatorch.optimizer.lazy-adam-state.complete-checkout-source.v1",
                  status="ENTERED",complete_files=[],complete_python_compiles=[],
                  complete_embedded_python_compiles=[],complete_inline_command_compiles=[],
                  complete_shell_syntax_controls=[],
                  actual_CPython=True,HIA_compiler_executed=False,native_executed=False,
                  Torch_executed=False,full_PyTorch_qualification=False,primary_present=False)
    primary = None
    try:
        manifest_raw, manifest_fact = whole(public/args.manifest)
        need(manifest_fact["identity"]["sha256"] == args.manifest_sha256, "fixed complete current checkout declaration")
        declaration = json.loads(manifest_raw)
        need(declaration["schema"] == "heptatorch.optimizer.lazy-adam-state.checkout-input.v1"
             and os.environ["GITHUB_WORKFLOW"] == declaration["required_native_workflow_name"] ==
                 "Unified4005 F64 MSE scalar view44 native",
             "unchanged original explicitly bound native workflow name")
        workflow_path = declaration["workflow_path"]
        need(os.environ["GITHUB_WORKFLOW_REF"] ==
             os.environ["GITHUB_REPOSITORY"]+"/"+workflow_path+"@"+os.environ["GITHUB_REF"]
             and os.environ["GITHUB_WORKFLOW_SHA"] == os.environ["GITHUB_SHA"],
             "this exact workflow file and current commit")
        rows = declaration["files"] + [dict(path=args.manifest,**manifest_fact["identity"])]
        need(len(rows) == len({row["path"] for row in rows}) == declaration["physical_files_including_inventory"],
             "all unique complete source inputs including this inventory")
        for root in (public,active):
            need((root/".git/HEAD").read_bytes() == (os.environ["GITHUB_SHA"]+"\n").encode("ascii"),
                 "both independent complete checkouts use the exact current commit")
        for pin in rows:
            relative = Path(pin["path"])
            need(not relative.is_absolute() and ".." not in relative.parts and str(relative) == pin["path"],
                 "closed source-owned relative path")
            pair = []
            for root in (public,active):
                body, fact = whole(root/relative,pin)
                pair.append(body)
                if relative.suffix == ".py":
                    compile(body,str(root/relative),"exec",dont_inherit=True,optimize=0)
                    report["complete_python_compiles"].append(dict(checkout=str(root),pin=pin,physical=fact))
                elif relative.suffix == ".sh":
                    checked = subprocess.run(["bash","-n",str(root/relative)],cwd=root,
                        stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30)
                    need(checked.returncode == 0 and checked.stdout == b"" and checked.stderr == b"",
                         "actual full Bash parse without execution")
                    report["complete_shell_syntax_controls"].append(dict(checkout=str(root),pin=pin,exit_code=0,
                                                                        script_executed=False,deadline_seconds=30))
                    report["complete_embedded_python_compiles"].extend(embedded_python(body,root/relative,0))
            need(pair[0] == pair[1], "entire current source bytes agree in both exact checkouts")
            report["complete_files"].append(pin)
        workflows = []
        for root in (public,active):
            body, fact = whole(root/workflow_path)
            committed = subprocess.run(["git","show",os.environ["GITHUB_SHA"]+":"+workflow_path],
                cwd=root,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                check=True,timeout=30).stdout
            need(body == committed, "whole actual workflow equals this commit's full Git source")
            workflows.append(body)
            report["complete_embedded_python_compiles"].extend(embedded_python(body,root/workflow_path,10))
            report["complete_inline_command_compiles"].extend(inline_python_commands(body,root/workflow_path))
        need(workflows[0] == workflows[1], "both exact current workflow bodies agree")
        need(len(report["complete_python_compiles"]) == 2*declaration["full_Python_programs_per_checkout"]
             and len(report["complete_shell_syntax_controls"]) == 2*declaration["full_shell_programs_per_checkout"]
             and len(report["complete_embedded_python_compiles"]) ==
                 2*(declaration["workflow_embedded_Python_count"]+declaration["shell_embedded_Python_count"])
             and declaration["workflow_inline_command_Python_count"] == 2
             and len(report["complete_inline_command_compiles"]) ==
                 2*declaration["workflow_inline_command_Python_count"],
             "every declared whole and embedded current program was actually compiled")
        original = declaration["original_native_contract"]
        original_raw, unused = whole(public/original["path"],original)
        destination = Path(os.environ["OPTIMIZER_COMPILE_SCOPE"])/"original-native-contract.json"
        with destination.open("xb") as stream:
            need(stream.write(original_raw) == len(original_raw), "complete original native contract copied once")
        need(destination.read_bytes() == original_raw, "entire original native contract copy")
        report.update(status="PASS_BOTH_COMPLETE_CHECKOUTS_AND_ALL_CURRENT_SOURCE_COMPILES_ONLY",
                      exact_current_workflow=dict(path=workflow_path,**identity(workflows[0])),
                      manifest=manifest_fact,original_native_copy=dict(path=str(destination),**identity(original_raw)),
                      original_current_context_guard_unchanged=True)
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_COMPLETE_UNIFIED_SOURCE_CHECKOUT"
        report["complete_error"] = dict(type=type(error).__qualname__,message=str(error),
                                        traceback="".join(traceback.format_exception(error)))
    finally:
        report["primary_present"] = primary is not None
        raw = (json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
        with output.open("xb") as stream:
            need(stream.write(raw) == len(raw), "complete current source receipt")
        need(output.read_bytes() == raw, "whole current source receipt readback")
    if primary is not None:
        raise primary


if __name__ == "__main__":
    main()
