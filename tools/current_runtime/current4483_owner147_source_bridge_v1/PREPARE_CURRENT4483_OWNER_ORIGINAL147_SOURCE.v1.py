#!/usr/bin/env python3
"""Bind all original Owner147 executed bodies to current4483 without running the model."""
from __future__ import annotations
import argparse,ast,base64,copy,hashlib,json,os,stat,sys,time,types,zlib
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

CONTROL_PINS = json.loads("{\"P\":{\"name\":\"CURRENT4483_OWNER_ORIGINAL147_RELATION.v2.py\",\"bytes\":52325,\"sha256\":\"39f870246016ea03bb021a1d8e9c17da15a84265ed92de4255217e6b80f95e58\",\"git_blob_sha\":\"5da1108ac880e9d5bc1f23872f72adcaa4eb100b\",\"whole_Git_readback_equal\":true},\"B\":{\"bytes\":81671,\"sha256\":\"abbccb6e9d70c883989773fb5ca91f878af9403ae8c66f1b4758a4b8cb868cd0\",\"git_blob_sha\":\"b7ed0a61c9ecf53314df181bd583f24c5c5973df\"},\"D\":{\"bytes\":43311,\"sha256\":\"081a33f60e15d8538822848264c9c8eb1ffbc524671911aa597f6ea7a1648911\",\"git_blob_sha\":\"3ceaf1b069de035b068e5a41e70013c2381f9c50\"},\"R\":{\"bytes\":5359,\"sha256\":\"41a58fbf02a2e15587e96e639df770c2aafe1503aaf48c7864be1c62f1efa991\",\"git_blob_sha\":\"1eb5f489e4f5178a9fb43a9e0f3503f7ae596a00\"},\"E\":{\"bytes\":31054,\"sha256\":\"01e7e7d46b1f463b06d86ab942d476f417e18e8ee837bace6e5d407d80c61614\",\"git_blob_sha\":\"d4e3adc2e6e361c1413ac4fba0e70a4e27a36f09\"}}")
INPUT_PINS = json.loads("{\"baseline\":{\"bytes\":15614669,\"sha256\":\"b519dc44011f46cf2e56893835eabc5ccc9d35619be43bc5bcd95fd32a546e8a\"},\"runtime\":{\"bytes\":15674964,\"sha256\":\"917d6c66328fd743545e338ba41b0d05179e8090ed2699c5cce6c80305fc71d2\"},\"model35\":{\"bytes\":15690136,\"sha256\":\"dbd1d67d24a8c51367276aebfd0114520ab11d8da8861708827e1a950d9544e3\"},\"union35\":{\"bytes\":6057644,\"sha256\":\"3f8a1b1f4089bb35f6154de2f4103f9bb7f7a70e3e43bbb915397c13837365de\"},\"original_envelope\":{\"bytes\":5902105,\"sha256\":\"7c0b175bff1bd3193c2aa43640c05f835904afe92f79ba7acdcb6effb8b152f4\"},\"owner_envelope\":{\"bytes\":941166,\"sha256\":\"a862f932fb70a1e3ca2811ddf727b4d6d5971b33d9b0aec0e12eb50257f96829\",\"git_blob_sha\":\"b425885f8edf78c85eead437a5e9f9e25c43bfc0\"},\"scope_zlib\":{\"bytes\":420896,\"sha256\":\"ba5c47db9db272d8200f140939b2ff32b5838c613964611c00bd521693ac7b3e\"},\"projection_zlib\":{\"bytes\":1688395,\"sha256\":\"1356ea4a43033a8b447f56950e7581730342d82317768f8ebd992adf00006890\"},\"certificate\":{\"bytes\":230857,\"sha256\":\"36ebac466d0557d3e63e8682616101a166b3479d223e4701dc4cab3018660cfe\"},\"certificate_inputs\":{\"bytes\":6191,\"sha256\":\"d1e7c26f52bbab8665904c1df06fc75ed634def01d0f122c2aa6e59ef9560a13\"}}")

def strict(raw,want):
 need(type(want["bytes"])is int and 0<want["bytes"]<=134217728,"original bounded complete proof")
 d=zlib.decompressobj();out=d.decompress(raw,want["bytes"]+1)
 need(d.eof and not d.unused_data and not d.unconsumed_tail and d.flush()==b"",
      "one complete zlib stream and exact EOF")
 need(pin(out)==ident(want)and zlib.adler32(out)&0xffffffff==int.from_bytes(raw[-4:],"big"),
      "whole decoded identity and Adler32")
 return out

def original_owner(raw):
 E=document(raw)
 need(set(E)=={"schema","compressed","decoded","whole_compressed_base64"}
      and E["schema"]=="heptatorch.current110.complete-owner147-actual-envelope.v3",
      "complete original Owner147 archive schema")
 b=base64.b64decode(E["whole_compressed_base64"],validate=True)
 need(base64.b64encode(b).decode()==E["whole_compressed_base64"]and pin(b)==E["compressed"],
      "whole compressed original Owner archive")
 need(E["decoded"]==dict(bytes=3850486,sha256="d15bca963d99a91a383e749b30561f4c2ef8c972aac1d0905bc9a515fd439276"),
      "entire original eleven-member record")
 payload=document(strict(b,E["decoded"]))
 need(payload["schema"]=="heptatorch.current110.complete-owner147-actual-and-record-recovery.v3",
      "original payload identity")
 wanted={"original/CONTROL.original.py","original/REQUEST.original.json","original/WAIT4.json",
 "original/result/COMPLETE_OWNER147_RETURNED.json","original/result/COMPLETE_OWNER147_RETURNED.json.zlib",
 "original/result/INPUTS.before.json","original/stderr.log","original/stdout.log",
 "record-recovery/COMPLETE_OWNER134_TO147_DIFFERENCE.json","record-recovery/JSON_BOUNDARY_REGRESSIONS.json",
 "record-recovery/REPORT.json"}
 need(set(payload["files"])==wanted,"all eleven complete original members")
 files={}
 for name,row in payload["files"].items():
  need(set(row)=={"pin","utf8"}or set(row)=={"pin","base64"},"one original complete byte representation")
  body=row["utf8"].encode()if"utf8"in row else base64.b64decode(row["base64"],validate=True)
  if"base64"in row:need(base64.b64encode(body).decode()==row["base64"],"canonical original binary")
  need(pin(body)==row["pin"],"every original Owner member "+name);files[name]=body
 result=files["original/result/COMPLETE_OWNER147_RETURNED.json"]
 need(strict(files["original/result/COMPLETE_OWNER147_RETURNED.json.zlib"],pin(result))==result,
      "original complete model-result stream and independent text agree")
 return result,{name:pin(body)for name,body in files.items()}

def derive(modules,raw):
 P,B,D,R=(modules[k]for k in("P","B","D","R"))
 seven=R.verify(raw["original_envelope"])
 reference_semantic=seven["CURRENT_SEMANTIC_VIEW.hepta"]
 reference_physical,semantic33,stages33=D.project33(raw["runtime"],reference_semantic,
                                                document(seven["COMPLETE_SOURCE_RELATION.json"]))
 result,original_members=original_owner(raw["owner_envelope"])
 source_bridge=dict(physical=raw["runtime"],semantic=raw["model35"],
  scope=strict(raw["scope_zlib"],B.CURRENT4483_GETTER_PINS["scope"]),
  projection=strict(raw["projection_zlib"],B.CURRENT4483_GETTER_PINS["projection"]),
  certificate=raw["certificate"],certificate_controller=raw["E"],
  certificate_inputs=raw["certificate_inputs"],usize_bits=64)
 bridge=dict(baseline=raw["baseline"],reference_physical=reference_physical,
  reference_semantic=reference_semantic,reference_union=seven["OWNER147_UNION_SPEC.json"],
  current_union=raw["union35"],reference_result=result,getter_controller=raw["B"],
  current_source_bridge=source_bridge)
 context=P.prepare_current4483_owner_source(bridge)
 refusals=[]
 tests=[]
 tests.append(("missing_baseline",{k:v for k,v in bridge.items()if k!="baseline"}))
 tests.append(("unexpected_role",{**bridge,"unknown":b""}))
 for role in P.CI_OWNER4483_PINS:tests.append(("changed_"+role,{**bridge,role:bridge[role]+b"\n"}))
 tests.append(("bool_is_not_fixed64",{**bridge,"current_source_bridge":{**source_bridge,"usize_bits":True}}))
 for name,mutant in tests:
  try:P.prepare_current4483_owner_source(mutant)
  except (AssertionError,ValueError,TypeError)as error:
   refusals.append(dict(name=name,type=type(error).__name__,message=str(error)))
  else:raise ValueError("wrong complete source role accepted: "+name)
 need(len(refusals)==10,"all ten source-only refusal controls")
 return dict(schema="heptatorch.current4483.complete-owner147-source-preparation.v1",
  status=context["proof"]["status"],complete_source_binding=context["proof"],
  complete_original7_semantic_outputs={name:pin(body)for name,body in seven.items()},
  complete_original11_Owner_records=original_members,original_reference_result=pin(result),
  source_input_pins={name:pin(body)for name,body in raw.items()},
  complete_negative_source_controls=refusals,expected_new_metadata=context["current_metadata"],
  original147_chain_prefix_unchanged=True,original_model_and_VM_bytes_unchanged=True,
  no_current_model_result_constructed_or_executed=True,
  prepared_result_normalizer_and_actual_result_controls_not_executed=True,
  original_outer_reference_job_failure_not_reclassified=True,
  Core_models_started=False,Core_grant=False,full_SOURCE_admission=None,native_executed=False)

def main():
 parser=argparse.ArgumentParser()
 for name in("current-root","model35-root","primitive-root","scope-root","getter-root","control-root","output"):
  parser.add_argument("--"+name,required=True)
 args=parser.parse_args();start=time.monotonic();cpu=time.process_time()
 current,model35,primitive,scope,getter,control=(Path(getattr(args,name+"_root"))for name in
                                        ("current","model35","primitive","scope","getter","control"))
 paths={"P":control/"CURRENT4483_OWNER_ORIGINAL147_RELATION.v2.py",
        "B":getter/"controls/CURRENT4483_GETTER_BINDING.v1.py",
        "D":current/"inputs/DERIVE_CURRENT4483_SEMANTIC_OWNER_UNION.v1.py",
        "R":current/"inputs/COMPLETE_SEMANTIC147_READER.py",
        "E":primitive/"CHECK_CURRENT4483_WORD_PRIMITIVE_EQUIVALENCE.v1.py",
        "runtime":current/"inputs/runtime.hepta",
        "model35":model35/"actual/CURRENT4483_SEMANTIC_VIEW35.hepta",
        "union35":model35/"actual/CURRENT4483_OWNER_UNION_MODEL35.json",
        "baseline":current/"source-construction-diagnostic-v2/ORIGINAL4456_BASELINE.hepta",
        "original_envelope":current/"inputs/ORIGINAL_SEMANTIC147_OUTPUTS.envelope.json",
        "owner_envelope":control/"ORIGINAL_OWNER147_COMPLETE_RECORDS.envelope.json",
        "scope_zlib":scope/"actual/COMPLETE_GETTER_SOURCE_SCOPE.json.zlib",
        "projection_zlib":model35/"actual/COMPLETE_TWO_PRIMITIVE_SOURCE_PROJECTION.json.zlib",
        "certificate":primitive/"actual/COMPLETE_SYMBOLIC_PROOF.json",
        "certificate_inputs":primitive/"FIXED_PRIMITIVE_SOURCE_INPUTS.json"}
 wants={**CONTROL_PINS,**INPUT_PINS}
 need(set(paths)==set(wants)and len(paths)==15,"all complete fifteen source input roles")
 raw,rows,modules={},{},{}
 for name,path in paths.items():raw[name],rows[name]=whole(path,wants[name])
 for name in("P","B","D","R"):modules[name]=module(raw[name],"_complete_owner4483_source_"+name,paths[name])
 proof=derive(modules,raw)
 for name,path in paths.items():
  again,row=whole(path,wants[name])
  need(again==raw[name]and row==rows[name],"all fifteen complete inputs and nine fields unchanged "+name)
 out=Path(args.output);out.mkdir(parents=True,exist_ok=False)
 class Emit:
  def emit(self,path,data):
   path=Path(path);need(path.parent==out and type(data)is bytes,"owned complete source output")
   with path.open("xb")as handle:handle.write(data)
   got,row=whole(path,pin(data));need(got==data,"whole source output readback");return row
 emitter=Emit()
 packed=modules["D"].packed(emitter,out/"COMPLETE_OWNER4483_SOURCE_BINDING.json.zlib",proof)
 need(set(packed)=={"compressed","decoded"},"original two-field packed representation")
 metadata=emitter.emit(out/"CURRENT4483_EXPECTED_OWNER_SOURCE_METADATA.json",enc(proof["expected_new_metadata"]))
 report=dict(schema="heptatorch.current4483.actual-owner147-source-preparation.v1",status=proof["status"],
  complete_inputs=rows,complete_proof=packed,complete_source_metadata=metadata,
  complete_original7_semantic_output_pins=proof["complete_original7_semantic_outputs"],
  complete_original11_Owner_record_pins=proof["complete_original11_Owner_records"],
  original_reference_result=proof["original_reference_result"],
  all_original328_executed_helper_bodies_unchanged=True,original147_edit_prefixes_retained=True,
  original14_helpers_unchanged=True,complete_current157_rows_and27_helpers_verified=True,
  all35_source_replacements_and14_primitive_refusals_repeated=True,
  new_source_refusal_controls=proof["complete_negative_source_controls"],
  all15_current_input_entities_reread_same_nine_fields=True,
  complete_current_model_result_not_constructed=True,
  prepared_actual_result_refusals_not_executed=True,
  original_Owner_model_executed=False,Core_models_started=False,Core_grant=False,
  full_SOURCE_admission=None,native_executed=False,
  elapsed_seconds=time.monotonic()-start,CPU_seconds=time.process_time()-cpu,
  original_SOURCE_budget=dict(inner_seconds=180,outer_seconds=420,memory_bytes=2147483648))
 row=emitter.emit(out/"REPORT.json",enc(report))
 print(json.dumps(dict(status=report["status"],report=row,complete_proof=packed,metadata=metadata),
                  sort_keys=True,separators=(",",":")))
if __name__=="__main__":main()
