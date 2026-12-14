#!/usr/bin/env python3
"""Reexecute all fixed fill48 semantic and original installation-custody readers."""
import argparse
import hashlib
from pathlib import Path
import shutil
import sys
import traceback
import types

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
COMMON=ROOT/"tests/rankn_combined_float_v1/suite.py"
COMMON_SHA="2d8af23c61e22d206ad29bead60fd7c2a317c958045130d2ec53319e9ec9b57a"
raw=COMMON.read_bytes()
if hashlib.sha256(raw).hexdigest()!=COMMON_SHA:raise AssertionError("complete fixed pure reader helpers")
q=types.ModuleType("fill_fixed_pure_helpers");q.__file__=str(COMMON)
exec(compile(raw,str(COMMON),"exec"),q.__dict__)
INPUTS=HERE/"reference_inputs"
CUSTODY_SHA="14e3d24a12667b6de35c07da2972249b17186c85520603396e1ebb0852b70b03"
PROCESS_PATH=ROOT/"tests/current_runtime_process.py"
PROCESS_SHA="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
ANCHOR_PATH=ROOT/"compatibility/pytorch-official-wheel-members.json"
ANCHOR_SHA="0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0"
PINS={
 "reference151e2.json":(4271434,"3480067dff678ef8d59b90137f4807c37b9580ab4f16a326555eda0ad0bff21d"),
 "transport153cb.json":(2166473,"b654c8fd0973a9c28ca7555b4ad5dc7f0621dfcc09352d79d36505122d5d88ff"),
 "complete-custody-root.json":(16431,"8d5b76b01f68d30ad18624f0768ec9e6dbd08e9e42b407b4030d1397f23ff6d8"),
 "bounded-codec.js":(5252,"ad4b5882a3e4b239070c84716e33afc2cdf7d3141d67de553a55dba20e47c342"),
 "prior-semantic-closure.json":(6946,"f2b7ef0048a018dd002efef7857c0f96266c6cfcdbc009f44cc615f01b6eaa5a")
}


def identity(path):
    raw=q.read(path)
    return dict(bytes=len(raw),sha256=q.sha(raw))


def stream_identity(path):
    digest=hashlib.sha256();count=0
    before=path.stat()
    with path.open("rb") as stream:
        for block in iter(lambda:stream.read(1<<20),b""):
            digest.update(block);count+=len(block)
    after=path.stat()
    fields=("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")
    q.need(all(getattr(before,k)==getattr(after,k) for k in fields) and count==before.st_size,
           "stable complete actual interpreter executable")
    return dict(path=str(path),bytes=count,sha256=digest.hexdigest())


def fixed():
    for name,(size,digest) in PINS.items():
        q.need(len(q.read(INPUTS/name,digest))==size,"complete original reference input extent")
    q.read(HERE/"custody.js",CUSTODY_SHA)
    q.need(len(q.read(ANCHOR_PATH,ANCHOR_SHA))==2227036,"complete original official member anchor")
    q.read(PROCESS_PATH,PROCESS_SHA)
    return q.document(q.read(INPUTS/"reference151e2.json",PINS["reference151e2.json"][1]))


def source_paths():
    return sorted([HERE/"reference.py",HERE/"custody.js",COMMON,PROCESS_PATH,ANCHOR_PATH,
                   *(INPUTS/name for name in PINS)])


def sources(output,previous=None):
    result={}
    for path in source_paths():
        name=str(path.relative_to(ROOT));raw=q.read(path)
        result[name]=dict(bytes=len(raw),sha256=q.sha(raw))
        destination=output/"producer"/name
        if previous is None:
            destination.parent.mkdir(parents=True,exist_ok=True)
            destination.open("xb").write(raw)
        else:
            q.need(name in previous and result[name]==previous[name]
                   and q.read(destination)==raw,"all complete custody producer source bytes unchanged")
    q.need(previous is None or set(previous)==set(result),"complete custody source set")
    return result


def process_ok(result,command):
    q.need(result["argv"]==command and result["exit_code"]==0 and result["stdout_EOF"] is True
           and result["stderr_EOF"] is True and result["stderr_bytes"]==0
           and result["forced_cleanup"] is False and not result.get("timed_out",False)
           and not result["cleanup_errors"] and not result["running_descendants_after_cleanup"],
           "complete original reader process, exit and both EOF")


def capture(supervisor,command,output):
    output.mkdir()
    result=supervisor.execute(command,output,180,cwd=ROOT)
    process_ok(result,command)
    return result


def process_record(directory,expected,command):
    q.need(identity(directory/"runner.json")==expected,"whole retained process receipt")
    result=q.document(q.read(directory/"runner.json"));process_ok(result,command)
    for stream in ("stdout","stderr"):
        q.need(identity(directory/("runner."+stream))==dict(bytes=result[stream+"_bytes"],
               sha256=result[stream+"_sha256"]),"all raw original reader streams consumed")
    return result


def reference_bodies(output,complete):
    value=q.document(complete["verification_input"]["text"])
    root=q.document(q.read(INPUTS/"complete-custody-root.json"))
    bodies={};original=output/"custody/original"
    for entry in value["full_body_manifest"]:
        raw=q.read(original/entry["name"],entry["sha256"])
        q.need(len(raw)==entry["bytes"] and
               hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==entry["git_blob_sha1"],
               "all ten full original semantic/provenance bodies")
        bodies[entry["name"]]=dict(bytes=len(raw),sha256=q.sha(raw))
    tables=root["reconstructed_tables"]
    q.need(len(tables)==2 and [r["role"] for r in tables]==["Before","After"],"two complete original installation tables")
    for entry in tables:
        name="reference-capsule/installed-"+entry["role"].lower()+".json"
        raw=q.read(original/name,entry["sha256"])
        q.need(len(raw)==entry["bytes"] and
               hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==entry["computed_git_blob_sha1"],
               "entire original installation table extent and identity")
        bodies[name]=dict(bytes=len(raw),sha256=q.sha(raw))
    q.need({str(p.relative_to(original)) for p in original.rglob("*") if p.is_file()}==set(bodies),
           "exact complete twelve original reference bodies")
    return bodies


def embedded(complete,name,destination):
    entry=complete[name];raw=entry["text"].encode()
    q.need(len(raw)==entry["bytes"] and q.sha(raw)==entry["sha256"]
           and hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==entry["git_blob_sha1"],
           "complete embedded original "+name)
    destination.open("xb").write(raw)


def verify_custody_report(path):
    value=q.document(q.read(path))
    root=q.document(q.read(INPUTS/"complete-custody-root.json"))
    q.need(value["schema"]=="heptatorch.clone-fill.complete-historical-custody-replay.v1"
           and value["status"]=="PASS_ALL_ORIGINAL_FILL48_CUSTODY_AND_SEMANTIC_RECORDS_REEXECUTED",
           "actual original complete-custody replay")
    for key,original in (("transport","transport_report"),("bodies","original_body_report"),("custody","custody_report")):
        q.need(value[key]==root[original],"all unchanged original custody predicates: "+key)
    q.need(value["all_original_function_source_strings_unchanged"] is True
           and value["all_three_original_validator_functions_executed_here"] is True
           and value["complete_original_python_checker_report_checked_here"] is True
           and value["official_installation_members_validated_each"]==12567
           and value["original_reference_collected_again"] is False
           and value["new_torch_or_native_execution"] is False
           and value["full_native_fill48_qualification"] is False,
           "explicit historical complete-custody scope")
    q.need(value["outer_reader_sha256"]==CUSTODY_SHA
           and value["bounded_codec_sha256"]==PINS["bounded-codec.js"][1]
           and value["actual_checker_report_sha256"]=="9659d6cb7695c96abba04e3ca6a264e1a32d1286206c6870ed395cc5d5647ed7",
           "actual fixed reader and fresh original checker result")
    q.need(value["fixed_original_validator_source_sha256"]==
           {name:q.sha(root[name].encode()) for name in
            ("root_transport_decoder","root_original_body_decoder","root_custody_validator")},
           "all original validator source identities")
    return value


def prepare(args):
    complete=fixed();output=args.output.resolve()
    output.mkdir(parents=True,exist_ok=False)
    inventory=sources(output)
    python=Path(sys.executable).resolve(strict=True)
    selected=args.node or shutil.which("node")
    q.need(selected is not None,"available actual Node executable")
    node=Path(selected).resolve(strict=True)
    tools={"python":stream_identity(python),"node":stream_identity(node)}
    original=output/"original-check";original.mkdir()
    embedded(complete,"local_verifier",original/"verify.py")
    embedded(complete,"verification_input",original/"verification-input.json")
    commands={
      "semantic":[str(python),"-I","-S","-B",str(original/"verify.py")],
      "custody":[str(node),str(HERE/"custody.js"),str(output/"custody"),str(original/"verification-report.json")]
    }
    q.save(output/"inputs.json",dict(schema="heptatorch.clone-fill.reference-inputs.v1",
        source_files=inventory,commands=commands,actual_executables=tools,
        original_reference_recollected=False,current_private_prefix_scanned=False))
    supervisor=q.load(PROCESS_PATH,"fill_original_process_supervisor",PROCESS_SHA)
    try:
        capture(supervisor,commands["semantic"],output/"semantic-process")
        q.need(q.read(original/"verification-report.json")==complete["local_verification_report"]["text"].encode(),
               "entire original semantic report reproduced byte-for-byte")
        capture(supervisor,commands["custody"],output/"custody-process")
        custody=verify_custody_report(output/"custody/report.json")
        bodies=reference_bodies(output,complete)
        q.need(sources(output,inventory)==inventory and
               stream_identity(python)==tools["python"] and stream_identity(node)==tools["node"],
               "all actual producer files and interpreter executables unchanged")
        report=dict(schema="heptatorch.clone-fill.complete-reference-replay.v1",
            status="PASS_COMPLETE_FIXED48_REFERENCE_RECORDS_AND_FULL_ORIGINAL_CUSTODY",
            cases=48,fill_calls=112,snapshots=1568,reference_successes=107,reference_refusals=5,
            official_installation_members_each=12567,official_payload_bytes_each=751277549,
            inputs=identity(output/"inputs.json"),producer_sources=inventory,
            original_semantic_report=identity(original/"verification-report.json"),
            complete_custody_report=identity(output/"custody/report.json"),
            semantic_process=identity(output/"semantic-process/runner.json"),
            custody_process=identity(output/"custody-process/runner.json"),original_bodies=bodies,
            complete_original_python_checker_executed_here=True,
            original_reference_collected_again=False,current_private_prefix_scanned=False,
            new_torch_or_native_execution=False,full_native_fill48_qualification=False,
            full_pytorch_rewrite_complete=False)
        q.save(output/"report.json",report)
        return report
    except BaseException:
        q.save(output/"failure.json",dict(status="FAIL_COMPLETE_REFERENCE_REPLAY",traceback=traceback.format_exc()))
        raise


def verify(output):
    output=Path(output).resolve(strict=True);complete=fixed()
    report=q.document(q.read(output/"report.json"))
    q.need(report["schema"]=="heptatorch.clone-fill.complete-reference-replay.v1"
           and report["status"]=="PASS_COMPLETE_FIXED48_REFERENCE_RECORDS_AND_FULL_ORIGINAL_CUSTODY"
           and (report["cases"],report["fill_calls"],report["snapshots"])==(48,112,1568),
           "complete fixed original reference census")
    q.need(identity(output/"inputs.json")==report["inputs"],"entire retained producer input")
    entry=q.document(q.read(output/"inputs.json"))
    q.need(entry["source_files"]==report["producer_sources"],"whole reference source inventory")
    sources(output,report["producer_sources"])
    for kind,name in (("semantic","semantic_process"),("custody","custody_process")):
        process_record(output/(kind+"-process"),report[name],entry["commands"][kind])
    for name,file in (("local_verifier","verify.py"),("verification_input","verification-input.json"),
                      ("local_verification_report","verification-report.json")):
        q.need(q.read(output/"original-check"/file)==complete[name]["text"].encode(),
               "all retained whole original Python checker input and output")
    q.need(identity(output/"original-check/verification-report.json")==report["original_semantic_report"]
           and identity(output/"custody/report.json")==report["complete_custody_report"],
           "whole original checker and full custody reports")
    verify_custody_report(output/"custody/report.json")
    q.need(reference_bodies(output,complete)==report["original_bodies"],"all twelve complete original bodies")
    bodies=output/"custody/original"
    candidates=list(bodies.rglob("observations.jsonl"))
    q.need(len(candidates)==1,"one complete original fill48 record stream")
    rows=[q.document(line) for line in q.read(candidates[0]).splitlines()]
    q.need(len(rows)==48 and [row["spec"]["index"] for row in rows]==list(range(48))
           and sum(len(row["fill_steps"]) for row in rows)==112,
           "all original rows and every fill call retained")
    return report,rows


def main():
    q.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
           "isolated complete reference reader with all assertions enabled")
    parser=argparse.ArgumentParser()
    sub=parser.add_subparsers(dest="mode",required=True)
    p=sub.add_parser("prepare");p.add_argument("--output",type=Path,required=True);p.add_argument("--node")
    p=sub.add_parser("verify");p.add_argument("--reference",type=Path,required=True)
    args=parser.parse_args()
    result=prepare(args) if args.mode=="prepare" else verify(args.reference)[0]
    print(q.json.dumps(result,sort_keys=True))


if __name__=="__main__":main()
