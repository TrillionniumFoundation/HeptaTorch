#!/usr/bin/env python3
"""Check the full pinned log receiver, original capture controls and complete inverses without network or native execution."""
import ast
import contextlib
import copy
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import stat
import sys
import tempfile
import types
import warnings
import zipfile

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PINS={
  "tools/complete_original_job_logs_v1/capture.py": {
    "bytes": 16977,
    "sha256": "e9f27a509860f60295a7dce375d85f0a12c354a50f3905a0c2a2be0189517027"
  },
  "tools/complete_original_job_logs_v1/source-contract.json": {
    "bytes": 13906,
    "sha256": "6f3297728101a0ff800243f7c8e1e714bb6e5e312b4203c57162400895ae9256"
  },
  "tools/complete_original_job_logs_v1/source-edits.json": {
    "bytes": 15020,
    "sha256": "d3bec6ce98c064c3cd80c727494e34c3dfd4aed8fcfd1302081cffce18381255"
  },
  "tools/complete_original_job_logs_v1/README.md": {
    "bytes": 2514,
    "sha256": "06ddcff1b46076093fa52f424c66fafff4ef4c5fc096708d5c0ef8d897ad2f43"
  },
  "tools/explicit2492_companion_failure_recovery_v1/recover.py": {
    "bytes": 38994,
    "sha256": "fa14d3996a93bcc75df2e765d27bd65eb7ea41883937269284800ff7054b9b29"
  },
  ".github/workflows/hia-complete-original-job-logs.yml": {
    "bytes": 12787,
    "sha256": "2a24e90be9796c30cc709276869a0ba540bf93c7b32da2eaf81e0360d92ac482"
  },
  "tools/explicit2492_companion_diagnostic_parts_v1/receive.py": {
    "bytes": 64075,
    "sha256": "4abf7a73f5acdd3880cf26984438077174c94528c2afdf6a887d3825fcc961be"
  },
  "tools/explicit2492_companion_diagnostic_parts_v1/source-contract.json": {
    "bytes": 19244,
    "sha256": "c8095e1507255c7dd1219babaf44bbbf23935783d31762712523f248014f28c1"
  },
  ".github/workflows/hia-explicit2492-companion-diagnostic-parts.yml": {
    "bytes": 26346,
    "sha256": "0addff5fb20e117efd3ec6a30bc6ad4e8e466c14e6703e5acec58102d353b4b5"
  },
  "reports/complete_original_job_logs_parts_v1/original-capture-failure.log": {
    "bytes": 36520,
    "sha256": "792d2800e30d752b0d31e1525bbce48e85bf35e7b3bb14781ae7c61ac3abaa3d"
  },
  "reports/complete_original_job_logs_parts_v1/original-capture-run.json": {
    "bytes": 13821,
    "sha256": "72b9e7f5610f20da00203407c1bf18cac022150a594d15d494705030bc093647"
  },
  "reports/complete_original_job_logs_parts_v1/original-capture-jobs.json": {
    "bytes": 2784,
    "sha256": "7f75a3aef0f8090ad0373d80d479f234874431ec8619a4ad94e9ea8f6c3fa532"
  },
  "reports/complete_original_job_logs_parts_v1/original-capture-artifacts.json": {
    "bytes": 798,
    "sha256": "154f11268996b9117fd90d0975088540eaeb35e5e9fd33b2102b07f3e316575f"
  },
  "tools/complete_original_job_logs_parts_v1/receive.py": {
    "bytes": 54006,
    "sha256": "7e074de286791376096ddbe42ea313190955fe676f562182d3b7c920700360a4"
  },
  "tools/complete_original_job_logs_parts_v1/source-contract.json": {
    "bytes": 24652,
    "sha256": "3f00255bfd437e84e844debb3ed80bb4ee38c788c170f08c9ecd30123d80eee8"
  },
  "tools/complete_original_job_logs_parts_v1/source-edits.json": {
    "bytes": 326579,
    "sha256": "5e08de3d5a7a0d96c35fc6eb14d77e06beed3d560904888308b3bf72288361fb"
  },
  "tools/complete_original_job_logs_parts_v1/README.md": {
    "bytes": 4249,
    "sha256": "df47e9d895719adb5174025d522f33f102d7ce1cf84fe0875fe64461a2043aaf"
  }
}
ORIGINAL_GATE={"bytes":7577,"sha256":"38839bc9ac251d4b96c228897dbf32840a3392b78a3006ad49b8beda1ea35704"}

def need(ok,message):
    if not ok:
        raise AssertionError(message)

def fact(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def whole(record,raw):
    original=record["original_source"].encode("utf-8")
    assert fact(original)==record["original"] and fact(raw)==record["derived"]
    current=original
    positions=[]
    for edit,stage in zip(record["edits"],record["stages"]):
        before,after=[edit[key].encode("utf-8") for key in ("before","after")]
        assert before and before!=after and type(edit["count"]) is int and edit["count"]>0
        assert fact(current)==edit["input"]==stage["input"] and current.count(before)==edit["count"]
        cursor=0
        at_stage=[]
        for _ in range(edit["count"]):
            at=current.index(before,cursor)
            current=current[:at]+after+current[at+len(before):]
            positions.append((at,before,after))
            at_stage.append(at)
            cursor=at+len(after)
        assert at_stage==stage["positions"] and fact(current)==edit["output"]==stage["output"]
    assert len(record["edits"])==len(record["stages"]) and current==raw
    assert [[at,before.decode("utf-8"),after.decode("utf-8")] for at,before,after in positions]==record["positions"]
    current=raw
    for at,before,after in reversed(positions):
        assert current[at:at+len(after)]==after
        current=current[:at]+before+current[at+len(after):]
    assert current==original
    current=raw
    for edit in reversed(record["edits"]):
        before,after=[edit[key].encode("utf-8") for key in ("before","after")]
        assert after and current.count(after)==edit["count"]
        current=current.replace(after,before)
    assert current==original

def complete_definitions(raw):
    lines = raw.splitlines(keepends=True)
    result = {}
    def visit(node, parents):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            parents = parents + (node.name,)
            first = min([node.lineno] + [item.lineno for item in node.decorator_list]) - 1
            name = ".".join(parents)
            need(name not in result, "one complete lexical source definition")
            result[name] = b"".join(lines[first:node.end_lineno])
        for child in ast.iter_child_nodes(node):
            visit(child, parents)
    visit(ast.parse(raw), ())
    return result

def read(path,expected=None):
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode),"ordinary pinned complete source: "+str(path))
    raw=path.read_bytes()
    after=path.lstat()
    fields=("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")
    physical={key:str(getattr(before,key)) for key in fields}
    need(physical=={key:str(getattr(after,key)) for key in fields},"one stable whole source read")
    if expected is not None:
        need(fact(raw)==expected,"whole source pin: "+str(path))
    return raw,physical

def load(raw,path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module

def source_controls(receiver,contract):
    controls=[]
    def refused(name,action):
        try:
            action()
        except (AssertionError,ValueError,KeyError,zipfile.BadZipFile):
            controls.append(dict(name=name,rejected=True))
        else:
            raise AssertionError("accepted malformed complete-byte control: "+name)
    for path in ("/absolute","a/../b","a/./b","a//b","a\\b","a\x00b",""):
        refused("noncanonical-path-"+repr(path),lambda path=path:receiver.helper_normalized(path))
    need(str(receiver.helper_normalized("original/sub/readback.json"))=="original/sub/readback.json",
         "nested original readback basename remains a complete ordinary file")
    with tempfile.TemporaryDirectory(prefix="whole-log-parts-controls-") as temporary:
        base=Path(temporary)
        nested=base/"inventory"
        (nested/"original/sub").mkdir(parents=True)
        (nested/"original/sub/readback.json").write_bytes(b"entire original nested report\n")
        result=receiver.artifact_inventory(nested)
        need(result=={"original/sub/readback.json":fact(b"entire original nested report\n")},
             "only exact root indexes are reserved")
        (nested/"readback.json").write_bytes(b"not an allowed original root index")
        refused("reserved-root-index",lambda:receiver.artifact_inventory(nested))
        (nested/"readback.json").unlink()
        (nested/"alias").symlink_to(nested/"original")
        refused("artifact-directory-symlink",lambda:receiver.artifact_inventory(nested))
        (nested/"alias").unlink()
        packed_root=base/"packing"
        packed_root.mkdir()
        raws={"0-empty":b"","1-prefix":b"x"*(1048576-7),
              "2-crossing":bytes(range(251))*3,"3-empty":b""}
        requested={}
        for name,raw in raws.items():
            (packed_root/name).write_bytes(raw)
            requested[name]="synthetic-whole-file-boundary"
        result=receiver.pack_payloads(packed_root,requested,contract)
        stream=b"".join(raws[name] for name in sorted(raws))
        need(result["identity"]==fact(stream) and result["part_count"]==2
             and len(result["bundles"])==1 and result["bundles"][0]["identity"]==fact(stream),
             "complete synthetic empty/cross-boundary bundle and exact EOF")
        cursor=0
        for row in result["files"]:
            raw=raws[row["path"]]
            need(row["identity"]==fact(raw) and row["bundle_offset"]==cursor,
                 "every whole synthetic file and zero-length interval remains present")
            cursor+=len(raw)
        for row in result["parts"]:
            need({"bytes":row["bytes"],"sha256":row["sha256"]}==fact(stream[row["offset"]:row["offset"]+row["bytes"]]),
                 "every whole synthetic oneMiB interval")
        need(cursor==len(stream) and (packed_root/result["bundles"][0]["member"]).read_bytes()==stream,
             "no synthetic byte omitted, duplicated or truncated")
        over=base/"over-bound"
        over.mkdir()
        (over/"entire").write_bytes(b"0123456789")
        smaller=copy.deepcopy(contract)
        smaller["source_archive_directory"]["maximum_uncompressed_bytes"]=9
        refused("complete-file-over-declared-budget",lambda:receiver.pack_payloads(over,{"entire":"synthetic"},smaller))
        names=contract["original_members"]
        def make_zip(label,change=None):
            path=base/(label+".zip")
            with warnings.catch_warnings():
                warnings.simplefilter("ignore",UserWarning)
                with zipfile.ZipFile(path,"w",compression=zipfile.ZIP_DEFLATED) as output:
                    rows=[(name,b"synthetic complete member "+str(i).encode()) for i,name in enumerate(names)]
                    if change is not None:
                        rows=change(rows)
                    for name,raw in rows:
                        if isinstance(name,zipfile.ZipInfo):
                            output.writestr(name,raw)
                        else:
                            output.writestr(name,raw)
            destination=base/(label+"-output")
            destination.mkdir()
            return path,destination
        path,out=make_zip("positive-structural-zip")
        result=receiver.archive(path,contract,out)
        need(result["member_count"]==17 and set(result["complete_retained_evidence"])==set(names)
             and result["every_member_read_through_EOF_and_CRC"] is True,
             "synthetic ZIP checks only full structural extraction, not fixed actual manifest qualification")
        for label,change in (
            ("missing-member",lambda rows:rows[:-1]),
            ("extra-member",lambda rows:rows+[("extra",b"x")]),
            ("duplicate-member",lambda rows:rows[:-1]+[rows[0]]),
            ("noncanonical-member",lambda rows:[("x/../"+rows[0][0],rows[0][1])]+rows[1:])):
            path,out=make_zip(label,change)
            refused(label,lambda path=path,out=out:receiver.archive(path,contract,out))
        def with_link(rows):
            entry=zipfile.ZipInfo(rows[0][0])
            entry.create_system=3
            entry.external_attr=(stat.S_IFLNK|0o777)<<16
            return [(entry,b"elsewhere")]+rows[1:]
        path,out=make_zip("symlink-member",with_link)
        refused("symlink-member",lambda:receiver.archive(path,contract,out))
        path,out=make_zip("corrupt-central-CRC")
        corrupted=bytearray(path.read_bytes())
        central=corrupted.index(b"PK\x01\x02")
        corrupted[central+16]^=1
        path.write_bytes(corrupted)
        refused("corrupt-central-CRC",lambda:receiver.archive(path,contract,out))
    return dict(complete_negative_controls=controls,
                complete_synthetic_oneMiB_parts=2,complete_synthetic_files=4,
                complete_synthetic_zip_members=17,synthetic_zip_is_not_actual_capture=True)

def prepared_metadata_controls(receiver,contract):
    controls=[]
    original_environment={key:os.environ.get(key) for key in ("GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_SHA")}
    os.environ.update(GITHUB_RUN_ID="123456789",GITHUB_RUN_ATTEMPT="1",GITHUB_SHA="a"*40)
    args=types.SimpleNamespace(prepared_artifact=123,prepared_sha256="b"*64)
    run=dict(id=123456789,run_attempt=1,head_sha="a"*40,path=contract["prepared_workflow"],status="queued")
    prepare=dict(id=1,name=contract["prepared_job"],status="completed",conclusion="success",
                 run_id=123456789,run_attempt=1,head_sha="a"*40)
    page=dict(total_count=2,jobs=[prepare,dict(id=2,name=contract["part_job_prefix"]+"0")])
    artifact=dict(id=123,expired=False,name=contract["prepared_artifact_prefix"]+"-123456789-1",
                  digest="sha256:"+"b"*64,size_in_bytes=100,workflow_run=dict(id=123456789,head_sha="a"*40))
    class Helper:
        def api_json(self,c,endpoint,token,path):
            if endpoint.endswith("/jobs?per_page=100&page=1"):
                return copy.deepcopy(page)
            if endpoint=="/actions/artifacts/123":
                return copy.deepcopy(artifact)
            need(endpoint=="/actions/runs/123456789/attempts/1","fixed attempt API endpoint")
            return copy.deepcopy(run)
    def apply():
        return receiver.prepared_official(args,contract,Helper(),"synthetic",Path("synthetic-unused"))
    def refused(name):
        try:
            apply()
        except (AssertionError,KeyError):
            controls.append(dict(name=name,rejected=True))
        else:
            raise AssertionError("accepted invalid complete preparation metadata: "+name)
    try:
        apply()
        run["status"]="in_progress";apply()
        run["head_sha"]="c"*40;refused("wrong-receiving-head");run["head_sha"]="a"*40
        page["jobs"][1]["id"]=1;refused("duplicate-current-job");page["jobs"][1]["id"]=2
        prepare["conclusion"]="failure";refused("failed-preparation");prepare["conclusion"]="success"
        artifact["workflow_run"]["id"]+=1;refused("foreign-prepared-artifact");artifact["workflow_run"]["id"]-=1
        artifact["expired"]=True;refused("expired-prepared-artifact");artifact["expired"]=False
        artifact["name"]="wrong";refused("wrong-prepared-artifact-name")
    finally:
        for key,value in original_environment.items():
            if value is None:
                os.environ.pop(key,None)
            else:
                os.environ[key]=value
    return dict(synthetic=True,queued_and_in_progress_aggregate_states_accepted=2,
                complete_negative_controls=controls)

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "literal Python -I -S -B retains every assertion")
    retained={}
    for name,pin in PINS.items():
        retained[ROOT/name]=read(ROOT/name,pin)
    own=Path(__file__).resolve()
    retained[own]=read(own)
    for path,(raw,_) in retained.items():
        if path.suffix==".py":
            ast.parse(raw,filename=str(path))
            compile(raw,str(path),"exec",dont_inherit=True,optimize=0)
    contract=json.loads(retained[HERE/"source-contract.json"][0])
    receiver=load(retained[HERE/"receive.py"][0],HERE/"receive.py","complete_original_log_part_source_control")
    need(receiver.CONTRACT_ID==fact(retained[HERE/"source-contract.json"][0]),"exact runtime contract literal")
    ledger=json.loads(retained[HERE/"source-edits.json"][0])
    need(ledger["schema"]=="heptatorch.complete-original-job-logs.parts-whole-source-inverses.v1"
         and len(ledger["records"])==1,"one whole immutable original receiver migration")
    for record in ledger["records"]:
        original=retained[ROOT/record["parent_path"]][0]
        current=retained[ROOT/record["path"]][0]
        need(original==record["original_source"].encode(),"physical complete parent source")
        whole(record,current)
        before,after=complete_definitions(original),complete_definitions(current)
        need({name:fact(body) for name,body in before.items()}==record["complete_original_definitions"],
             "all original lexical definitions including decorators and nested scopes")
        need({name:fact(body) for name,body in after.items()}==record["complete_current_definitions"],
             "all receiving lexical definitions including decorators and nested scopes")
        for name,expected in record["preserved_complete_definitions"].items():
            need(before[name]==after[name] and fact(after[name])==expected,"unchanged complete original helper: "+name)
    workflow_path=ROOT/contract["prepared_workflow"]
    workflow,workflow_stat=read(workflow_path)
    workflow_ledger_path=HERE/"workflow-edits.json"
    workflow_ledger_raw,workflow_ledger_stat=read(workflow_ledger_path)
    workflow_ledger=json.loads(workflow_ledger_raw)
    need(workflow_ledger["schema"]=="heptatorch.complete-original-job-logs.parts-workflow-inverses.v1"
         and len(workflow_ledger["records"])==1,"complete original workflow inverse")
    record=workflow_ledger["records"][0]
    need(record["parent_path"]==".github/workflows/hia-explicit2492-companion-diagnostic-parts.yml"
         and retained[ROOT/record["parent_path"]][0]==record["original_source"].encode(),"whole fixed workflow parent")
    whole(record,workflow)
    original_workflow=json.loads(retained[ROOT/".github/workflows/hia-complete-original-job-logs.yml"][0])
    script=original_workflow["jobs"]["capture"]["steps"][1]["run"]
    prefix="set -euo pipefail\npython3.12 -I -S -B - <<'PY'\n"
    need(script.startswith(prefix) and script.endswith("PY\n"),"entire original capture source gate wrapper")
    script=script[len(prefix):-len("PY\n")]
    need(fact(script.encode())==ORIGINAL_GATE,"whole original source/control script without omitted assertions")
    stdout=io.StringIO()
    with contextlib.redirect_stdout(stdout):
        exec(compile(script,"original-complete-capture-source-gate","exec",dont_inherit=True,optimize=0),
             {"__name__":"original_complete_capture_source_gate"})
    old_raw=stdout.getvalue()
    old_rows=[json.loads(line) for line in old_raw.splitlines() if line]
    need(len(old_rows)==1 and old_rows[0]["status"]=="PASS_COMPLETE_ORIGINAL_JOB_LOG_RECEIVER_SOURCES_AND_CONTROLS",
         "the whole original immutable capture gate actually completed")
    controls=source_controls(receiver,contract)
    metadata_controls=prepared_metadata_controls(receiver,contract)
    for path,(raw,physical) in retained.items():
        need(read(path)==(raw,physical),"every complete source remains unchanged through the gate")
    need(read(workflow_path)==(workflow,workflow_stat)
         and read(workflow_ledger_path)==(workflow_ledger_raw,workflow_ledger_stat),"entire workflow source before/after identity")
    report=dict(schema="heptatorch.complete-original-job-logs.parts-source-check.v1",
        status="PASS_COMPLETE_ORIGINAL_LOG_PART_SOURCES_AND_WHOLE_INVERSES",
        complete_files=len(retained),complete_sources={str(path.relative_to(ROOT)):fact(raw) for path,(raw,_) in retained.items()},
        complete_workflow=fact(workflow),complete_workflow_inverse=fact(workflow_ledger_raw),
        whole_original_gate_output=old_rows[0],whole_original_gate_stdout=old_raw,
        whole_original_definitions=len(ledger["records"][0]["complete_original_definitions"]),
        whole_current_definitions=len(ledger["records"][0]["complete_current_definitions"]),
        whole_preserved_helpers=len(ledger["records"][0]["preserved_complete_definitions"]),
        receiver_controls=controls,preparation_metadata_controls=metadata_controls,
        original_workflows_reexecuted=False,archived_code_executed=False,native_executed=False,
        actual_original_capture_artifact_read=False,original_failures_reclassified=False)
    need(report["complete_files"]==18,"complete fixed/current source census")
    print(json.dumps(report,sort_keys=True,allow_nan=False))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
