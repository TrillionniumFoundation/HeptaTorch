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


import resource,signal,traceback
ROOT=Path("/tmp/heptatorch-source-current4483-adjoint-bridge-v1")
ORIG=ROOT/"original-recovery"
SUPPORT=ROOT/"source-inputs"
OUT=ROOT/"restored-source-inputs-v2"
READS=[]
SUPPORT_PLAN={"bytes":5075,"sha256":"4924bac715973733295cde475c071d47d29aa675ac03f532cc8b21b1a4b11818"}
RESULT_ENVELOPE_SHA256="e43b893f609f100221a15c8d0891fa31d479399580ade1ab71a0f3b3b832fdde"

def read(path,want):
 raw,row=whole(path,want);READS.append(row);return raw
def put(name,raw):
 path=OUT/name
 with path.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 reread,row=whole(path,pin(raw));need(reread==raw,"entire written output")
 return row
def unzip(raw,want):
 d=zlib.decompressobj();body=d.decompress(raw,want["bytes"]+1)
 need(d.eof and not d.unused_data and not d.unconsumed_tail and d.flush()==b""
      and pin(body)==ident(want),"one exact complete bounded original zlib stream")
 return body
def b64(text):
 need(type(text)is str,"base64 text")
 b=base64.b64decode(text,validate=True);need(base64.b64encode(b).decode()==text,"canonical complete base64")
 return b
def pages(raw_pages,source):
 chunks=[];at=0
 for raw in raw_pages:
  p=document(raw);b=b64(p["data_base64"]);last=at+len(b)==source["bytes"]
  need(p["offset"]==at and p["next_offset"]==at+len(b)
       and len(b)==min(65536,source["bytes"]-at)
       and p["size"]==source["bytes"] and p["path"]==source["path"]
       and p["version"]==source["version"] and p["eof"]is last
       and p["chunk_sha256"]==hashlib.sha256(b).hexdigest(),
       "every original full fixed-version page, hash, offset and EOF")
  chunks.append(b);at+=len(b)
 result=b"".join(chunks)
 need(at==source["bytes"] and pin(result)==ident(source),"complete original page stream")
 return result
def materialize_support():
 raw=(ROOT/"SOURCE_SUPPORT_MATERIALIZATION_PLAN.json").read_bytes()
 need(pin(raw)==SUPPORT_PLAN,"whole independently frozen support plan")
 plan=document(raw);need(plan["schema"]=="heptatorch.source4483.complete-bridge-support-materialization.v1"
                        and len(plan["files"])==21,"all complete fixed support roles")
 changes=[];result={};names=set()
 for row in plan["files"]:
  name=row["name"];need(name not in names and not name.startswith("/")
    and all(s not in("","..",".")for s in name.split("/")),"unique relative materialization role");names.add(name)
  path=SUPPORT/name;st=path.lstat();need(stat.S_ISREG(st.st_mode)and st.st_nlink==1,"new ordinary support input")
  b=path.read_bytes()
  if pin(b)!=ident(row):
   need(b.endswith(b"\n")and pin(b[:-1])==ident(row)and git(b[:-1])==row["git_blob_sha"],
        "only the independently verified tool-added one terminal LF")
   changes.append(dict(path=str(path),before=pin(b),after=ident(row),
    operation="remove-one-observed-transport-added-terminal-LF"))
   with path.open("r+b")as f:f.truncate(len(b)-1);f.flush();os.fsync(f.fileno())
  result[name]=read(path,row)
 return result,changes
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(90)
 t=time.monotonic();cpu=time.process_time();OUT.mkdir(exist_ok=False);report={"status":"FAILED"}
 try:
  support,changes=materialize_support()
  A=module(support["controls/ADJOINT_CURRENT147_RELATION.py"],"_original_adjoint147_source_input_prepare",SUPPORT/"controls/ADJOINT_CURRENT147_RELATION.py")
  R=module(support["controls/R.py"],"_original_complete_semantic147_archive_reader",SUPPORT/"controls/R.py")
  D=module(support["controls/D.py"],"_complete_current4483_source33_projection",SUPPORT/"controls/D.py")
  need(pin(support["controls/ADJOINT_CURRENT147_RELATION.py"])==dict(bytes=29484,sha256="55cad7150d242386d9306804157b02740eaacf70e6da428455a6850957ed7819"),
       "unchanged complete original Adjoint relation")
  seven=R.verify(support["ORIGINAL147_SEMANTIC_OUTPUTS.envelope.json"])
  reference_semantic=seven["CURRENT_SEMANTIC_VIEW.hepta"]
  need(pin(reference_semantic)==A.CURRENT_SEMANTIC,"whole original147 semantic endpoint")
  physical=read(Path("/tmp/heptatorch-source-finite53062821796-recovery-v1/restored/runtime.hepta"),
     dict(bytes=15674964,sha256="917d6c66328fd743545e338ba41b0d05179e8090ed2699c5cce6c80305fc71d2"))
  reference_physical,semantic33,stages33=D.project33(physical,reference_semantic,document(seven["COMPLETE_SOURCE_RELATION.json"]))
  transport=document(support["model35/proof-transport/TRANSPORT.json"]);praw=[]
  need(transport["schema"]=="heptatorch_current4483_model35_complete_zlib_original_transport_v1"
       and transport["pages"]==26 and len(transport["groups"])==4,"entire original26 page transport")
  for group in transport["groups"]:
   raw=support["model35/"+group["name"]];need(pin(raw)==ident(group)and git(raw)==group["git_blob_sha"],"whole original page group")
   obj=document(raw);need(obj["source"]==transport["original"]and obj["failures"]==[],"one fixed complete source group")
   need(obj["requested_offsets"]==[r["offset"]for r in obj["records"]],"complete original requested offset list")
   need(len(obj["records"])==group["pages"]and obj["requested_offsets"][0]==group["start_offset"],"complete group position")
   for record in obj["records"]:
    original=record["original_response_utf8"];page=document(original);b=b64(page["data_base64"])
    need(record["offset"]==page["offset"]and record["bytes"]==len(b)and record["sha256"]==hashlib.sha256(b).hexdigest(),"complete outer page record")
    praw.append(original)
   need(document(praw[-1])["next_offset"]==group["end_offset"],"whole group end")
  need(len(praw)==26,"all original proof pages");packed_projection=pages(praw,transport["original"])
  need(git(packed_projection)==transport["original"]["git_blob_sha"],"whole compressed projection Git identity")
  projection_raw=unzip(packed_projection,transport["decoded"]);projection=document(projection_raw)
  body=physical;stages=projection["all35_complete_projection_bodies_and_stages"]
  need(len(stages)==35 and len({x["function"]for x in stages})==35,"all35 full projection functions")
  for row in stages:
   before=row["physical"]["text"].encode();after=row["semantic"]["text"].encode()
   need(pin(body)==row["before"]and pin(before)==ident(row["physical"])and pin(after)==ident(row["semantic"])and body.count(before)==1,"one exact full projection preimage")
   body=body.replace(before,after,1);need(pin(body)==row["after"],"entire projected runtime identity")
  model35=body
  need(pin(model35)==dict(bytes=15690136,sha256="dbd1d67d24a8c51367276aebfd0114520ab11d8da8861708827e1a950d9544e3"),"entire fixed current4483 model35")
  for row in reversed(stages):
   before=row["physical"]["text"].encode();after=row["semantic"]["text"].encode()
   need(pin(body)==row["after"]and body.count(after)==1,"one exact full inverse preimage")
   body=body.replace(after,before,1);need(pin(body)==row["before"],"entire reverse identity")
  need(body==physical,"full35 inverse returns complete actual physical source")
  scope_t=document(support["scope/COMPLETE_PROOF_BINARY_PAGES.json"])
  scope_meta=document(support["scope/COMPLETE_PROOF_TRANSPORT_INVERSE.json"])
  need(scope_t["from"]==0 and scope_t["to"]==420896 and scope_t["last_page_EOF"]is True,"complete original scope boundary")
  packed_scope=pages(scope_t["pages_raw_json"],dict(path=scope_t["path"],version=scope_t["version"],**scope_meta["compressed"]))
  need(git(packed_scope)==scope_meta["compressed"]["computed_git_blob_sha"],"whole scope compressed Git identity")
  scope_raw=unzip(packed_scope,scope_meta["decoded"])

  manifest_raw=read(ORIG/"adjoint-carrier/MANIFEST.json",
    dict(bytes=5161,sha256="d3ee3c400ee05ce5f142475262dfcf35696f3d0f17cc5ba12a108db13592490c",
         git_blob_sha="3e045129e78967b5fee6033efb1dcd3c81fe21e0"))
  manifest=document(manifest_raw);need(len(manifest["chunks"])==15,"complete original15 Adjoint archive chunks")
  strings=[];at=0
  for index,row in enumerate(manifest["chunks"]):
   need(row["index"]==index and row["offset"]==at,"all original archive chunk positions")
   raw=read(ORIG/"adjoint-carrier"/row["name"],dict(**ident(row),git_blob_sha=row["git_blob"]))
   strings.append(raw);at+=len(raw)
  joined=b"".join(strings);need(pin(joined)==manifest["base64"],"whole original Adjoint archive base64")
  packed=b64(joined.decode());need(pin(packed)==manifest["complete_original_compressed"],"whole original Adjoint compressed archive")
  relation147_raw=unzip(packed,manifest["complete_original_decoded"]);rel147=document(relation147_raw)
  need(set(rel147)=={"before","after","original_spec","prior_spec","current_spec",
      "original_two_exact_function_inverses","both_inverse_orders_equal","all4470_definitions_equal_current","verifier"},
      "entire original147 source relation roles")
  need(rel147["original_two_exact_function_inverses"]is True and rel147["both_inverse_orders_equal"]is True
       and rel147["all4470_definitions_equal_current"]is True and rel147["verifier"]==A.MODEL,
       "all original147 source relation declarations")
  old_spec_raw=read(ORIG/"PRIOR_COMPOSED_SPEC.original.json",
      dict(bytes=24829,sha256="aafa9e42ef96715ef63bf733fbbdbb7b653481fe1eb5158210adc9d267698b25",
           git_blob_sha="c53bd06844f4f5adc4ebe66143a3585b0ec99c76"))
  historical_raw=read(ORIG/"HISTORICAL_COMPOSED_SPEC.original.json",
      dict(bytes=24829,sha256="fc0530a61fe218a288e0bc1979781a4b54047f59c053016d69b51117bb6f6ed6",
           git_blob_sha="fc1f714ab4f374725d411c8b263fbe5de82008e1"))
  old_spec=document(old_spec_raw)
  need(A.whole_record(rel147["after"])==reference_semantic
       and A.whole_record(rel147["prior_spec"])==old_spec_raw
       and A.whole_record(rel147["original_spec"])==historical_raw,
       "whole original archive and independently restored source/spec endpoints")
  need(A.invert_two(reference_semantic,old_spec)==A.whole_record(rel147["before"]),
       "both original147 main inverses equal actual archived complete model base")
  owner_raw=read(ORIG/"prior-owner-complete-v1/COMPLETE_DECODED.json",
       dict(bytes=34053785,sha256="b52254cf46554507b9ed3530a55624d62b8669fdbf6f35f1fed5fe082e01b35d"))
  owner=document(owner_raw);baseline=A.whole_record(owner["baseline"])
  need(pin(baseline)==dict(bytes=15614669,sha256="b519dc44011f46cf2e56893835eabc5ccc9d35619be43bc5bcd95fd32a546e8a"),"whole original4456 baseline")
  old_semantic=A.whole_record(owner["complete_current_semantic_runtime"])
  need(pin(old_semantic)==dict(bytes=15668588,sha256="e110fa73816c710b41e857ef2c949936905446083f14287cbfa9d5ea41d36fa4")
       and len(A.functions(old_semantic))==4460,"whole independently archived original4460 semantic")
  old_base=A.invert_two(old_semantic,old_spec)
  need(pin(old_base)==old_spec["parent_runtime"]==dict(bytes=15664357,sha256="c770909633f096f9b221da1a1c8fd66bb43e5edb27dc84371c5ba6ef190bf6a1"),
       "both original loop inverses restore exact original model base")
  historical=document(historical_raw);effective=copy.deepcopy(historical);effective["parent_runtime"]=old_spec["parent_runtime"]
  need(enc(effective)==old_spec_raw,"whole original historical spec inverse")
  prior_relation_raw=enc(dict(before=dict(pin(old_base),whole_utf8=old_base.decode()),
     after=dict(pin(old_semantic),whole_utf8=old_semantic.decode()),
     original_spec=dict(pin(historical_raw),whole_utf8=historical_raw.decode()),
     current_spec=dict(pin(old_spec_raw),whole_utf8=old_spec_raw.decode()),
     original_two_exact_function_inverses=True,all4460_definitions_equal_current=True,verifier=A.MODEL))
  need(pin(prior_relation_raw)==dict(bytes=32709790,sha256="d41ab4bb7209945f243a9b210fb95ab01229c72cd3b30c2455f5610a7d34eaf5"),
       "exact entire original relation byte reconstruction")
  prior_relation_z=zlib.compress(prior_relation_raw,1)
  need(pin(prior_relation_z)==dict(bytes=7415199,sha256="3161f120c04b00d81c6db3f5b4bc9c94ee51e038ca47a445186892b4c0d6370c")
       and unzip(prior_relation_z,pin(prior_relation_raw))==prior_relation_raw,
       "exact entire original level1 compressed relation and full inverse")
  result_env_raw=read(ORIG/"ADJOINT147_COMPLETE_RESULT.envelope.json",
       dict(bytes=241546,sha256=RESULT_ENVELOPE_SHA256,git_blob_sha="654ce9d5fa93a8dc440a057e0ddc36592faf852a"))
  result_env=document(result_env_raw);result_z=b64(result_env["data_base64"])
  need(pin(result_z)==ident(result_env["original"])==dict(bytes=180208,sha256="0387d01d375b7bfb75ee810af8d128bf9dadf09c5974a646c95c5c3cc5311c3e"),
       "original147 complete compressed model result")
  result_raw=unzip(result_z,result_env["decoded"]);result=document(result_raw)
  prior_result_raw=enc(dict(current=result["prior_e09_current"],original=result["historical_original"],
     only_source_identities_changed=result["prior_only_source_identities_changed"]))
  need(pin(prior_result_raw)==dict(bytes=905979,sha256="2869885f3995bbdf86b6ac7b0fd95e92f19503efa8da58b3c62d0b0cb118197b"),
       "entire three-field original prior result")
  matches=[(level,zlib.compress(prior_result_raw,level))for level in range(10)]
  matches=[(level,z)for level,z in matches if pin(z)==dict(bytes=71774,sha256="acc94b73137a60f0a1fae1d9aaf31c769b3437122287ef3ad7a9cf7f82981d81")]
  need(len(matches)==1,"exact uniquely reproduced prior compressed result")
  level,prior_result_z=matches[0];need(unzip(prior_result_z,pin(prior_result_raw))==prior_result_raw,"entire prior result inverse")
  reference_result=support["controls/REFERENCE147_MODEL_RESULT.json"]
  archived_current=result["current"]
  need(pin(enc(archived_current))==dict(bytes=409304,sha256="795984b46622f282b8c211b9f1ac2cea3cd6838a78a9186afe1123e15a8de7b1"),
       "complete distinct earlier r54-c8fd result, retained under its original identity")
  reference_obj=document(reference_result)
  need(archived_current["runtime"]==dict(bytes=15724625,sha256="73f18c5159785ea7b6143baa3fddee42d97ec8caeb0abd1d3e315bc84e1b358f")
       and archived_current["spec"]==dict(bytes=24829,sha256="d73d3b28d68baf1f68d15868778a6b2ab33251d2d0903a767bdb96171808f023"),
       "earlier actual r54-c8fd source context remains distinct")
  need(reference_obj["runtime"]==ident(rel147["before"])
       and reference_obj["spec"]==ident(rel147["current_spec"]),
       "actual source147 result binds the separate complete147 source and spec archive")
  comparison=copy.deepcopy(archived_current)
  changes_between_actual_contexts=[]
  for field in("runtime","spec"):
   changes_between_actual_contexts.append(dict(path="/"+field,
      before=copy.deepcopy(archived_current[field]),after=copy.deepcopy(reference_obj[field])))
   comparison[field]=copy.deepcopy(reference_obj[field])
  need(enc(comparison)==reference_result,
       "all complete original fields agree after only explicitly distinct source-context identities")
  context_comparison=dict(earlier_r54_c8fd=pin(enc(archived_current)),
      prepared147=pin(reference_result),source_identity_differences=changes_between_actual_contexts,
      all_other_complete_fields_equal=True,original_records_not_modified=True)
  data={"REFERENCE147_PHYSICAL.hepta":reference_physical,"REFERENCE147_SEMANTIC.hepta":reference_semantic,
    "CURRENT4483_SEMANTIC35.hepta":model35,"COMPLETE_PROJECTION35.json":projection_raw,
    "COMPLETE_GETTER_SCOPE.json":scope_raw,"PRIOR_COMPLETE_SOURCE_RELATION.json.zlib":prior_relation_z,
    "PRIOR_COMPLETE_RESULT.json.zlib":prior_result_z,"PRIOR_COMPOSED_SPEC.json":old_spec_raw,
    "REFERENCE147_MODEL_RESULT.json":reference_result,"ORIGINAL4456_BASELINE.hepta":baseline}
  outputs={name:put(name,body)for name,body in data.items()}
  for row in list(READS):
   body,after=whole(row["path"],row);need(after==row,"all exact original materialized input entities reread")
  report=dict(schema="heptatorch.current4483.complete-adjoint-source-input-restoration.v1",
    status="PASS_EXACT_ORIGINAL8_INPUTS_AND_CURRENT35_COMPLETE_BYTES",
    outputs=outputs,original_reference_context_prepare_executed=False,original_source_models_executed=False,
    all_original15_archive_parts=True,all_original26_projection_pages=True,
    complete33_projection_count=len(stages33),complete35_forward_and_inverse=True,
    original7_semantic_member_pins={name:pin(body)for name,body in seven.items()},
    original147_source_relation=pin(relation147_raw),original_prior_relation=pin(prior_relation_raw),
    original_prior_result=pin(prior_result_raw),original_prior_result_zlib_level=level,
    distinct_original_context_comparison=context_comparison,
    observed_transport_LF_adjustments=changes,inputs=READS,
    RLIMIT_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),
    RLIMIT_AS=list(resource.getrlimit(resource.RLIMIT_AS)),
    component_budget=dict(cpu_seconds=60,alarm_seconds=90,address_space_bytes=2147483648),
    Linux_aggregate_qualification=False,historical_physical_identity_transferred=False,
    Core_models_started=False,Core_grant=False,native_executed=False,full_SOURCE_admission=None)
 except BaseException as e:
  report=dict(schema="heptatorch.current4483.complete-adjoint-source-input-restoration.v1",
    status="FAILED",error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc(),inputs=READS,
    Core_models_started=False,Core_grant=False,native_executed=False,full_SOURCE_admission=None)
  raise
 finally:
  report.update(elapsed_seconds=time.monotonic()-t,cpu_seconds=time.process_time()-cpu,
    maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
  result=put("REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=result)))
if __name__=="__main__":main()
