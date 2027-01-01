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


import resource,signal
ROOT=Path("/tmp/heptatorch-source-current4483-adjoint-bridge-v1")
ACTUAL=ROOT/"actual-source-bridge-v1"
OUT=ROOT/"complete-proof-transport-v1"
REPORT_PIN=json.loads("{\"name\":\"actual-source-bridge-v1/REPORT.json\",\"bytes\":92459,\"sha256\":\"c568e0fa0578cd203617f426179c0ee6d1d0df7971f7f2ff87e10b64834c570e\",\"git_blob_sha\":\"02dbc2547ed57f2da7644bef766731ab02e9499d\",\"whole_Git_readback_equal\":true}")
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(90)
 started=time.monotonic();report_raw,report_read=whole(ACTUAL/"REPORT.json",REPORT_PIN)
 r=document(report_raw);need(r["status"]=="PASS_COMPLETE_CURRENT4483_ORIGINAL_ADJOINT_SOURCE_BINDING_ONLY",
                            "the complete actual source preparation result")
 p=r["outputs"]["COMPLETE_ADJOINT4483_SOURCE_BINDING.json.zlib"]
 z,zread=whole(p["compressed"]["path"],p["compressed"]);need(zread==p["compressed"],"same actual compressed output entity")
 d=zlib.decompressobj();body=d.decompress(z,p["decoded"]["bytes"]+1)
 need(p["decoded"]["bytes"]<=134217728 and d.eof and not d.unused_data and not d.unconsumed_tail
      and d.flush()==b""and pin(body)==p["decoded"],"complete decoded bytes and strict zlib EOF under original128MiB cap")
 proof=document(body);need(enc(proof)==body,"canonical complete proof inverse")
 relation=proof["complete_model_base_and_semantic_source_relation"];source=proof["complete_source_and_cutpoint_relation"]
 base=relation["before"]["whole_utf8"].encode();semantic=relation["after"]["whole_utf8"].encode()
 spec=relation["current_spec"]["whole_utf8"].encode()
 need(pin(base)==ident(relation["before"])and pin(semantic)==ident(relation["after"])
      and pin(spec)==ident(relation["current_spec"]),"all complete embedded source/spec bodies")
 actual_base,base_read=whole(r["outputs"]["CURRENT4483_ADJOINT_MODEL_BASE.hepta"]["path"],r["outputs"]["CURRENT4483_ADJOINT_MODEL_BASE.hepta"])
 actual_spec,spec_read=whole(r["outputs"]["CURRENT4483_ADJOINT_SPEC.json"]["path"],r["outputs"]["CURRENT4483_ADJOINT_SPEC.json"])
 need(actual_base==base and actual_spec==spec and base_read==r["outputs"]["CURRENT4483_ADJOINT_MODEL_BASE.hepta"]
      and spec_read==r["outputs"]["CURRENT4483_ADJOINT_SPEC.json"],"both entire actual written output entities equal embedded records")
 need(source["original_controls"]==1115 and source["original_legacy_complete_traces"]==745
      and source["original_mutants"]==5 and source["original_relation_rejections"]==17,
      "all unchanged original populations in the source binding")
 need(len(source["complete_current4483_definition_inventory"])==4483
      and len(source["complete11_original_synthetic_cutpoints"])==11
      and len(source["complete_transitive_loop_closure"])==2
      and len(source["complete_original_scalar_callee_closure"])==8
      and len(source["complete_changes_outside_original_model_closure"])==22,
      "all entire actual declared source populations")
 need(len(proof["complete12_source_input_refusals"])==12
      and all(x["rejected"]is True for x in proof["complete12_source_input_refusals"]),
      "all actual source refusal controls")
 for obj in(proof,source):
  need(obj["Core_grant"]is False and obj["Core_models_started"]is False
       and obj["native_executed"]is False and obj["full_SOURCE_admission"]is None,
       "source custody cannot grant model or SOURCE qualification")
 encoded=base64.b64encode(z);need(base64.b64decode(encoded,validate=True)==z,"canonical complete transport inverse")
 OUT.mkdir(exist_ok=False);parts=[];at=0
 for index in range((len(encoded)+524287)//524288):
  chunk=encoded[index*524288:(index+1)*524288];path=OUT/("part-%03d.base64"%index)
  with path.open("xb")as f:f.write(chunk);f.flush();os.fsync(f.fileno())
  reread,row=whole(path,pin(chunk));need(reread==chunk,"complete newly written part readback")
  parts.append(dict(index=index,offset=at,name=path.name,**pin(chunk),git_blob_sha=git(chunk),entity=row["entity"]))
  at+=len(chunk)
 joined=b"".join((OUT/p["name"]).read_bytes()for p in parts)
 need(joined==encoded and base64.b64decode(joined,validate=True)==z,"all complete transport parts inverse")
 for path,want,row in[(ACTUAL/"REPORT.json",REPORT_PIN,report_read),
   (p["compressed"]["path"],p["compressed"],zread),
   (r["outputs"]["CURRENT4483_ADJOINT_MODEL_BASE.hepta"]["path"],r["outputs"]["CURRENT4483_ADJOINT_MODEL_BASE.hepta"],base_read),
   (r["outputs"]["CURRENT4483_ADJOINT_SPEC.json"]["path"],r["outputs"]["CURRENT4483_ADJOINT_SPEC.json"],spec_read)]:
  raw,again=whole(path,want);need(again==row,"all actual source outputs remain unchanged")
 manifest=dict(schema="heptatorch.current4483.complete-adjoint-source-proof-transport.v1",
   complete_actual_report=report_read,original_compressed=zread,complete_decoded=p["decoded"],
   canonical_base64=pin(encoded),parts=parts,complete_source_output_reads=[base_read,spec_read],
   original_packed_decoded_cap=134217728,entire_actual_model_base_and_spec_equal_embedded_records=True,
   strict_one_zlib_stream_EOF=True,complete_JSON_canonical_inverse=True,
   observed_elapsed_seconds=time.monotonic()-started,Core_models_started=False,Core_grant=False,
   full_SOURCE_admission=None,native_executed=False)
 raw=enc(manifest)
 with(OUT/"TRANSPORT.json").open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need((OUT/"TRANSPORT.json").read_bytes()==raw,"whole actual transport manifest")
 print(json.dumps(dict(status="PASS_COMPLETE_PROOF_TRANSPORT_AND_ALL_OUTPUT_INVERSES",parts=len(parts),
   compressed=pin(z),decoded=pin(body),manifest=pin(raw),elapsed_seconds=manifest["observed_elapsed_seconds"])))
if __name__=="__main__":main()
