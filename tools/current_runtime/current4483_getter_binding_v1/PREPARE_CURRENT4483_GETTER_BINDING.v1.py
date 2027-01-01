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

def module(raw,name,path):
 result=types.ModuleType(name);result.__file__=str(path)
 need(name not in sys.modules,"fresh source-only module name")
 sys.modules[name]=result
 try:exec(compile(raw,str(path),"exec"),result.__dict__)
 except BaseException:
  del sys.modules[name];raise
 return result

CONTROL_PINS = json.loads("{\"B\":{\"name\":\"CURRENT4483_GETTER_BINDING.v1.py\",\"bytes\":81671,\"sha256\":\"abbccb6e9d70c883989773fb5ca91f878af9403ae8c66f1b4758a4b8cb868cd0\",\"git_blob_sha\":\"b7ed0a61c9ecf53314df181bd583f24c5c5973df\",\"whole_Git_readback_equal\":true},\"D\":{\"bytes\":43311,\"sha256\":\"081a33f60e15d8538822848264c9c8eb1ffbc524671911aa597f6ea7a1648911\",\"git_blob_sha\":\"3ceaf1b069de035b068e5a41e70013c2381f9c50\"},\"M\":{\"bytes\":18797,\"sha256\":\"e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c\",\"git_blob_sha\":\"bd9ff2bc0dc08fbf8a82267e4e6fa92b4c48b376\"},\"R\":{\"bytes\":5359,\"sha256\":\"41a58fbf02a2e15587e96e639df770c2aafe1503aaf48c7864be1c62f1efa991\",\"git_blob_sha\":\"1eb5f489e4f5178a9fb43a9e0f3503f7ae596a00\"},\"F\":{\"bytes\":69653,\"sha256\":\"b0435ea43d237913bb40d362b8d52d95b8428607455788c3f077dcb365bfc1e8\",\"git_blob_sha\":\"b6bbdbc75486b406bfb1f74b8566b075a2aa6138\"},\"E\":{\"name\":\"CHECK_CURRENT4483_WORD_PRIMITIVE_EQUIVALENCE.v1.py\",\"bytes\":31054,\"sha256\":\"01e7e7d46b1f463b06d86ab942d476f417e18e8ee837bace6e5d407d80c61614\",\"git_blob_sha\":\"d4e3adc2e6e361c1413ac4fba0e70a4e27a36f09\",\"whole_Git_readback_equal\":true},\"original19\":{\"role\":\"original19\",\"git_blob_sha\":\"6c9818e8240787d5e4e11745873ff68ca7213f49\",\"bytes\":574748,\"sha256\":\"18a0690d40af9f1f5f548c773cdf1355508164c7d56e3b670ecfeab08f96ddad\"},\"getter_model\":{\"role\":\"getter_model\",\"git_blob_sha\":\"9fb34dff0fbcc13621ef983a3dc5b628ce6641f4\",\"bytes\":3200,\"sha256\":\"74fea1377fd35d9456c481d3b25fcde0b17d09dbe39f683d808f822e5337b997\"},\"getter_spec\":{\"role\":\"getter_spec\",\"git_blob_sha\":\"26a47373bd194a9938b9779e0c5627c475988107\",\"bytes\":12877,\"sha256\":\"ef5d611da701081f14c561bcab3f05c69610577fd31737b3e2ef157c62e137b4\"},\"getter_vm\":{\"role\":\"getter_vm\",\"git_blob_sha\":\"b9c135a466aa180736ee151b16c2f9be3e2719d2\",\"bytes\":13996,\"sha256\":\"a3362c0bb668660a48f025b690178cc7066b24b3aa9476e01a0ac0a2842958aa\"}}")
INPUT_PINS = {
 "runtime":{"bytes":15674964,"sha256":"917d6c66328fd743545e338ba41b0d05179e8090ed2699c5cce6c80305fc71d2"},
 "model35":{"bytes":15690136,"sha256":"dbd1d67d24a8c51367276aebfd0114520ab11d8da8861708827e1a950d9544e3"},
 "baseline":{"bytes":15614669,"sha256":"b519dc44011f46cf2e56893835eabc5ccc9d35619be43bc5bcd95fd32a546e8a"},
 "original_envelope":{"bytes":5902105,"sha256":"7c0b175bff1bd3193c2aa43640c05f835904afe92f79ba7acdcb6effb8b152f4"},
 "scope_zlib":{"bytes":420896,"sha256":"ba5c47db9db272d8200f140939b2ff32b5838c613964611c00bd521693ac7b3e"},
 "projection_zlib":{"bytes":1688395,"sha256":"1356ea4a43033a8b447f56950e7581730342d82317768f8ebd992adf00006890"},
 "certificate":{"bytes":230857,"sha256":"36ebac466d0557d3e63e8682616101a166b3479d223e4701dc4cab3018660cfe"},
 "certificate_inputs":{"bytes":6191,"sha256":"d1e7c26f52bbab8665904c1df06fc75ed634def01d0f122c2aa6e59ef9560a13"},
}

def strict(raw,want):
 decoder=zlib.decompressobj();body=decoder.decompress(raw,134217729)
 need(len(body)<=134217728 and decoder.eof and not decoder.unused_data
      and not decoder.unconsumed_tail and decoder.flush()==b"","complete single zlib under original128MiB cap")
 need(pin(body)==want,"exact full decoded body")
 return body

def serialize_binding(value):
 need(type(value)is dict,"complete actual binding object")
 result={}
 for key,item in value.items():
  if key in("model","spec","query"):
   need(type(item)is bytes,"actual full binding byte role")
   result[key]={"encoding":"whole_utf8",**pin(item),"whole_utf8":item.decode()}
  elif key in("previous_binding","reference147_binding"):
   result[key]=serialize_binding(item)
  elif key=="relation":
   need(type(item)is dict,"complete source relation");result[key]=copy.deepcopy(item)
  elif key=="usize_bits":
   need(type(item)is int and item==64,"explicit width");result[key]=item
  else:raise ValueError("unknown binding role "+key)
 return result

def deserialize_binding(value):
 result={}
 for key,item in value.items():
  if key in("model","spec","query"):
   need(type(item)is dict and set(item)=={"encoding","bytes","sha256","whole_utf8"}
        and item["encoding"]=="whole_utf8","one canonical complete byte representation")
   raw=item["whole_utf8"].encode();need(pin(raw)==ident(item),"exact complete binding bytes");result[key]=raw
  elif key in("previous_binding","reference147_binding"):result[key]=deserialize_binding(item)
  elif key=="relation":result[key]=copy.deepcopy(item)
  elif key=="usize_bits":result[key]=item
  else:raise ValueError("unknown serialized binding role")
 return result

def derive(modules,raw):
 B,D,F,M,R=(modules[key]for key in("B","D","F","M","R"))
 old=R.verify(raw["original_envelope"])
 semantic147=old["CURRENT_SEMANTIC_VIEW.hepta"];proof147=document(old["COMPLETE_SOURCE_RELATION.json"])
 physical147,semantic33,stages33=D.project33(raw["runtime"],semantic147,proof147)
 need(pin(physical147)==B.CI147_PINS["physical"]and pin(semantic147)==B.CI147_PINS["semantic"],
      "exact full reference147 endpoints")
 previous_semantic,previous_physical=semantic147,physical147;inverses=[]
 original18=proof147["complete18_physical_and_semantic_rows"]
 need(len(original18)==18 and len({row["function"]for row in original18})==18,
      "all original eighteen physical and semantic edits")
 for row in reversed(original18):
  old_body=row["prior"]["text"].encode();new_body=row["current"]["text"].encode()
  need(pin(old_body)==ident(row["prior"])and pin(new_body)==ident(row["current"]),
       "both complete original18 bodies")
  before_semantic=pin(previous_semantic);before_physical=pin(previous_physical)
  need(before_semantic==row["whole_after"],"same original semantic inverse stage")
  previous_semantic=D.once(previous_semantic,new_body,old_body)
  previous_physical=D.once(previous_physical,new_body,old_body)
  need(pin(previous_semantic)==row["whole_before"],"exact whole original semantic inverse output")
  inverses.append(dict(function=row["function"],physical_before=before_physical,
    physical_after=pin(previous_physical),semantic_before=before_semantic,
    semantic_after=pin(previous_semantic),whole_removed=pin(new_body),whole_restored=pin(old_body)))
 need(pin(previous_physical)==B.CI147_PINS["previous_physical"]
      and pin(previous_semantic)==B.CI147_PINS["previous_semantic"],
      "entire original134 physical and semantic bytes recovered to fixed original pins")
 forward_physical,forward_semantic=previous_physical,previous_semantic
 for row in original18:
  old_body=row["prior"]["text"].encode();new_body=row["current"]["text"].encode()
  forward_physical=D.once(forward_physical,old_body,new_body)
  forward_semantic=D.once(forward_semantic,old_body,new_body)
 need(forward_physical==physical147 and forward_semantic==semantic147,
      "whole original18 inverse and forward paths agree")
 baseline=M.parse_source(raw["baseline"]);spec19=document(raw["original19"])
 need(baseline["functions"]==4456 and len(spec19["functions"])==19
      and len(spec19["new_helpers"])==4 and spec19["parent_runtime"]==pin(raw["baseline"]),
      "all fixed original4456 and19/4 source roles")
 old_definitions=F.apply_dictionary(baseline["definitions"],spec19)
 need(len(old_definitions)==4460,"all complete original19 factory definitions")
 reference_definitions=M.parse_source(semantic147)["definitions"]
 previous_definitions=M.parse_source(previous_semantic)["definitions"]
 reference_bridge=dict(previous_current_definitions=previous_definitions,
  previous_physical_raw=previous_physical,previous_semantic_raw=previous_semantic,
  current_source_relation_raw=old["COMPLETE_SOURCE_RELATION.json"],
  original_contract_raw=raw["B"][:26969])
 need(pin(reference_bridge["original_contract_raw"])==B.CI147_PINS["original_contract"],
      "same entire original Getter contract prefix")
 bridge4483=dict(physical=raw["runtime"],semantic=raw["model35"],
  scope=strict(raw["scope_zlib"],B.CURRENT4483_GETTER_PINS["scope"]),
  projection=strict(raw["projection_zlib"],B.CURRENT4483_GETTER_PINS["projection"]),
  certificate=raw["certificate"],certificate_controller=raw["E"],
  certificate_inputs=raw["certificate_inputs"],usize_bits=64)
 binding=B.derive_binding_current4483(old_definitions,reference_definitions,physical147,semantic147,
  raw["getter_model"],raw["getter_spec"],raw["getter_vm"],reference_bridge,bridge4483)
 need(binding["model"]==binding["reference147_binding"]["model"]
      and binding["query"]==binding["reference147_binding"]["query"],
      "no change to original147 derived model or full query body")
 serialized=serialize_binding(binding);reconstructed=deserialize_binding(serialized)
 need(reconstructed==binding and serialize_binding(reconstructed)==serialized,
      "entire actual prepared binding including bytes independently serializes and reconstructs")
 before_spec=B.enc(json.loads(binding["reference147_binding"]["spec"]))
 after_spec=B.enc(json.loads(binding["spec"]));need(before_spec==binding["reference147_binding"]["spec"]
  and after_spec==binding["spec"],"whole canonical original and current spec bytes")
 return dict(schema="heptatorch.current4483.original-getter-complete-prepared-binding.v1",
  status="PASS_FULL_REFERENCE147_AND_CURRENT4483_GETTER_BINDING_ONLY",
  complete_binding=serialized,
  source_inputs={role:pin(raw[role])for role in raw},
  complete_original7_members={name:pin(body)for name,body in old.items()},
  complete18_original134_recovery_forward_inverse=inverses,
  reference134_physical=pin(previous_physical),reference134_semantic=pin(previous_semantic),
  original19_spec=pin(raw["original19"]),original4456_baseline=pin(raw["baseline"]),
  complete_original4460_definition_inventory=[dict(function=name,**pin(body))
    for name,body in sorted(old_definitions.items())],
  original4460_definition_dictionary_is_reconstructed_from_whole_baseline_and_fixed19_spec=True,
  original4460_contiguous_runtime_byte_order_recovery_claimed=False,
  new_spec_metadata_fields=["schema","current_physical_runtime","current_semantic_runtime"],
  original_model_bytes_unchanged=True,original_VM_bytes_unchanged=True,
  all35_complete_source_projection_forward_inverse_repeated=True,
  complete_primitive_certificate_and14_source_refusals_repeated=True,
  original_readonly_closures_and147_source_constructor_executed=True,
  original_getter_4640_and3_executed=False,copy54_2640_and15_executed=False,
  original_Owner_model_executed=False,Core_models_started=False,Core_grant=False,
  full_SOURCE_admission=None,original_SOURCE_budget=dict(inner_seconds=180,outer_seconds=420,memory_bytes=2147483648))

def main():
 parser=argparse.ArgumentParser()
 for name in("current-root","model35-root","primitive-root","scope-root","control-root","output"):
  parser.add_argument("--"+name,required=True)
 args=parser.parse_args();start=time.monotonic();cpu=time.process_time()
 current,model35,primitive,scope,control=(Path(getattr(args,name+"_root"))for name in
                                        ("current","model35","primitive","scope","control"))
 paths={"B":control/"CURRENT4483_GETTER_BINDING.v1.py",
        "D":current/"inputs/DERIVE_CURRENT4483_SEMANTIC_OWNER_UNION.v1.py",
        "F":current/"inputs/ORIGINAL147_SEMANTIC_FACTORY.py",
        "M":current/"inputs/ACTIVE_SOURCE_BUILDER.py",
        "R":current/"inputs/COMPLETE_SEMANTIC147_READER.py",
        "E":primitive/"CHECK_CURRENT4483_WORD_PRIMITIVE_EQUIVALENCE.v1.py",
        "original19":control/"OWNER19_FACTORY_SPEC.original.json",
        "getter_model":control/"GETTER_SEMANTICS.original.py",
        "getter_spec":control/"HIA_PATCH_SPEC.original.json",
        "getter_vm":control/"FROZEN_HIA_VM.original.py",
        "runtime":current/"inputs/runtime.hepta",
        "model35":model35/"actual/CURRENT4483_SEMANTIC_VIEW35.hepta",
        "baseline":current/"source-construction-diagnostic-v2/ORIGINAL4456_BASELINE.hepta",
        "original_envelope":current/"inputs/ORIGINAL_SEMANTIC147_OUTPUTS.envelope.json",
        "scope_zlib":scope/"actual/COMPLETE_GETTER_SOURCE_SCOPE.json.zlib",
        "projection_zlib":model35/"actual/COMPLETE_TWO_PRIMITIVE_SOURCE_PROJECTION.json.zlib",
        "certificate":primitive/"actual/COMPLETE_SYMBOLIC_PROOF.json",
        "certificate_inputs":primitive/"FIXED_PRIMITIVE_SOURCE_INPUTS.json"}
 wants={**CONTROL_PINS,**INPUT_PINS};need(set(paths)==set(wants),"all complete18 source-only input roles")
 raw,rows,modules={},{},{}
 for name,path in paths.items():raw[name],rows[name]=whole(path,wants[name])
 for name in("B","D","F","M","R"):modules[name]=module(raw[name],"_complete_getter_binding_"+name,paths[name])
 proof=derive(modules,raw)
 for name,path in paths.items():
  reread,row=whole(path,wants[name]);need(reread==raw[name]and row==rows[name],"whole same input entity after binding "+name)
 out=Path(args.output);out.mkdir(parents=True,exist_ok=False)
 class Emit:
  def emit(self,path,data):
   path=Path(path);need(path.parent==out and type(data)is bytes,"owned complete source output")
   with path.open("xb")as handle:handle.write(data)
   got,row=whole(path,pin(data));need(got==data,"whole source output readback");return row
 emitter=Emit()
 packed=modules["D"].packed(emitter,out/"COMPLETE_PREPARED_GETTER_BINDING.json.zlib",proof)
 need(set(packed)=={"compressed","decoded"},"unchanged original two-field packed representation")
 binding=deserialize_binding(proof["complete_binding"]);outputs={}
 for role,name in(("model","GETTER_CURRENT4483_MODEL.py"),("spec","GETTER_CURRENT4483_SPEC.json"),
                   ("query","GETTER_CURRENT4483_QUERY.hepta")):
  outputs[name]=emitter.emit(out/name,binding[role])
 report=dict(schema="heptatorch.current4483.prepared-getter-binding-actual.v1",status=proof["status"],
  complete_inputs=rows,complete_proof=packed,outputs=outputs,
  recovered_reference134_physical=proof["reference134_physical"],
  recovered_reference134_semantic=proof["reference134_semantic"],
  original4460_definition_count=len(proof["complete_original4460_definition_inventory"]),
  original147_semantic_count=4470,current4483_semantic_count=4483,
  source_model_bytes_unchanged=True,original_VM_bytes_unchanged=True,
  complete_original_and_current_binding_serialization_inverse=True,
  all35_source_replacements_and14_primitive_refusals_repeated=True,
  original_getter_models_executed=False,copy54_models_executed=False,
  original_Owner_model_executed=False,Core_models_started=False,Core_grant=False,
  full_SOURCE_admission=None,elapsed_seconds=time.monotonic()-start,CPU_seconds=time.process_time()-cpu,
  original_SOURCE_budget=dict(inner_seconds=180,outer_seconds=420,memory_bytes=2147483648))
 row=emitter.emit(out/"REPORT.json",enc(report))
 print(json.dumps(dict(status=report["status"],report=row,complete_proof=packed,outputs=outputs),
                  sort_keys=True,separators=(",",":")))
if __name__=="__main__":main()
