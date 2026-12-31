#!/usr/bin/env python3
"""Restore exact original Owner inputs from fixed complete recorded bytes.
This creates input bytes only; it does not run an Owner or other HIA model.
"""
import argparse, base64, contextlib, hashlib, json, os, resource, signal, stat, time, types, zlib
from pathlib import Path

PINS = {
 "envelope": (3602166,"6c79f2d4ec46d081ba3c77b45dbfc268ca507c6a18c8cb561b47f76375d44790"),
 "physical": (15711275,"1cf8f396d9e480e1ff2436d54e042daa4ed3f01b18b06ea3abc283431c50a755"),
 "semantic": (15727498,"d69640eab3b96bce0aa8ccb3cf5982c297485d90b451de8384590b298fcf4f12"),
 "baseline": (15614669,"b519dc44011f46cf2e56893835eabc5ccc9d35619be43bc5bcd95fd32a546e8a"),
 "union": (4894889,"d88a7f347054cc752fa92323960d557cc57266cb5adcc9c4fe6e45797006201d"),
 "projection": (75067,"31eca3aad42eab57fa1f98fcdcfe38659c6d9744e05850c810d7a8ef3ccb1103"),
 "factory": (54235,"7ee05dc5700c721f991f488abe0475c8f2f6db215016e09ad1167691cc6cc8ed"),
 "owner_envelope": (606872,"bbcd248433094bf8043d80bb7b0d89836c53dae5194c96d7656cbd381b0ef97f"),
 "owner_return": (3033625,"c1fd7a73457beba787b04168f19328284cf111f95b7e8c127076d1d1536899d4")
}
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
def need(v,m):
 if not v: raise ValueError(m)
def pin(b): return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def expected(key): return dict(zip(("bytes","sha256"),PINS[key]))
def enc(v): return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pairs(items):
 d={}
 for k,v in items:
  need(k not in d,"unique JSON keys");d[k]=v
 return d
def parse(b): return json.loads(b.decode("utf-8","strict"),object_pairs_hook=pairs,parse_constant=lambda _:need(False,"finite JSON"))
def stable(s): return {k:getattr(s,k) for k in FIELDS}
class Reader:
 def __init__(self): self.rows={}
 def read(self,path,identity):
  p=Path(path);need(p.is_absolute() and p.resolve(strict=True)==p,"canonical absolute input")
  a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"single-link regular original")
  with p.open("rb") as f:
   need(stable(os.fstat(f.fileno()))==stable(a),"same opened file")
   raw=f.read(identity["bytes"]+1)
   need(stable(os.fstat(f.fileno()))==stable(a),"stable opened file")
  need(stable(p.lstat())==stable(a) and pin(raw)==identity,"full fixed bytes and version")
  row=dict(path=str(p),**identity,stat=stable(a))
  need(str(p) not in self.rows or self.rows[str(p)]==row,"same fixed input")
  self.rows[str(p)]=row;return raw
 def finish(self):
  initial=dict(self.rows)
  for row in initial.values(): self.read(row["path"],{k:row[k]for k in("bytes","sha256")})
  need(initial==self.rows,"all inputs reread with original integer versions");return list(initial.values())
def unpack(raw,wanted,encoded_key="data_base64"):
 j=parse(raw);compressed=base64.b64decode(j[encoded_key],validate=True)
 need(base64.b64encode(compressed).decode()==j[encoded_key],"canonical original base64")
 need(pin(compressed)=={k:j["compressed"][k]for k in("bytes","sha256")},"complete compressed bytes")
 d=zlib.decompressobj();result=d.decompress(compressed,wanted["bytes"]+1)
 need(d.eof and not d.unconsumed_tail and not d.unused_data and d.flush()==b"","single complete bounded zlib stream")
 need(pin(result)==wanted and {k:j["decoded"][k]for k in("bytes","sha256")}==wanted,"complete decoded identity")
 need(zlib.adler32(result)&0xffffffff==int.from_bytes(compressed[-4:],"big"),"complete Adler32")
 return result
def put(p,b):
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"complete create-only readback");return dict(path=str(p),**pin(b))
def main(q):
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(90)
 wall=time.monotonic();cpu=time.process_time();read=Reader()
 root=Path(q["archive"]);repo=Path(q["repo"]);out=Path(q["output"])
 need(not out.exists(),"fresh recovery output")
 factory=read.read(root/"factory.py",expected("factory"))
 F=types.ModuleType("_original_owner134_factory");F.__file__="COPY_PHASE64_COMPLETE_SEMANTIC_UNION_FACTORY.py"
 exec(compile(factory,F.__file__,"exec"),F.__dict__)
 physical=unpack(read.read(root/"runtime.after.zlib-base64.json",expected("envelope")),expected("physical"))
 union_raw=read.read(root/"union.json",expected("union"));union=parse(union_raw)
 projection_raw=read.read(root/"projection.json",expected("projection"));projection=parse(projection_raw)
 need(len(union["functions"])==134 and len(union["new_helpers"])==14 and union["parent_runtime"]==expected("baseline"),"all original134/14 and baseline")
 need(len(projection["functions"])==33,"all original33 projections")
 semantic=physical;projection_steps=[]
 target="native_f32_graph_external_owner_r46_v1"
 # Query's complete actual body is recorded in the canonical original current134 delta.
 delta_path=root/"delta.json"
 delta_raw=read.read(delta_path,dict(bytes=40548158,sha256="84091cbb462e44ddcb5a9974e62ae7c3c099f10d1e0c0f9b557edd1c0006809b"))
 delta=parse(delta_raw);original_projection=delta["complete33_projections"]
 need(len(original_projection)==33 and {r["function"]for r in original_projection}==set(projection["functions"]),"all original actual projection rows")
 for row in original_projection:
  name=row["function"];a=row["actual_physical"]["text"].encode();b=row["semantic"]["text"].encode()
  need(pin(a)==F.ident(row["actual_physical"]) and pin(b)==F.ident(row["semantic"]),"complete original projection endpoints")
  need(row["semantic"]==projection["functions"][name]["semantic"] and row["prior_reference_physical"]==projection["functions"][name]["physical"],"original complete projection relation")
  if name==target:need(pin(a)==dict(bytes=13750,sha256="ece5b2455037730992eb4599031d0ffb0fce0cb0d83ab2a205e0778cbe6022f6"),"actual complete Query body")
  else:need(row["actual_physical"]==projection["functions"][name]["physical"],"other32 original physical bodies")
  semantic=F.once(semantic,a,b);projection_steps.append(dict(function=name,physical=pin(a),semantic=pin(b)))
 need(pin(semantic)==expected("semantic"),"entire original semantic bytes")
 reversed_semantic=semantic
 for row in reversed(original_projection):reversed_semantic=F.once(reversed_semantic,row["semantic"]["text"].encode(),row["actual_physical"]["text"].encode())
 need(reversed_semantic==physical,"whole original33 forward and inverse")
 del reversed_semantic
 baseline=semantic;positions=[]
 for name,row in union["functions"].items():
  a,b=(row[k]["text"].encode()for k in("before","after"))
  need(pin(a)==F.ident(row["before"]) and pin(b)==F.ident(row["after"]),"complete original function endpoints")
  v=a
  for e in row["exact_edits"]:v=F.once(v,e["before"].encode(),e["after"].encode())
  need(v==b,"all original exact edits")
  for e in reversed(row["exact_edits"]):v=F.once(v,e["after"].encode(),e["before"].encode())
  need(v==a,"all original exact inverses")
  need(baseline.count(b)==1,"one whole original function position");at=baseline.index(b)
  baseline=F.once(baseline,b,a);positions.append(dict(kind="function",name=name,offset=at,removed=pin(b),inserted=pin(a)))
 helpers=[]
 for name,row in union["new_helpers"].items():
  body=row["text"].encode();need(pin(body)==F.ident(row) and baseline.count(body)==1,"entire helper at unique position")
  helpers.append((baseline.index(body),name,body))
 for at,name,body in sorted(helpers,reverse=True):
  need(baseline[at:at+len(body)]==body,"recorded whole helper position")
  baseline=baseline[:at]+baseline[at+len(body):]
  positions.append(dict(kind="helper",name=name,offset=at,removed=pin(body)))
 need(pin(baseline)==expected("baseline"),"entire exact original4456 baseline")
 rebuilt=baseline
 for step in reversed(positions):
  name=step["name"];at=step["offset"]
  if step["kind"]=="helper":
   b=union["new_helpers"][name]["text"].encode();rebuilt=rebuilt[:at]+b+rebuilt[at:]
  else:
   a,b=(union["functions"][name][k]["text"].encode()for k in("before","after"))
   need(rebuilt[at:at+len(a)]==a,"whole original positional replay preimage")
   rebuilt=rebuilt[:at]+b+rebuilt[at+len(a):]
 need(rebuilt==semantic and len(positions)==148,"complete original148 positional recovery")
 owner_env=repo/"tools/current_runtime/r54_copy_phase64_owner134_actual_v1/COMPLETE_OWNER_RETURNED_RESULT.envelope.json"
 owner_return=unpack(read.read(owner_env,expected("owner_envelope")),expected("owner_return"),"whole_compressed_base64");parse(owner_return)
 before=read.finish()
 out.mkdir()
 outputs={n:put(out/n,b)for n,b in(("OWNER_BASELINE.original.hepta",baseline),("OLD_PHYSICAL_1cf8.hepta",physical),("OLD_SEMANTIC_d696.hepta",semantic),("OWNER134_RETURNED.json",owner_return))}
 report=dict(schema="heptatorch.current110.exact-original-owner-input-recovery.v2",status="PASS_COMPLETE_FIXED_ORIGINAL_INPUT_BYTES_ONLY",
  original_archive=dict(bytes=49728384,sha256="da7c8053fdd7a91d3b6ad4d15969943d54781b8d62c241f703fcdc1167b4baf3"),
  input_rows=before,read_count=2*len(before),outputs=outputs,complete33_projection_rows=projection_steps,complete148_recovery_positions=positions,
  original_factory=pin(factory),full_function_edit_chains_replayed=True,full_original_semantic_reconstructed=True,
  helper_positions_not_assumed_at_tail=True,resource=dict(cpu_seconds=60,wall_seconds=90,memory_bytes=2147483648),
  cpu_seconds=time.process_time()-cpu,elapsed_seconds=time.monotonic()-wall,maximum_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
  Owner_model_executed=False,full_SOURCE_admission=None,original32_admission=None,native_executed=False)
 put(out/"REPORT.json",enc(report));signal.alarm(0)
 print(json.dumps(dict(status=report["status"],outputs=outputs,cpu_seconds=report["cpu_seconds"],elapsed_seconds=report["elapsed_seconds"]),sort_keys=True))
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--archive",required=True);p.add_argument("--repo",required=True);p.add_argument("--output",required=True)
 main(vars(p.parse_args()))
