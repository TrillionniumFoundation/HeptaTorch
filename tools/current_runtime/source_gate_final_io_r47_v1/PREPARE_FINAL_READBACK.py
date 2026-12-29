"""Preserve every original assertion while overlapping independent final I/O."""
import argparse, ast, collections, hashlib, json, os, types, zlib
from pathlib import Path
BASE=Path("/home/qian-qi/HeptaTorch-work")
PARENT_PREPARER=BASE/"r47-source-proof-pipeline-39d4e389-v6-prepare.py"
PREPARER_PIN={"bytes":12431,"sha256":"1b5966c26350ac5b17559fe29d916ef919e58de97490826ba4980728ed1dd94c"}
PARENT_MANIFEST={"bytes":14808,"sha256":"3de9b135c50d61dc8a73a5bf64f2b2a19588c4ff8d034da57bff4ee97a714b94"}
OLD_STAGE="source-proof-pipeline-39d4e389-v6"
NEW_STAGE="source-final-readback-39d4e389-v7"
OLD_UNIT="heptatorch-r47-c188-"+OLD_STAGE+"-followupv2.service"
NEW_UNIT="heptatorch-r47-c188-"+NEW_STAGE+"-followupv2.service"
def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
PARENT_RAW=PARENT_PREPARER.read_bytes()
assert pin(PARENT_RAW)==PREPARER_PIN
M=types.ModuleType("_exact_parent_preparer");M.__file__=str(PARENT_PREPARER)
exec(compile(PARENT_RAW,M.__file__,"exec"),M.__dict__)
M.OLD_UNIT,M.NEW_UNIT=OLD_UNIT,NEW_UNIT
enc,durable=M.enc,M.durable

HELPERS='''def parallel_record_calls(*calls):
 need(2<=len(calls)<=3,"two or three independent complete records")
 with concurrent.futures.ThreadPoolExecutor(max_workers=len(calls))as pool:
  futures=[pool.submit(call)for call in calls]
  return tuple(future.result()for future in futures)
def parallel_final_readback(function,rows):
 with concurrent.futures.ThreadPoolExecutor(max_workers=8)as pool:
  for result in pool.map(function,rows):
   need(result is None,"final readback tasks retain no complete byte buffers")
'''

def transform(before,output):
    after=dict(before);edits=[]
    def replace(name,old,new,count=1):
        text=after[name].decode()
        assert text.count(old)==count,(name,old[:80],text.count(old))
        positions=[];start=0
        for _ in range(count):
            at=text.index(old,start);positions.append(at);start=at+len(old)
        changed=text.replace(old,new);inverse=changed
        for index,at in reversed(list(enumerate(positions))):
            at+=index*(len(new)-len(old))
            assert inverse[at:at+len(new)]==new
            inverse=inverse[:at]+old+inverse[at+len(new):]
        assert inverse==text
        edits.append({"file":name,"before":pin(after[name]),"after":pin(changed.encode()),
                      "positions":positions,"old_utf8":old,"new_utf8":new})
        after[name]=changed.encode()
    def assignment(name,key,value):
        lines=[line for line in after[name].decode().splitlines() if line.startswith(key+"=")]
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
    replace("SOURCE.py","def packed(p,value):\n",HELPERS+"def packed(p,value):\n")
    for names in (("obligation_pin","scope_pin"),
                  ("core_result_pin","core_input_pin","core_contract_pin"),
                  ("query_result_pin","query_actual_pin")):
        text=after["SOURCE.py"].decode();tree=ast.parse(text);nodes=[]
        for name in names:
            found=[node for node in ast.walk(tree) if isinstance(node,ast.Assign)
                   and len(node.targets)==1 and isinstance(node.targets[0],ast.Name)
                   and node.targets[0].id==name]
            assert len(found)==1
            node=found[0]
            assert isinstance(node.value,ast.Call) and isinstance(node.value.func,ast.Name)
            assert node.value.func.id=="put"
            nodes.append(node)
        first,last=min(n.lineno for n in nodes),max(n.end_lineno for n in nodes)
        old="".join(text.splitlines(keepends=True)[first-1:last])
        assert len(ast.parse("\n".join(line[2:] for line in old.splitlines())).body)==len(names)
        new="  "+",".join(names)+"=parallel_record_calls("+",".join(
            "lambda:"+ast.get_source_segment(text,node.value) for node in nodes)+")\n"
        replace("SOURCE.py",old,new)
    rows=[
        ("core","n,b","core_fixed.items()",
         'need(read(core_root/relative(n),core_config["files"][n])==b,"all complete original model and population bytes unchanged")'),
        ("query","n,b","query_fixed.items()",
         'need(read(query_root/relative(n),query_input["files"][n])==b,"all163 complete original query inputs unchanged")'),
        ("view","n,bb","view_fixed.items()",
         'need(read(view_root/relative(n),view_input["files"][n])==bb,"all complete view inputs unchanged")'),
        ("seen","path,p","seen.items()",'read(path,p)'),
        ("historical","name,row",'obligation["historical_source_evidence"].items()',
         'need(read(here/relative(row["file"]),row)==historical[name],"complete original semantic SOURCE evidence unchanged")'),
        ("component","n,b","blobs.items()",
         'need(read(package/relative(n))==b,"all28 original component files unchanged")')]
    for label,variables,items,body in rows:
        old="  for "+variables+" in "+items+":"+body+"\n"
        name="_final_read_"+label
        new="  def "+name+"(item):\n   "+variables+"=item;"+body+"\n"
        new+="  parallel_final_readback("+name+","+items+")\n"
        replace("SOURCE.py",old,new)
    old='   for n,r in after_rows[g].items():need(read(r["path"],r)==joint["after"][g][n],"complete110 final readback")\n'
    new=('   def _final_read_output(item):\n'
         '    n,r=item;need(read(r["path"],r)==joint["after"][g][n],"complete110 final readback")\n'
         '   parallel_final_readback(_final_read_output,after_rows[g].items())\n')
    replace("SOURCE.py",old,new)
    replace("SOURCE.py",'  index_pin=put(out/"STATIC_SOURCE_INDEX.json",index);',
            '  R["final_readback_schedule"]=dict(workers=8,retained_result_byte_buffers=False,original_read_and_assertion_calls_unchanged=True,metadata_write_groups=[2,3,2],new_processes=0)\n'
            '  mark("all_complete_final_input_output_readbacks_done")\n'
            '  index_pin=put(out/"STATIC_SOURCE_INDEX.json",index);')
    inputs=json.loads(after["RUN_SOURCE_INPUTS.json"])
    old_output,old_script=inputs["proposal_output"],inputs["stage"]["command"][4]
    inputs["actual_output"]=str(output/"actual");inputs["proposal_output"]=str(output/"proposal")
    inputs["stage"]["name"],inputs["stage"]["unit"]=NEW_STAGE,NEW_UNIT
    inputs["stage"]["command"]=[str(output/"controls/SOURCE.py") if x==old_script else
                                str(output/"proposal") if x==old_output else x
                                for x in inputs["stage"]["command"]]
    assert inputs["stage"]["timeout_seconds"]==180
    assert inputs["stage"]["memory_max_bytes"]==2147483648
    replace("RUN_SOURCE_INPUTS.json",after["RUN_SOURCE_INPUTS.json"].decode(),enc(inputs).decode())
    return after,edits

def calls(raw,name):
    return collections.Counter(ast.dump(node,include_attributes=False) for node in ast.walk(ast.parse(raw))
                               if isinstance(node,ast.Call) and isinstance(node.func,ast.Name)
                               and node.func.id==name)
def verify(before,after,edits):
    inverse={name:after[name] for name in before}
    for edit in reversed(edits):
        name=edit["file"];assert pin(inverse[name])==edit["after"]
        text,old,new=inverse[name].decode(),edit["old_utf8"],edit["new_utf8"]
        for index,at in reversed(list(enumerate(edit["positions"]))):
            at+=index*(len(new)-len(old));assert text[at:at+len(new)]==new
            text=text[:at]+old+text[at+len(new):]
        inverse[name]=text.encode();assert pin(inverse[name])==edit["before"]
    assert inverse==before
    counts={}
    for name in ("SOURCE.py","PHYSICAL_GATE_CHILD.py","FULL_SEMANTIC_CORE.py",
                 "QUERY_GROUP_TASK.py","GRAPH_GROUP_CHILD.py","RECORDED_BINDING_PRELUDE.py","RUN_SOURCE.py"):
        a,b=M.assertions(before[name]),M.assertions(after[name]);assert not a-b
        counts[name]={"before_occurrences":sum(a.values()),"after_occurrences":sum(b.values())}
    assert sum(v["before_occurrences"] for v in counts.values())==371
    assert sum(v["after_occurrences"] for v in counts.values())==373
    for name in ("put","read"):
        assert calls(before["SOURCE.py"],name)==calls(after["SOURCE.py"],name)
    def functions(raw):
        return {node.name:ast.dump(node,include_attributes=False) for node in ast.walk(ast.parse(raw))
                if isinstance(node,ast.FunctionDef) and node.name in {"put","packed","read","enc","put_pair"}}
    assert functions(before["SOURCE.py"])==functions(after["SOURCE.py"])
    def proof(raw):
        result=[node.value for node in ast.walk(ast.parse(raw)) if isinstance(node,ast.Assign)
                and len(node.targets)==1 and isinstance(node.targets[0],ast.Name)
                and node.targets[0].id=="proof_rows" and isinstance(node.value,ast.Dict)]
        assert len(result)==1
        return ast.dump(result[0],include_attributes=False)
    assert proof(before["SOURCE.py"])==proof(after["SOURCE.py"])
    for name in ("RUN_SOURCE.py","ORIGINAL_SOURCE_SUPERVISOR.py",
                 "OWNER_MATCH_CACHE.py","OWNER_MATCH_CACHE_VM.py","FINAL_PROOF_WRITES.py"):
        assert before[name]==after[name]
    for name,raw in after.items():
        if name.endswith(".py"):ast.parse(raw)
    return counts

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--original",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True);args=parser.parse_args()
    original=(args.original/"CONTROL_MANIFEST.json").read_bytes()
    assert pin(original)==PARENT_MANIFEST
    manifest=json.loads(original)
    assert {p.relative_to(args.original).as_posix() for p in args.original.rglob("*")
            if p.is_file()}==set(manifest["files"])|{"CONTROL_MANIFEST.json"}
    assert all(not p.is_symlink() for p in args.original.rglob("*"))
    before={name:(args.original/name).read_bytes() for name in manifest["files"]}
    assert all(pin(raw)==manifest["files"][name] for name,raw in before.items())
    after,edits=transform(before,args.output);counts=verify(before,after,edits)
    changed={name:{"before":pin(before[name]),"after":pin(after[name])}
             for name in before if before[name]!=after[name]}
    relation={"schema":"r47.source-final-readback.complete-control-inverse.v7",
              "parent_manifest":PARENT_MANIFEST,"changes":changed,"sequential_exact_edits":edits,
              "complete_inverse_equal":True,"original_assertions_retained":counts,
              "every_original_SOURCE_read_and_put_call_AST_retained":True,
              "original_encoder_writer_compressor_readback_AST_unchanged":True,
              "exact_original_final_proof_dictionary_AST_unchanged":True,
              "all_original_models_populations_limits_and_supervisor_retained":True,
              "HIA_source_changes":False,"full_SOURCE_admission":None}
    after["CONTROL_FINAL_READBACK_INVERSE_V7.json.zlib"]=zlib.compress(enc(relation),9)
    after["PARENT_CONTROL_MANIFEST_V6.json"]=original
    after["PARENT_PREPARER_V6.py"]=PARENT_RAW
    schedule={"schema":"r47.source-final-readback.schedule.v7",
              "source_budget":{"timeout_seconds":180,"memory_max_bytes":2147483648},
              "initial_candidate_write_workers":8,"final_proof_write_workers":2,
              "final_proof_maximum_pending_payload_bytes":16777216,
              "independent_metadata_write_groups":[2,3,2],
              "final_readback_workers":8,"readback_tasks_return_no_buffers":True,
              "original_per_file_read_and_equality_checks_retained":True,
              "model_result_cache":False,"new_processes":0,"HIA_source_changes":False,
              "source_execution_required":True,"full_SOURCE_admission":None}
    after["CONTROL_FINAL_READBACK_SCHEDULE_V7.json"]=enc(schedule)
    args.output.mkdir(parents=True,exist_ok=False);controls=args.output/"controls";controls.mkdir()
    for name,raw in after.items():durable(controls/name,raw)
    new_manifest=dict(manifest)
    new_manifest.update(schema="r47.source-final-readback.control-manifest.v7",
                        parent_control_manifest=PARENT_MANIFEST,source_executed=False)
    new_manifest["files"]={name:pin(raw) for name,raw in sorted(after.items())}
    durable(controls/"CONTROL_MANIFEST.json",enc(new_manifest))
    assert all((args.original/name).read_bytes()==raw for name,raw in before.items())
    assert (args.original/"CONTROL_MANIFEST.json").read_bytes()==original
    assert PARENT_PREPARER.read_bytes()==PARENT_RAW
    report={"status":"PASS_SOURCE_FINAL_READBACK_PREPARATION_ONLY","output":str(args.output),
            "input_file_count":len(before)+1,"output_file_count":len(after)+1,
            "edits":len(edits),"changes":changed,"original_assertions_retained":counts,
            "control_manifest":pin((controls/"CONTROL_MANIFEST.json").read_bytes()),
            "full_SOURCE_admission":None}
    durable(args.output/"PREPARE_RESULT.json",enc(report));print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
