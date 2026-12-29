"""Prepare fresh SOURCE using the exact final proof expressions and bounded I/O."""
import argparse
import ast
import collections
import hashlib
import json
import os
from pathlib import Path
import re
import zlib

PARENT_MANIFEST={"bytes":14058,"sha256":"a404371bb917d547f1f17c334e7cd13891dee4077e986c605e7350dec9644558"}
PROGRAM={"bytes":5952,"sha256":"1dc642ee7b2ea1bd4db99294d49b395a5acc42f0a6ca9e730dfebe6f28952301"}
OLD_STAGE="source-owner-match-cache-39d4e389-v5"
NEW_STAGE="source-proof-pipeline-39d4e389-v6"
OLD_UNIT="heptatorch-r47-c188-"+OLD_STAGE+"-followupv2.service"
NEW_UNIT="heptatorch-r47-c188-"+NEW_STAGE+"-followupv2.service"

def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def enc(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def durable(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    assert path.read_bytes()==raw

def transform(before,output,program):
    assert pin(program)==PROGRAM
    after=dict(before)
    edits=[]
    def replace(name,old,new,count=1):
        text=after[name].decode()
        assert text.count(old)==count,(name,old[:80],text.count(old))
        positions=[]
        start=0
        for _ in range(count):
            at=text.index(old,start)
            positions.append(at)
            start=at+len(old)
        changed=text.replace(old,new)
        inverse=changed
        for index,at in reversed(list(enumerate(positions))):
            at+=index*(len(new)-len(old))
            assert inverse[at:at+len(new)]==new
            inverse=inverse[:at]+old+inverse[at+len(new):]
        assert inverse==text
        edits.append({"file":name,"before":pin(after[name]),"after":pin(changed.encode()),
                      "positions":positions,"old_utf8":old,"new_utf8":new})
        after[name]=changed.encode()
    def assignment(name,key,value):
        lines=re.findall(r"^"+key+r"=.*$",after[name].decode(),re.M)
        assert len(lines)==1
        replace(name,lines[0],key+"="+json.dumps(value,separators=(",",":")))
    for name,count in [("PHYSICAL_GATE_CHILD.py",1),("QUERY_GROUP_TASK.py",1),
                       ("FULL_SEMANTIC_CORE.py",2),("GRAPH_GROUP_CHILD.py",1),
                       ("RECORDED_BINDING_PRELUDE.py",1)]:
        replace(name,OLD_UNIT,NEW_UNIT,count)
    assignment("FULL_SEMANTIC_CORE.py","GRAPH_CHILD",pin(after["GRAPH_GROUP_CHILD.py"]))
    for key,name in [("FULL_CORE","FULL_SEMANTIC_CORE.py"),("QUERY_TASK","QUERY_GROUP_TASK.py"),
                     ("RECORDED_PRELUDE","RECORDED_BINDING_PRELUDE.py"),
                     ("PHYSICAL_GATE_CHILD","PHYSICAL_GATE_CHILD.py")]:
        assignment("SOURCE.py",key,pin(after[name]))
    replace("SOURCE.py","from pathlib import Path\n",
            "from pathlib import Path\nFINAL_PROOF_WRITES="+json.dumps(PROGRAM,separators=(",",":"))+"\n")
    # These are the original independent 110 candidate writes and their full readbacks.
    replace("SOURCE.py","ThreadPoolExecutor(max_workers=4)","ThreadPoolExecutor(max_workers=8)")
    text=after["SOURCE.py"].decode()
    tree=ast.parse(text)
    candidates=[node for node in ast.walk(tree) if isinstance(node,ast.Assign)
                and len(node.targets)==1 and isinstance(node.targets[0],ast.Name)
                and node.targets[0].id=="proof_rows"]
    assert len(candidates)==1 and isinstance(candidates[0].value,ast.Dict)
    node=candidates[0]
    lines=text.splitlines(keepends=True)
    original="".join(lines[node.lineno-1:node.end_lineno])
    assert original.startswith("  proof_rows={\n") and original.endswith("\n")
    replacement=(
        '  pipeline_path=own/"FINAL_PROOF_WRITES.py"\n'
        '  pipeline_program=read(pipeline_path,FINAL_PROOF_WRITES)\n'
        '  Pipeline=types.ModuleType("_complete_final_proof_io_overlap");Pipeline.__file__=str(pipeline_path)\n'
        '  exec(compile(pipeline_program,Pipeline.__file__,"exec"),Pipeline.__dict__)\n'
        '  proof_writer=Pipeline.FinalProofWrites(globals(),enc)\n'
        '  with proof_writer:\n'
        +"".join(" "+line for line in original.splitlines(keepends=True))+
        '  proof_rows=proof_writer.resolve(proof_rows)\n'
        '  pipeline_info=proof_writer.info()\n'
        '  need(pipeline_info["all_writes_joined"]is True and pipeline_info["original_put_binding_restored"]is True and pipeline_info["distinct_outputs"]==6 and pipeline_info["maximum_observed_pending_payload_bytes"]<=16777216,"all six original final proof writes joined within payload bound")\n'
        '  need(read(pipeline_path,FINAL_PROOF_WRITES)==pipeline_program,"entire final proof I/O overlap control unchanged")\n'
        '  R["final_proof_io_overlap"]=dict(program=FINAL_PROOF_WRITES,actual=pipeline_info)\n'
        '  mark("all_complete_final_proof_writes_joined")\n')
    replace("SOURCE.py",original,replacement)
    inputs=json.loads(after["RUN_SOURCE_INPUTS.json"])
    old_output,old_script=inputs["proposal_output"],inputs["stage"]["command"][4]
    inputs["actual_output"]=str(output/"actual")
    inputs["proposal_output"]=str(output/"proposal")
    inputs["stage"]["name"],inputs["stage"]["unit"]=NEW_STAGE,NEW_UNIT
    inputs["stage"]["command"]=[str(output/"controls/SOURCE.py") if x==old_script else
                                str(output/"proposal") if x==old_output else x
                                for x in inputs["stage"]["command"]]
    assert inputs["stage"]["timeout_seconds"]==180
    assert inputs["stage"]["memory_max_bytes"]==2147483648
    replace("RUN_SOURCE_INPUTS.json",after["RUN_SOURCE_INPUTS.json"].decode(),enc(inputs).decode())
    after["FINAL_PROOF_WRITES.py"]=program
    return after,edits

def assertions(raw):
    tree=ast.parse(raw.decode().replace(NEW_UNIT,OLD_UNIT))
    return collections.Counter(ast.dump(node,include_attributes=False) for node in ast.walk(tree)
                               if isinstance(node,ast.Call) and isinstance(node.func,ast.Name)
                               and node.func.id=="need")

def verify(before,after,edits):
    inverse={name:after[name] for name in before}
    for edit in reversed(edits):
        name=edit["file"]
        assert pin(inverse[name])==edit["after"]
        text,old,new=inverse[name].decode(),edit["old_utf8"],edit["new_utf8"]
        for index,at in reversed(list(enumerate(edit["positions"]))):
            at+=index*(len(new)-len(old))
            assert text[at:at+len(new)]==new
            text=text[:at]+old+text[at+len(new):]
        inverse[name]=text.encode()
        assert pin(inverse[name])==edit["before"]
    assert inverse==before
    counts={}
    for name in ("SOURCE.py","PHYSICAL_GATE_CHILD.py","FULL_SEMANTIC_CORE.py",
                 "QUERY_GROUP_TASK.py","GRAPH_GROUP_CHILD.py",
                 "RECORDED_BINDING_PRELUDE.py","RUN_SOURCE.py"):
        a,b=assertions(before[name]),assertions(after[name])
        assert not a-b
        counts[name]={"before_occurrences":sum(a.values()),"after_occurrences":sum(b.values())}
    assert sum(row["before_occurrences"] for row in counts.values())==369
    assert sum(row["after_occurrences"] for row in counts.values())==371
    def functions(raw,names):
        return {node.name:ast.dump(node,include_attributes=False)
                for node in ast.walk(ast.parse(raw))
                if isinstance(node,ast.FunctionDef) and node.name in names}
    assert functions(before["SOURCE.py"],{"put","packed","enc","read","put_pair"})==functions(
        after["SOURCE.py"],{"put","packed","enc","read","put_pair"})
    def proof_dict(raw):
        nodes=[node.value for node in ast.walk(ast.parse(raw)) if isinstance(node,ast.Assign)
               and len(node.targets)==1 and isinstance(node.targets[0],ast.Name)
               and node.targets[0].id=="proof_rows" and isinstance(node.value,ast.Dict)]
        assert len(nodes)==1
        return ast.dump(nodes[0],include_attributes=False)
    assert proof_dict(before["SOURCE.py"])==proof_dict(after["SOURCE.py"])
    for name in ("RUN_SOURCE.py","ORIGINAL_SOURCE_SUPERVISOR.py",
                 "OWNER_MATCH_CACHE.py","OWNER_MATCH_CACHE_VM.py"):
        assert before[name]==after[name]
    for name,raw in after.items():
        if name.endswith(".py"):
            ast.parse(raw)
    return counts

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--original",type=Path,required=True)
    parser.add_argument("--program",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    manifest_raw=(args.original/"CONTROL_MANIFEST.json").read_bytes()
    assert pin(manifest_raw)==PARENT_MANIFEST
    manifest=json.loads(manifest_raw)
    assert {p.relative_to(args.original).as_posix() for p in args.original.rglob("*")
            if p.is_file()}==set(manifest["files"])|{"CONTROL_MANIFEST.json"}
    assert all(not p.is_symlink() for p in args.original.rglob("*"))
    before={name:(args.original/name).read_bytes() for name in manifest["files"]}
    assert all(pin(raw)==manifest["files"][name] for name,raw in before.items())
    program=args.program.read_bytes()
    assert pin(program)==PROGRAM
    after,edits=transform(before,args.output,program)
    counts=verify(before,after,edits)
    changed={name:{"before":pin(before[name]),"after":pin(after[name])}
             for name in before if before[name]!=after[name]}
    relation={
        "schema":"r47.source-proof-pipeline.complete-control-inverse.v6",
        "original_manifest":PARENT_MANIFEST,"changes":changed,
        "sequential_exact_edits":edits,"complete_inverse_equal":True,
        "original_assertions_retained":counts,
        "original_encoder_writer_compressor_readback_AST_unchanged":True,
        "exact_original_final_proof_dictionary_AST_unchanged":True,
        "original_postcheck_runner_and_supervisor_unchanged":True,
        "original_model_files_and_cached_VM_controls_unchanged":True,
        "HIA_source_changes":False,"full_SOURCE_admission":None}
    after["CONTROL_PROOF_PIPELINE_INVERSE_V6.json.zlib"]=zlib.compress(enc(relation),9)
    after["PARENT_CONTROL_MANIFEST_V5.json"]=manifest_raw
    schedule={
        "schema":"r47.source-proof-pipeline.schedule.v6",
        "source_execution_required":True,
        "source_budget":{"timeout_seconds":180,"memory_max_bytes":2147483648},
        "all_original_assertions_retained":True,
        "all_original_populations_retained":True,
        "new_processes":0,
        "HIA_source_changes":False,
        "initial_independent_candidate_write_workers":{"before":4,"after":8},
        "final_proof_write_workers":2,
        "maximum_pending_payload_bytes":16777216,
        "json_encoding_compression_roundtrip_sequential":True,
        "all_original_fsync_and_full_readback_calls_retained":True,
        "model_result_cache":False,"full_SOURCE_admission":None}
    after["CONTROL_PROOF_PIPELINE_SCHEDULE_V6.json"]=enc(schedule)
    args.output.mkdir(parents=True,exist_ok=False)
    controls=args.output/"controls"
    controls.mkdir()
    for name,raw in after.items():
        durable(controls/name,raw)
    new_manifest=dict(manifest)
    new_manifest.update(schema="r47.source-proof-pipeline.control-manifest.v6",
                        parent_control_manifest=PARENT_MANIFEST,
                        final_proof_io_overlap=PROGRAM,source_executed=False)
    new_manifest["files"]={name:pin(raw) for name,raw in sorted(after.items())}
    durable(controls/"CONTROL_MANIFEST.json",enc(new_manifest))
    assert all((args.original/name).read_bytes()==raw for name,raw in before.items())
    assert (args.original/"CONTROL_MANIFEST.json").read_bytes()==manifest_raw
    assert args.program.read_bytes()==program
    report={
        "status":"PASS_SOURCE_PROOF_PIPELINE_PREPARATION_ONLY",
        "original":str(args.original),"output":str(args.output),
        "input_file_count":len(before)+1,"output_file_count":len(after)+1,
        "edits":len(edits),"changes":changed,
        "original_assertions_retained":counts,
        "control_manifest":pin((controls/"CONTROL_MANIFEST.json").read_bytes()),
        "full_SOURCE_admission":None}
    durable(args.output/"PREPARE_RESULT.json",enc(report))
    print(json.dumps(report,sort_keys=True))

if __name__=="__main__":
    main()
