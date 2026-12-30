#!/usr/bin/env python3
"""Independent, local-only review of the fixed complete110 materializer."""
import ast
import base64
import copy
import hashlib
import json
from pathlib import Path
import resource
import signal
import tarfile
import types
import zlib

BASE=Path("/workspace/scratch/d5c0a953b5f8/sgd-original3043-performance-audit-v1")
INPUT=BASE/"integration"
OUT=Path("/workspace/scratch/d5c0a953b5f8/matching-native-timeout-archive-v1/source110-independent-v2")
ARCHIVE=Path("/workspace/scratch/d5c0a953b5f8/type54-static/SOURCE.tar.xz")
def need(x,m):
    if not x: raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def parse(raw):
    def unique(rows):
        d={}
        for k,v in rows:
            need(k not in d,"duplicate key");d[k]=v
        return d
    return json.loads(raw,object_pairs_hook=unique)
def check(raw,row):
    need(pin(raw)=={k:row[k]for k in("bytes","sha256")},"complete fixed input pin")
def metadata_replay(raw):
    x=parse(raw)
    a=x["before"]["whole_utf8"].encode();b=x["after"]["whole_utf8"].encode()
    check(a,x["before"]);check(b,x["after"])
    original,after=parse(a),parse(b)
    need(enc(original)==a and enc(after)==b,"exact canonical metadata endpoint bytes")
    def apply(v,edits,forward):
        v=copy.deepcopy(v)
        for e in edits:
            path=e["path"];old,new=(e["before"],e["after"])if forward else(e["after"],e["before"])
            if not path:
                need(v==old,"entire metadata source");v=copy.deepcopy(new)
            else:
                c=v
                for k in path[:-1]:c=c[k]
                need(c[path[-1]]==old,"exact metadata leaf");c[path[-1]]=copy.deepcopy(new)
        return v
    need(enc(apply(original,x["edits"],True))==b,"all metadata forward bytes")
    need(enc(apply(after,list(reversed(x["edits"])),False))==a,"all metadata reverse bytes")
    return a,b,x["edits"]
def defs(source):
    return {n.name:ast.get_source_segment(source,n) for n in ast.parse(source).body if isinstance(n,ast.FunctionDef)}
def main():
    resource.setrlimit(resource.RLIMIT_CPU,(30,30))
    resource.setrlimit(resource.RLIMIT_AS,(512*1024*1024,512*1024*1024))
    signal.alarm(60)
    manifest=parse((OUT/"REVIEW_INPUTS.json").read_bytes())
    raw={}
    for row in manifest["files"]:
        b=(INPUT/row["name"]).read_bytes();check(b,row);raw[row["name"]]=b
    need(len(raw)==29,"complete24 frozen assets and5 original dependencies")
    source=raw["MATERIALIZE_SOURCE110.v2.py"];body=raw["MATERIALIZE_SOURCE110.body.py"]
    launch=parse(raw["MATERIALIZATION_EXECUTION_ARGS.v2.json"])
    packet_raw=raw["PACKET.json"];packet=parse(packet_raw);request=parse(raw["REQUEST.json"])
    need(launch["args"]==["-I","-S","-B","-c",source.decode()] and launch["stdin"].encode()==packet_raw,
         "exact executable source and stdin")
    need(packet["request"]==request,"whole frozen request")
    need((launch["host"],launch["executable"],launch["cwd"],launch["env"],launch["nice"],
          launch["timeout_seconds"],launch["memory_max_bytes"])==
         ("ai395","/usr/bin/python3","/home/qq/HeptaTorch-work",{"PYTHONHASHSEED":"0"},19,35,268435456),
         "original complete launch interface")
    syntax=[]
    for name,b in raw.items():
        if name.endswith(".py"):
            ast.parse(b,filename=name);compile(b,name,"exec");syntax.append(name)
    m=types.ModuleType("_independent_source110_materializer")
    exec(compile(source,"fixed-materializer","exec"),m.__dict__)
    need(m.FROZEN==request and m.PACKET_PIN==pin(packet_raw)
         and m.EXPECTED_OUTPUTS==parse(raw["EXPECTED_OUTPUTS.json"]),"exact embedded constants")
    suffix=b'if __name__=="__main__":main()\n'
    need(body.count(suffix)==1 and source.startswith(body[:-len(suffix)]) and source.endswith(suffix),
         "all materializer body bytes before constants")
    module_statements=ast.parse(source).body
    body_statements=ast.parse(body).body
    need(len(module_statements)==len(body_statements)+3,"only three frozen constant statements")
    for statement,name in zip(module_statements[-4:-1],("FROZEN","PACKET_PIN","EXPECTED_OUTPUTS")):
        need(isinstance(statement,ast.Assign) and len(statement.targets)==1
             and isinstance(statement.targets[0],ast.Name)and statement.targets[0].id==name,
             "fixed extra constants only")
    helpers=("need","pin","unique","parse","ordinary","fsync_dir","ident","whole","inverse","encoded")
    original_defs=defs(raw["ORIGINAL_original_installer.py"].decode());new_defs=defs(source.decode())
    need(all(original_defs[n]==new_defs[n]for n in helpers),"all10 original helper function bytes")
    source_inverse=parse(raw["SOURCE_ADDITIVE_WHOLE_INVERSE.v2.json"])
    need(source_inverse["before"]["whole_utf8"]=="" and source_inverse["after"]["whole_utf8"].encode()==source,
         "complete additive endpoints")
    check(b"",source_inverse["before"]);check(source,source_inverse["after"])
    need(len(source_inverse["edits"])==1,"one additive source relation")
    edit=source_inverse["edits"][0]
    need(edit["offset"]==0 and edit["before"]=="" and edit["after"].encode()==source,
         "entire additive source span")
    check(b"",edit["whole_before"]);check(source,edit["whole_after"])
    env=parse(raw["MATERIALIZATION_LAUNCH_WHOLE_INVERSE.v2.zlib.json"])
    compressed=base64.b64decode(env["data_base64"],validate=True)
    need(base64.b64encode(compressed).decode()==env["data_base64"],"canonical base64 launch inverse")
    check(compressed,env["compressed"])
    decoder=zlib.decompressobj()
    inverse=decoder.decompress(compressed,env["decoded"]["bytes"]+1)
    need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and decoder.flush()==b"",
         "strict bounded full launch zlib with no tail")
    check(inverse,env["decoded"])
    launch_before,launch_after,launch_edits=metadata_replay(inverse)
    need(launch_before==raw["ORIGINAL_INSTALL_LAUNCH.json"]
         and launch_after==raw["MATERIALIZATION_EXECUTION_ARGS.v2.json"],"exact original/current launch")
    need([e["path"]for e in launch_edits]==[["args"],["idempotency_key"],["stdin"]],
         "only source, stdin and exact idempotency data change")
    metadata=[]
    for name,original,current in (
        ("SOURCE_INDEX","ORIGINAL_canonical_index.json","expected/SOURCE_INDEX.prepared.json"),
        ("ORIGIN_SOURCE_INDEX","ORIGINAL_origin_index.json","expected/ORIGIN_SOURCE_INDEX.prepared.json"),
        ("MEMBER_PATH_MAP","ORIGINAL_member_map.json","expected/MEMBER_PATH_MAP.prepared.json")):
        a,b,edits=metadata_replay(raw["expected/"+name+"_WHOLE_METADATA_INVERSE.json"])
        need(a==raw[original] and b==raw[current],"whole prepared index endpoints")
        metadata.append({"name":name,"before":pin(a),"after":pin(b),"edits":len(edits),
                         "full_forward_and_reverse":True})
    data={request[k]["path"]:raw[name]for k,name in (
        ("source_index","ORIGINAL_canonical_index.json"),("origin_index","ORIGINAL_origin_index.json"),
        ("member_map","ORIGINAL_member_map.json"))}
    archive_raw=ARCHIVE.read_bytes()
    need(pin(archive_raw)=={"bytes":2585348,"sha256":"4017b0ce64d6187a5ff9fc9dba042a908d838475c43d044232e66c63083fa8c9"},
         "entire actual fixed source archive")
    original=parse(raw["ORIGINAL_canonical_index.json"])
    with tarfile.open(ARCHIVE,"r:xz")as archive:
        members=archive.getmembers()
        need(len(members)==110 and all(x.isfile()for x in members)
             and len({x.name for x in members})==110,"complete unique regular source110")
        for group,directory,count in m.GROUPS:
            need(len(original[group])==count,"source group size")
            for name,row in original[group].items():
                b=archive.extractfile(directory+"/"+name).read();check(b,row)
                need(row["path"]not in data,"unique physical source path")
                data[row["path"]]=b
    need(len(data)==113,"113 exact original files")
    guard_raw=(BASE/"ORIGINAL_NO_EFFECTS.py").read_bytes()
    guard=types.ModuleType("_independent_no_effects")
    exec(compile(guard_raw,"original-no-effects","exec"),guard.__dict__)
    effects=guard.NoEffects();calls=[]
    def read(row):
        b=data[row["path"]];check(b,row)
        calls.append({"input":row,"result":pin(b)})
        return b
    with effects:
        files,proof=m.derive(read,packet)
    need(effects.events==[] and effects.stdout.getvalue()==effects.stderr.getvalue()=="","pure derive NoEffects")
    need(enc(proof)==raw["DERIVATION_PROOF.local.json"],"complete independently reproduced proof bytes")
    need(len(calls)==226 and calls==proof["ordered_whole_reads"] and len(proof["whole_input_rows"])==113,
         "all113 initial and independent final full reads")
    need(set(files)==set(m.EXPECTED_OUTPUTS)and all(pin(b)==m.EXPECTED_OUTPUTS[n]for n,b in files.items()),
         "all120 exact derived payloads")
    for name,b in raw.items():
        if name.startswith("expected/"):
            need(files[name[len("expected/"):]]==b,"all10 complete expected metadata files")
    need(len(files)==120 and len(proof["python_syntax_rows"])==43,"110 plus10 and43 Python syntax rows")
    relation=parse(files["COMPLETE110_DERIVATION.json"])["members"]
    changed=[(r["group"],r["name"])for r in relation if not r["byte_equal"]]
    need(changed==[("client14","heptatorch/_tensor.py")]and sum(r["byte_equal"]for r in relation)==109,
         "one changed current matching member and109 exact bytes")
    for row in relation:
        if row["byte_equal"]:
            local_name=row["after"]["path"][len(request["output"])+1:]
            need(files[local_name]==data[row["before"]["path"]],"all109 full equal source members")
    continuation=parse(files["SOURCE_COLD_CONTINUATION.unbound.json"])
    need(continuation["ready"]is False and continuation["prior_qualification_inherited"]is False
         and all(continuation[k]is None for k in("HIA_effects_gate","full_SOURCE_actual","current_cold_binding",
                                               "original32_actual","client_factory_request","original3043_actual")),
         "no inherited or invented SOURCE/native/32/factory qualification")
    need(continuation["original_SOURCE_resource"]=={"timeout_seconds":180,"memory_max_bytes":2147483648}
         and continuation["original32_resource"]=={"cpu_seconds":900,"alarm_seconds":1200,"timeout_seconds":1210,
                                                   "memory_max_bytes":2147483648},
         "complete original SOURCE and32 budgets")
    need(continuation["original3043"]==request["original3043"]
         and request["original3043"]["cases_per_client"]==3043
         and request["original3043"]["batches_per_client"]==24
         and request["original3043"]["native_and_replay_children_per_client"]==48,
         "entire original native population and limits")
    need(len(files)==120 and sum(len(v)for k,v in files.items()if k.startswith("candidate/"))==32996973,
         "complete original source byte populations")
    result={
        "schema":"independent.source110.materializer-review.v1","status":"PASS_LOCAL_PURE_DERIVATION_AND_WHOLE_RELATIONS",
        "reviewed_ledger":manifest["source_ledger"],"whole_input_files":len(raw),"source":pin(source),
        "packet":pin(packet_raw),"launch":pin(launch_after),"launch_inverse":pin(inverse),
        "launch_changed_paths":[e["path"]for e in launch_edits],"full_launch_forward_and_inverse":True,
        "source_additive_whole_inverse":True,"all10_original_helpers_unchanged":list(helpers),
        "whole113_inputs":True,"ordered_full_reads":len(calls),"source_members":110,"unchanged_members":109,
        "changed_members":changed,"prepared_payload_files":120,"actual_file_count_if_successful":123,
        "complete_derived_proof":pin(enc(proof)),"complete_expected_metadata_files":10,
        "whole_output_byte_total":sum(map(len,files.values())),"source_bytes":32996973,
        "source_python_AST_count":43,"asset_python_AST_count":len(syntax),"syntax_assets":syntax,
        "metadata_inverses":metadata,"NoEffects":{"source":pin(guard_raw),"events":[],"stdout":"","stderr":""},
        "transaction_static_review":{
            "fresh_fixed_target_and_staging":True,"create_only_xb_files":True,
            "full_input_and_output_validation_precedes_staging_creation":True,
            "independent_input_final_read_after_writes":True,
            "all_files_and_directories_fsynced":True,"entire_staging_readback_and_closed_inventory":True,
            "atomic_publish":"renameat2 RENAME_NOREPLACE",
            "existing_target_not_overwritten":True,"failure_staging_retained":True},
        "original_materialization_budget":{"CPU":15,"alarm":30,"outer":35,"memory":268435456,"nice":19},
        "qualification":{"H_materialization":None,"HIA_effects_gate":None,"full_SOURCE":None,
                         "original65":None,"original32":None,"original3043":None},
        "H_calls":0,"H_processes":0,"source_mutations":0,"main_mutated":False}
    output=enc(result);(OUT/"ACTUAL_REVIEW.json").write_bytes(output)
    signal.alarm(0)
    print(json.dumps({"status":result["status"],"inputs":113,"reads":226,"unchanged":109,
                      "payloads":120,"source_AST":43,"report":pin(output)},sort_keys=True))
if __name__=="__main__":main()
