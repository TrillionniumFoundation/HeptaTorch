#!/usr/bin/env python3
"""Bind the complete current getter readonly closure with an explicit fixed64-bit usize extension."""
from __future__ import annotations
import argparse,ast,copy,hashlib,json,os,stat,sys,time,types,zlib
from pathlib import Path

def need(ok, message):
    if not ok:
        raise ValueError(message)

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def git(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()

def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON key")
        result[key] = value
    return result

def document(raw):
    return json.loads(raw, object_pairs_hook=unique,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError("nonfinite JSON")))

def ident(row):
    return {key: row[key] for key in ("bytes", "sha256")}

def entity(st):
    return {"device": st.st_dev, "inode": st.st_ino, "mode": st.st_mode, "nlink": st.st_nlink,
            "uid": st.st_uid, "gid": st.st_gid, "bytes": st.st_size,
            "mtime_ns": st.st_mtime_ns, "ctime_ns": st.st_ctime_ns}

def whole(path, want):
    path = Path(path)
    need(path.is_absolute() and str(path) == os.path.normpath(str(path)), "absolute normalized source path")
    parents = []
    fd = None
    try:
        directory = os.open(path.anchor, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        parents.append(directory)
        for part in path.parts[1:-1]:
            directory = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=directory)
            parents.append(directory)
        fd = os.open(path.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
        before = os.fstat(fd)
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and before.st_size == want["bytes"],
             "ordinary complete unique file")
        with os.fdopen(fd, "rb", closefd=False) as stream:
            raw = stream.read(want["bytes"] + 1)
        after = os.fstat(fd)
        named = os.stat(path.name, dir_fd=directory, follow_symlinks=False)
        need(entity(before) == entity(after) == entity(named) and pin(raw) == ident(want),
             "whole EOF and all nine entity fields unchanged")
        code = git(raw)
        if "git_blob_sha" in want:
            need(code == want["git_blob_sha"], "whole Git identity")
        return raw, {"path": str(path), **pin(raw), "git_blob_sha": code, "entity": entity(after), "whole_EOF": True}
    finally:
        if fd is not None:
            os.close(fd)
        for directory in reversed(parents):
            os.close(directory)

CONTROL_PINS = json.loads("{\"G\":{\"bytes\":55543,\"sha256\":\"ea1ac61cc43275f4e2380ff13ab3b1fd6bdc9af0f293597afb7fa837a72d2016\",\"git_blob_sha\":\"f35451dcec1633ee839e22a52147f75bcf39749b\"},\"X\":{\"bytes\":60924,\"sha256\":\"0dbdb04ff0953c225b3598b9128ab4aedc9f02190412373319878dbd3c2afca3\",\"git_blob_sha\":\"ec873cb5563dfc4554490a63fabe3c17130330d7\"},\"D\":{\"bytes\":43311,\"sha256\":\"081a33f60e15d8538822848264c9c8eb1ffbc524671911aa597f6ea7a1648911\",\"git_blob_sha\":\"3ceaf1b069de035b068e5a41e70013c2381f9c50\"},\"M\":{\"bytes\":18797,\"sha256\":\"e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c\",\"git_blob_sha\":\"bd9ff2bc0dc08fbf8a82267e4e6fa92b4c48b376\"},\"R\":{\"bytes\":5359,\"sha256\":\"41a58fbf02a2e15587e96e639df770c2aafe1503aaf48c7864be1c62f1efa991\",\"git_blob_sha\":\"1eb5f489e4f5178a9fb43a9e0f3503f7ae596a00\"}}")

INPUT_PINS = {
 "runtime":{"bytes":15674964,"sha256":"917d6c66328fd743545e338ba41b0d05179e8090ed2699c5cce6c80305fc71d2"},
 "model35":{"bytes":15690136,"sha256":"dbd1d67d24a8c51367276aebfd0114520ab11d8da8861708827e1a950d9544e3"},
 "original_envelope":{"bytes":5902105,"sha256":"7c0b175bff1bd3193c2aa43640c05f835904afe92f79ba7acdcb6effb8b152f4"},
}
def module(raw,name,path):
 ast.parse(raw,str(path))
 result=types.ModuleType(name);result.__file__=str(path)
 sys.modules[name]=result
 exec(compile(raw,str(path),"exec"),result.__dict__)
 return result

def error_from(callable):
 try: callable()
 except Exception as exc:return {"type":type(exc).__name__,"message":str(exc)}
 return None

def source_mutations(X,definitions,roots):
 original=definitions["so_uget"];getw=definitions["getw"]
 cases=[
  ("usize-literal-overflow","so_uget",b'increment:usize = const() {"value":1}',b'increment:usize = const() {"value":18446744073709551616}'),
  ("usize-Boolean-literal","so_uget",b'increment:usize = const() {"value":1}',b'increment:usize = const() {"value":true}'),
  ("usize-negative-literal","so_uget",b'increment:usize = const() {"value":1}',b'increment:usize = const() {"value":-1}'),
  ("usize-add-wrong-result-type","so_uget",b'index_1:usize = int.add.wrap(index_0,increment)',b'index_1:u64 = int.add.wrap(index_0,increment)'),
  ("mixed-usize-u64-add","so_uget",b'increment:usize = const() {"value":1}',b'increment:u64 = const() {"value":1}'),
  ("usize-checked-add-not-admitted","so_uget",b'index_1:usize = int.add.wrap(index_0,increment)',b'index_1:usize = int.add.checked(index_0,increment)'),
  ("usize-subtract-not-admitted","so_uget",b'index_1:usize = int.add.wrap(index_0,increment)',b'index_1:usize = int.sub.wrap(index_0,increment)'),
  ("hidden-operation-attributes","so_uget",b'index_1:usize = int.add.wrap(index_0,increment)\n',b'index_1:usize = int.add.wrap(index_0,increment) {"hidden":1}\n'),
  ("buffer-write","so_uget",b'byte_0:u8 = buffer.load(v0,index_0)',b'byte_0:u8 = buffer.store(v0,index_0)'),
  ("unknown-callee","getw",b'{"function":"so_uget"}',b'{"function":"missing_word_reader"}'),
  ("recursive-getw","getw",b'{"function":"so_uget"}',b'{"function":"getw"}'),
 ]
 records=[]
 for label,name,before,after in cases:
  raw=definitions[name];need(raw.count(before)==1 and before!=after,"one actual typed-source mutant")
  changed=raw.replace(before,after,1);mutated=dict(definitions);mutated[name]=changed
  failure=error_from(lambda:X.current4483_readonly_closure(mutated,roots,usize_bits=64))
  need(failure is not None,"every additional typed-source mutant rejects")
  records.append({"name":label,"function":name,"complete_before":dict(pin(raw),text=raw.decode()),
                  "complete_after":dict(pin(changed),text=changed.decode()),
                  "fragment_before":before.decode(),"fragment_after":after.decode(),"actual_rejection":failure})
 for width in (32,True):
  failure=error_from(lambda width=width:X.current4483_readonly_closure(definitions,roots,usize_bits=width))
  need(failure is not None,"fixed64-bit width precondition rejects")
  records.append({"name":"invalid-usize-domain-"+repr(width),"width":width,"actual_rejection":failure})
 need(len(records)==13,"all13 additional source-type controls")
 need(definitions["so_uget"]==original and definitions["getw"]==getw,"actual source dictionary unchanged")
 return records

def compare_closures(before,after):
 a={row["function"]:row for row in before["functions"]}
 b={row["function"]:row for row in after["functions"]}
 return {"before_function_count":len(a),"after_function_count":len(b),
         "removed_names":sorted(set(a)-set(b)),"added_names":sorted(set(b)-set(a)),
         "whole_changed_bodies":[{"function":name,"before":a[name],"after":b[name]}
                                for name in sorted(set(a)&set(b)) if a[name]["whole_utf8"]!=b[name]["whole_utf8"]],
         "whole_unchanged_names":[name for name in sorted(set(a)&set(b)) if a[name]["whole_utf8"]==b[name]["whole_utf8"]],
         "complete_before":before,"complete_after":after}

def derive(G,X,D,M,R,raw):
 originals=R.verify(raw["original_envelope"])
 need(len(originals)==7,"all seven original semantic147 members")
 old_semantic=originals["CURRENT_SEMANTIC_VIEW.hepta"]
 old_proof=document(originals["COMPLETE_SOURCE_RELATION.json"])
 old_physical,current33,_=D.project33(raw["runtime"],old_semantic,old_proof)
 need(pin(old_semantic)==G.CI147_PINS["semantic"] and pin(old_physical)==G.CI147_PINS["physical"]
      and pin(current33)=={"bytes":15691187,"sha256":"22b43010349208b9e71804cce5bf8fbc207c75b5b0c88eaa2d47259de780eca1"},
      "complete old147 and actual current33 source roles")
 sources={"old_physical":old_physical,"old_semantic":old_semantic,
          "current_physical":raw["runtime"],"current_model35":raw["model35"]}
 parsed={role:M.parse_source(value) for role,value in sources.items()}
 need(parsed["old_physical"]["functions"]==parsed["old_semantic"]["functions"]==4470
      and parsed["current_physical"]["functions"]==parsed["current_model35"]["functions"]==4483,
      "all complete source populations")
 need(M.LIMITS==D.LIMITS,"original14 parser limits")
 need(G.ROOTS==X.ROOTS and G.TARGET==X.TARGET and G.QUERY==X.QUERY and G.CHAIN==X.CHAIN,"unchanged exact source contracts")
 for name in (G.TARGET,G.QUERY,G.CHAIN):
  bodies=[parsed[role]["definitions"][name] for role in sources]
  need(all(value==bodies[0] for value in bodies),"entire fixed target/query/chain unchanged in all four domains")
 old={role:G.ci_readonly_closure(parsed[role]["definitions"],G.ROOTS)
      for role in ("old_physical","old_semantic")}
 need(old["old_physical"]["function_count"]==old["old_semantic"]["function_count"]==36
      and old["old_physical"]["total_function_bytes"]==161893
      and old["old_semantic"]["total_function_bytes"]==162534,"entire original36 source closures")
 actual_original_refusal=error_from(lambda:G.ci_readonly_closure(parsed["current_physical"]["definitions"],G.ROOTS))
 need(actual_original_refusal=={"type":"AssertionError","message":"pure typed u64 or bool literal"},
      "retain the actual original fixed-checker usize-literal refusal")
 closures={role:X.current4483_readonly_closure(value["definitions"],G.ROOTS,usize_bits=64)
           for role,value in parsed.items()}
 for role in old:
  need(closures[role]==old[role],"entire original-source closure proof unchanged by two added type cases")
 semantic_original=G.ci_readonly_closure(parsed["current_model35"]["definitions"],G.ROOTS)
 need(semantic_original==closures["current_model35"],"model35 still passes the completely unchanged original readonly checker")
 for role,value in closures.items():
  need(value["complete_recursive_calls_closed"] is True and value["function_callgraph_acyclic"] is True
       and value["unknown_intrinsics"]==value["write_intrinsics"]==0,
       "complete actual closure and every original refusal predicate")
 target=parsed["current_physical"]["definitions"][G.TARGET]
 query=parsed["current_physical"]["definitions"][G.QUERY]
 chain=parsed["current_physical"]["definitions"][G.CHAIN]
 query_proof=G.check_query_control(query)
 chain_proof=G.chain_return_contract(chain)
 mutations=source_mutations(X,parsed["current_physical"]["definitions"],G.ROOTS)
 return {"schema":"heptatorch.current4483.complete-getter-source-readonly-closure.v1",
         "status":"PASS_COMPLETE_FOUR_SOURCE_GETTER_CLOSURES_AND_FIXED64_USIZE_EXTENSION",
         "complete_original7_member_pins":{name:pin(value) for name,value in originals.items()},
         "complete_source_pins":{role:pin(value) for role,value in sources.items()},
         "complete_source_counts":{role:{key:value[key] for key in ("functions","blocks","instructions")}
                                   for role,value in parsed.items()},
         "original14_limits":M.LIMITS,"complete_all_four_closures":closures,
         "whole_original_physical_to_current":compare_closures(old["old_physical"],closures["current_physical"]),
         "whole_original_semantic_to_model35":compare_closures(old["old_semantic"],closures["current_model35"]),
         "actual_original_checker_refusal_on_new_physical":actual_original_refusal,
         "original_checker_unchanged_pass_on_current_model35":True,
         "complete_getter":dict(pin(target),whole_utf8=target.decode()),
         "complete_query":dict(pin(query),whole_utf8=query.decode()),
         "complete_chain":dict(pin(chain),whole_utf8=chain.decode()),
         "same_original_query_control":query_proof,"same_original_delegated_chain_contract":chain_proof,
         "all13_additional_source_type_rejections":mutations,"fixed_usize_bits":64,
         "two_new_pure_type_cases":["const usize","int.add.wrap(usize,usize)->usize"],
         "original55543_byte_contract_prefix_unchanged":True,
         "original_getter_models_4640_and3_executed":False,"original_copy54_models_2640_and15_executed":False,
         "original_checked_intrinsic_models_executed":False,"Owner_model_executed":False,
         "whole_getter_readonly_claimed":False,"whole_heap_semantics_or_termination_claimed":False,
         "Core_models_started":False,"native_executed":False,"Core_grant":False,"full_SOURCE_admission":None}


def main():
 parser=argparse.ArgumentParser()
 parser.add_argument("--current-root",required=True)
 parser.add_argument("--model35-root",required=True)
 parser.add_argument("--control-root",required=True)
 parser.add_argument("--output",required=True)
 args=parser.parse_args()
 current,model35,control=Path(args.current_root),Path(args.model35_root),Path(args.control_root)
 start,cpu=time.monotonic(),time.process_time()
 control_paths={"G":control/"ORIGINAL_GETTER_RELATION.py",
                "X":control/"CURRENT4483_GETTER_READONLY_EXTENSION.v1.py",
                "D":current/"inputs/DERIVE_CURRENT4483_SEMANTIC_OWNER_UNION.v1.py",
                "M":current/"inputs/ACTIVE_SOURCE_BUILDER.py",
                "R":current/"inputs/COMPLETE_SEMANTIC147_READER.py"}
 input_paths={"runtime":current/"inputs/runtime.hepta",
              "model35":model35/"actual/CURRENT4483_SEMANTIC_VIEW35.hepta",
              "original_envelope":current/"inputs/ORIGINAL_SEMANTIC147_OUTPUTS.envelope.json"}
 rows,controls,modules={}, {}, {}
 for name,path in control_paths.items():
  controls[name],rows["control/"+name]=whole(path,CONTROL_PINS[name])
  modules[name]=module(controls[name],"_current4483_getter_source_"+name,path)
 need(controls["X"][:len(controls["G"])]==controls["G"],"entire original getter contract retained verbatim as prefix")
 raw={}
 for name,path in input_paths.items():
  raw[name],rows["input/"+name]=whole(path,INPUT_PINS[name])
 proof=derive(modules["G"],modules["X"],modules["D"],modules["M"],modules["R"],raw)
 for name,path in control_paths.items():
  again,row=whole(path,CONTROL_PINS[name])
  need(again==controls[name] and row==rows["control/"+name],"same complete control entity after source check")
 for name,path in input_paths.items():
  again,row=whole(path,INPUT_PINS[name])
  need(again==raw[name] and row==rows["input/"+name],"same complete input entity after source check")
 out=Path(args.output);out.mkdir(parents=True,exist_ok=False)
 class Emit:
  def emit(self,path,data):
   path=Path(path);need(path.parent==out and type(data)is bytes,"complete new output only")
   with path.open("xb")as handle:handle.write(data)
   back,row=whole(path,pin(data));need(back==data,"entire output inverse")
   return row
 emitter=Emit()
 packed=modules["D"].packed(emitter,out/"COMPLETE_GETTER_SOURCE_SCOPE.json.zlib",proof)
 need(set(packed)=={"compressed","decoded"},"original packed two-field contract")
 summary={role:{"functions":value["function_count"],"complete_function_bytes":value["total_function_bytes"],
                "unknown_intrinsics":value["unknown_intrinsics"],"write_intrinsics":value["write_intrinsics"],
                "operations":value["all_operations"]}for role,value in proof["complete_all_four_closures"].items()}
 report={"schema":"heptatorch.current4483.complete-getter-source-scope-actual.v1","status":proof["status"],
         "all_complete_input_entities":rows,"proof":packed,"complete_closure_summary":summary,
         "physical_changed_functions":[x["function"]for x in proof["whole_original_physical_to_current"]["whole_changed_bodies"]],
         "semantic_changed_functions":[x["function"]for x in proof["whole_original_semantic_to_model35"]["whole_changed_bodies"]],
         "physical_added_functions":proof["whole_original_physical_to_current"]["added_names"],
         "semantic_added_functions":proof["whole_original_semantic_to_model35"]["added_names"],
         "original_checker_actual_refusal":proof["actual_original_checker_refusal_on_new_physical"],
         "all13_added_type_controls_rejected":True,"old_physical_and_semantic_complete_proofs_unchanged":True,
         "original_checker_still_passes_model35":True,"original55543_byte_contract_prefix_unchanged":True,
         "elapsed_seconds":time.monotonic()-start,"CPU_seconds":time.process_time()-cpu,
         "original_getter_model_populations_executed":False,"Owner_model_executed":False,
         "Core_models_started":False,"native_executed":False,"Core_grant":False,"full_SOURCE_admission":None,
         "original_SOURCE_budget":{"inner_seconds":180,"outer_seconds":420,"memory_bytes":2147483648}}
 row=emitter.emit(out/"REPORT.json",enc(report))
 print(json.dumps({"status":report["status"],"report":row,"proof":packed,"closures":summary,
                   "physical_changed_functions":report["physical_changed_functions"],
                   "semantic_changed_functions":report["semantic_changed_functions"]},sort_keys=True,separators=(",",":")))

if __name__=="__main__":
 main()
