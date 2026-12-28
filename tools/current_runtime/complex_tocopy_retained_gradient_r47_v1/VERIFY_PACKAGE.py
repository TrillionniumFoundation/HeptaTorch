"""Read-only replay of this frozen three-function proposal and caller model."""
import hashlib,json,pathlib,sys,types
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode("ascii")
def mod(name,raw):
 m=types.ModuleType(name);exec(compile(raw,"<"+name+">","exec"),m.__dict__);return m
def main():
 assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
 assert len(sys.argv)==1
 root=pathlib.Path(__file__).resolve().parent
 L=json.loads((root/"LOCK.json").read_bytes());mb=(root/"MANIFEST.json").read_bytes();assert pin(mb)==L["manifest"]
 manifest=json.loads(mb);assert {str(p.relative_to(root)) for p in root.rglob("*") if p.is_file()}==set(manifest["files"])|{"MANIFEST.json","LOCK.json"}
 raw={}
 for n,p in manifest["files"].items():
  f=root/n;assert not f.is_symlink() and f.resolve().is_relative_to(root)
  raw[n]=f.read_bytes();assert pin(raw[n])==p,n
 S=json.loads(raw["source/PATCH_SPEC.json"]);E=json.loads(raw["source/SOURCE_EVIDENCE.json"]);I=json.loads(raw["PARENT_SOURCE_INDEX.json"])
 assert pin(raw["PARENT_SOURCE_INDEX.json"])=={k:S["parent_source_index"][k]for k in ("bytes","sha256")}
 T=mod("retained_transform",raw["source/TRANSFORM.py"]);V=mod("retained_verify",raw["source/INDEPENDENT_VERIFY.py"]);M=mod("retained_model",raw["source/MODEL.py"])
 v=V.verify(S,E);m=M.verify(S,E,raw["evidence/FROZEN_INTERPRETER.py"])
 assert enc(v)==raw["records/readonly-v3/INDEPENDENT_PROOF.json"]
 assert enc(m)==raw["records/readonly-v3/BOUNDED_MODEL.json"]
 for r in S["functions"]:
  before=raw["source/before/"+r["name"]+".hepta"].decode("ascii");after=raw["source/after/"+r["name"]+".hepta"].decode("ascii")
  assert T.forward_function(r["name"],before,S)==after and T.inverse_function(r["name"],after,S)==before
 for n in S["owners"]:
  before=E["owners"][n]["whole_before"];after=T.forward_owner(n,before,S)
  assert T.inverse_owner(n,after,S)==before
  assert pin(before.encode())=={k:I["source82"][n][k]for k in ("bytes","sha256")}
 for n in ("CONTROL_INVERSE.json","MODEL_INVERSE.json"):
  C=json.loads(raw[n]);before=C["whole_before"];after=C["whole_after"]
  assert pin(before.encode())==C["before"] and pin(after.encode())==C["after"]
  x=before
  for e in C["exact_edits"]:assert x.count(e["before"])==1;x=x.replace(e["before"],e["after"],1)
  assert x==after
  for e in reversed(C["exact_edits"]):assert x.count(e["after"])==1;x=x.replace(e["after"],e["before"],1)
  assert x==before
 for version,exit_code in ((1,1),(2,1),(3,0)):
  prefix="records/readonly-v"+str(version)+"/";A=json.loads(raw[prefix+"ACTUAL_READBACK_API.json"]);r=A["read"];start=A["start"];Q=A["launch"]
  assert start["session_id"]==r["session_id"] and r["output_complete"] and r["status"]["state"]=="exited"
  assert r["status"]["exit_code"]==exit_code and r["status"]["capture_error"] is None
  out=bytes.fromhex(r["bytes_hex"]);assert out==raw[prefix+"PTY_OUTPUT.log"] and pin(out)["sha256"]==r["chunk_sha256"]
  assert r["offset"]==0 and r["next_offset"]==r["available_end"]==len(out)
  assert Q["executable"]=="/usr/bin/timeout" and Q["args"][:7]==["--signal=TERM","60s","/usr/bin/python3","-I","-S","-B","-c"]
  assert Q["args"][7].encode()==raw[prefix+"CONTROLLER.py"] and Q["args"][8].encode()==raw[prefix+"REQUEST.json"]
 R=json.loads(raw["records/readonly-v3/REPORT.json"])
 for k,n in (("source_proof","SOURCE_PROOF.json"),("verifier","INDEPENDENT_PROOF.json"),("bounded_model","BOUNDED_MODEL.json")):assert pin(raw["records/readonly-v3/"+n])=={f:R["outputs"][k][f]for f in ("bytes","sha256")}
 assert all(R[k] is None for k in ("source_gate","cold","native"))
 print(json.dumps({"status":"PASS_PACKAGE_SOURCE_INVERSE_AND_BOUNDED_REPLAY_ONLY","files":len(manifest["files"])+2,"retained_states":len(m["retained_rows"]),"retained_admitted":m["retained_admitted"],"retained_preserved":m["retained_preserved"],"assignments":len(m["assignment_donor_equivalence"]),"add_dispatch":len(m["add_into_dispatch"]),"mutations":len(m["guard_mutations"]),"source_gate":None,"cold":None,"native":None},sort_keys=True))
if __name__=="__main__":main()
