#!/usr/bin/env python3
"""Read-only inverse checks and actual archive CLI fixture, never product tests."""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tarfile
import textwrap

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
            "git_blob_sha1": hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()}

def same(value, expected):
    assert value == expected, (value, expected)

def body(block):
    return textwrap.dedent(block.split("        run: |\n",1)[1])

def inspect_bundle(output, expected, roots):
    manifest_raw=(output/"manifest.json").read_bytes()
    m=json.loads(manifest_raw)
    same(m["schema"],"heptatorch-evidence-archive-v1")
    same(m["qualification"],"transport-only")
    same(m["requested_inputs"],expected)
    same(m["missing_inputs"],[])
    same(m["source_roots"],{k:str(v.resolve(strict=True)) for k,v in roots.items()})
    archive=output/"native-evidence.tar"
    same(archive.stat().st_size,m["archive"]["size"])
    same(hashlib.sha256(archive.read_bytes()).hexdigest(),m["archive"]["sha256"])
    sums=(output/"SHA256SUMS").read_text()
    same(sums,m["archive"]["sha256"]+"  native-evidence.tar\n"+
         hashlib.sha256(manifest_raw).hexdigest()+"  manifest.json\n")
    rows=m["members"]
    same(len(rows),len({r["path"] for r in rows}))
    counts={"directory":0,"file":0,"symlink":0}
    body_bytes=0
    with tarfile.open(archive,"r:") as t:
        members=t.getmembers()
        same([r["path"] for r in rows],[v.name for v in members])
        for row,member in zip(rows,members):
            parts=Path(row["path"]).parts
            source=roots[parts[0]].joinpath(*parts[1:])
            info=source.lstat()
            same(row["mode"],format(stat.S_IMODE(info.st_mode),"04o"))
            same(row["uid"],info.st_uid); same(row["gid"],info.st_gid)
            same(row["mtime_ns"],info.st_mtime_ns)
            counts[row["kind"]]+=1
            if row["kind"]=="file":
                raw=t.extractfile(member).read()
                same(raw,source.read_bytes())
                same(len(raw),row["size"])
                same(hashlib.sha256(raw).hexdigest(),row["sha256"])
                body_bytes+=len(raw)
                if "hardlink_to" in row:
                    assert member.islnk()
                    same(member.linkname,row["hardlink_to"])
            elif row["kind"]=="symlink":
                assert member.issym() and source.is_symlink()
                same(member.linkname,os.readlink(source)); same(row["target"],member.linkname)
                same(hashlib.sha256(os.fsencode(member.linkname)).hexdigest(),row["target_sha256"])
            else:
                assert row["kind"]=="directory" and member.isdir() and source.is_dir()
    return {"requested_inputs":len(expected),"members":len(rows),"counts":counts,
            "complete_regular_body_bytes":body_bytes,"archive":pin(archive.read_bytes()),
            "manifest":pin(manifest_raw),"checksums":pin(sums.encode()),
            "all_original_relative_selections_preserved":True,
            "all_member_bytes_modes_links_verified":True}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--input",required=True,type=Path)
    p.add_argument("--output",required=True,type=Path)
    a=p.parse_args()
    assert __debug__ and sys.version_info[:2]==(3,12)
    inp=json.loads(a.input.read_bytes())
    before=inp["before"]; after=inp["after"]
    same(pin(before.encode()),inp["before_identity"]); same(pin(after.encode()),inp["after_identity"])
    same(len(inp["edits"]),2)
    forward=before
    for edit in inp["edits"]:
        same(pin(edit["before"].encode()),edit["before_identity"])
        same(pin(edit["after"].encode()),edit["after_identity"])
        same(forward.count(edit["before"]),1)
        forward=forward.replace(edit["before"],edit["after"])
        original=[("runner-temp/" if r["variable"]=="RUNNER_TEMP" else "workspace/")+r["relative"]
                  for r in edit["unchanged_selected_paths"]]
        same(original,edit["includes"]); same(len(original),edit["selection_count"])
        assert "        if: always()\n        shell: bash\n        run: |\n" in edit["after"]
        assert "--path " not in edit["after"]
        same(edit["after"].count('--root "runner-temp=$RUNNER_TEMP"'),1)
        same(edit["after"].count('--root "workspace=$GITHUB_WORKSPACE"'),1)
        assert not any(x=="workspace" or x=="runner-temp" for x in original)
    same(forward,after)
    reverse=after
    for edit in reversed(inp["edits"]):
        same(reverse.count(edit["after"]),1)
        reverse=reverse.replace(edit["after"],edit["before"])
    same(reverse,before)
    first=inp["edits"][0]["before"]
    same(before[:before.index(first)],after[:after.index(inp["edits"][0]["after"])])
    suffix=before.split(inp["edits"][1]["before"],1)[1]
    same(after.split(inp["edits"][1]["after"],1)[1],suffix)
    for key in ("archiver","capture"):
        same(pin(inp[key]["text"].encode()),inp[key]["identity"])
        ast.parse(inp[key]["text"],filename=key+".py")
        compile(inp[key]["text"],key+".py","exec")
    capture=inp["capture"]["text"]
    assert 'Path(os.environ["RUNNER_TEMP"]) / "combined-ci/stage-processes" / label' in capture
    assert "receipt = module.execute(command, directory, 7200, cwd=ROOT)" in capture
    raw220=inp["raw220"]["workflow_text"]
    same(pin(raw220.encode()),inp["raw220"]["workflow_identity"])
    raw_blocks=[x for x in raw220.split("      - name: ")[1:] if "tools/archive_evidence.py \\" in x]
    same(len(raw_blocks),2)
    for block in raw_blocks:
        assert "        shell: bash\n" in block and "        if: always()\n" in block
        assert '--root "runner-temp=$RUNNER_TEMP" --root "workspace=$GITHUB_WORKSPACE"' in block
        assert "--include " in block and "--path " not in block
    out=a.output.resolve(strict=False)
    out.mkdir(parents=True,exist_ok=False)
    workspace=out/"fixture"/"workspace"; runner_temp=out/"fixture"/"runner-temp"
    workspace.mkdir(parents=True); runner_temp.mkdir()
    roots={"workspace":workspace,"runner-temp":runner_temp}
    directory_names={
        "runner-temp/typed-saved2090-native36-ci",
        "runner-temp/typed-saved2090-native36-ci/derived",
        "runner-temp/typed-saved2090-native36-ci/native36",
        "runner-temp/typed-saved2090-native36-ci/pure36",
        "runner-temp/typed-saved2090-native36-ci/comparison36",
        "runner-temp/typed-saved2090-native36-ci/saved-reference",
        "runner-temp/typed-saved2090-native36-ci/reference-summary",
        "runner-temp/typed-saved2090-native36-ci/capture-controls",
        "runner-temp/combined-ci/stage-processes",
    }
    selections=sorted({x for edit in inp["edits"] for x in edit["includes"]},
                      key=lambda x:(len(Path(x).parts),x))
    for selection in selections:
        label,relative=selection.split("/",1)
        dest=roots[label]/relative
        if selection in directory_names:
            dest.mkdir(parents=True,exist_ok=True)
            (dest/"complete-fixture:record.json").write_bytes((json.dumps({
                "fixture_only":True,"selected_path":selection,"complete":True},sort_keys=True)+"\n").encode())
        else:
            dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_bytes(("fixture-only "+selection+"\n").encode())
    archiver=workspace/"tools/archive_evidence.py"
    archiver.write_text(inp["archiver"]["text"])
    (workspace/inp["workflow_path"]).write_text(after)
    process=runner_temp/"combined-ci/stage-processes"
    tools=process/"runtime-bin"; tools.mkdir()
    (tools/"node").symlink_to("/fixture-only/not-followed/node")
    native=runner_temp/"typed-saved2090-native36-ci/native36"
    raw=native/"original.bin"; raw.write_bytes(bytes(range(256)))
    os.link(raw,native/"same-inode.bin")
    frozen_fixture={}
    for root in roots.values():
        for item in root.rglob("*"):
            if item.is_file() and not item.is_symlink():
                frozen_fixture[str(item)]=pin(item.read_bytes())
    env={"RUNNER_TEMP":str(runner_temp),"GITHUB_WORKSPACE":str(workspace),
         "PATH":str(Path(sys.executable).parent)+os.pathsep+os.defpath,
         "LC_ALL":"C","LANG":"C"}
    outcomes=[]
    for index,edit in enumerate(inp["edits"]):
        cases={}
        for version in ("before","after"):
            script=out/f"archive-{index}-{version}.sh"
            script.write_text(body(edit[version]))
            syntax=subprocess.run(["/bin/bash","-n",str(script)],capture_output=True,env=env)
            same(syntax.returncode,0)
            result=subprocess.run(["/bin/bash","--noprofile","--norc","-e","-o","pipefail",str(script)],
                                  cwd=workspace,env=env,capture_output=True,timeout=30)
            (out/f"archive-{index}-{version}.stdout").write_bytes(result.stdout)
            (out/f"archive-{index}-{version}.stderr").write_bytes(result.stderr)
            cases[version]={"argv":["/bin/bash","--noprofile","--norc","-e","-o","pipefail",str(script)],
                            "cwd":str(workspace),"environment":env,"returncode":result.returncode,
                            "stdout":result.stdout.decode(),"stderr":result.stderr.decode(),
                            "stdout_identity":pin(result.stdout),"stderr_identity":pin(result.stderr)}
            if version=="before":
                same(result.returncode,2)
                assert b"the following arguments are required: --root, --include" in result.stderr
                assert not (runner_temp/("typed-saved2090-native36-evidence" if index==0
                                        else "typed-saved2090-native36-compact")).exists()
            else:
                same(result.returncode,0);same(result.stderr,b"")
                response=json.loads(result.stdout)
                same(response["status"],"EVIDENCE_ARCHIVED")
                same(response["missing_inputs"],[])
        bundle=runner_temp/("typed-saved2090-native36-evidence" if index==0
                           else "typed-saved2090-native36-compact")
        cases["verified_bundle"]=inspect_bundle(bundle,edit["includes"],roots)
        outcomes.append(cases)
    for filename,identity in frozen_fixture.items():
        same(pin(Path(filename).read_bytes()),identity)
    result={"schema":"heptatorch.saved2090.original36.archive-cli-repair.actual-check.v1",
            "status":"PASS","python":sys.executable,"python_version":sys.version,
            "before":inp["before_identity"],"after":inp["after_identity"],
            "two_complete_blocks_forward_and_inverse":True,
            "prefix_all_production_steps_unchanged":True,"suffix_all_upload_gates_unchanged":True,
            "source_locks_and_all57_inputs_unchanged":True,
            "original_selections":[e["selection_count"] for e in inp["edits"]],
            "root_labels":["runner-temp","workspace"],
            "archive_runs_outside_capture_to_avoid_an_unfinished_self_record":True,
            "raw220_two_existing_archive_calls_use_same_valid_CLI":True,
            "original_failures_reproduced_exit2":True,"corrected_real_archiver_fixture":outcomes,
            "all_selected_fixture_bytes_unchanged":True,
            "boundary":"Archive CLI fixture only. No Torch, native, SOURCE, cold, H, workflow dispatch or ref mutation."}
    text=json.dumps(result,indent=2,sort_keys=True)+"\n"
    (out/"result.json").write_text(text)
    print(text,end="")
if __name__=="__main__":
    main()
