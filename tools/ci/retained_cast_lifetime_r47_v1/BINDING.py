"""Bind this GitHub Actions run's complete source and actual65; never synthesize old H records."""
import hashlib,json,struct,sys,types,zlib
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return{k:e[k]for k in("bytes","sha256")}
def module(read,e,name):
 b=read(e);m=types.ModuleType(name);m.__file__=e["path"];sys.modules[name]=m;exec(compile(b,e["path"],"exec"),m.__dict__);return m
def receipt(read,e,seconds,memory):
 r=json.loads(read(e));assert r["schema"]=="github-actions.actual-bounded-stage.r47.v1"
 assert r["timeout_seconds"]==seconds and r["memory_max_bytes"]==memory and r["exit_code"]==0 and not r["supervisor_timeout"]
 c=json.loads(read(r["observed_cgroup"]));assert c["memory_max"]==str(memory)and c["runtime_max_seconds"]==seconds
 assert c["unit"]==r["unit"]and c["actual_command"]==r["command"]and c["cwd"]==r["cwd"]
 assert r["output_complete"]and r["new_CI_execution"]and not r["original_ai395_readback"]
 for n in("stdout","stderr"):read(r[n])
 return r
def source(read,q):
 H=json.loads(read(q["static_handoff"]));I=json.loads(read(q["source_index"]));R=json.loads(read(H["report"]))
 assert H["source_index"]==R["source_index"]==q["source_index"]and H["status"]==R["status"]==I["status"]=="PASS_STATIC_SOURCE_ONLY"
 receipt(read,q["static_authority"],120,1073741824)
 C=module(read,q["candidate_module"],"exact_ci_candidate_replay");SQ=json.loads(read(H["source_request"]))
 M,PI,before,after,phases=C.composition(SQ,read)
 groups={g:{n:read(e)for n,e in I[g].items()}for g in("source82","client14","canonical_client14")}
 assert groups==after and I["limits"]==M.LIMITS==q["limits"]
 assert {k:I[k]for k in("functions","blocks","instructions","external_calls","unit_count")}==phases[-1]["proof"]["counts"]
 for expected,recorded in zip(phases,H["phases"]):
  assert json.loads(read(recorded["spec"]))==expected["spec"]and json.loads(read(recorded["proof"]))==expected["proof"]
  assert read(recorded["transform"])==expected["transform"].encode()and read(recorded["verifier"])==expected["verifier"].encode()
 iv=H["whole_inverse"];d=zlib.decompressobj();raw=d.decompress(read(iv["file"]))+d.flush()
 assert d.eof and not d.unused_data and pin(raw)==iv["decoded"];X=json.loads(raw)
 assert X["before"]=={g:{n:pin(b)for n,b in v.items()}for g,v in before.items()}
 assert X["after"]=={g:{n:pin(b)for n,b in v.items()}for g,v in after.items()}
 assert len(X["phases"])==2
 for e,p in zip(X["phases"],phases):
  assert e["name"]==p["name"]and e["changed"]=={n:dict(before=p["before"][n].decode(),after=p["after"][n].decode())for n in p["before"]if p["before"][n]!=p["after"][n]}
 for k,expected in(("compiler",M.COMPILER),("linker",M.LINKER)):assert pin(read(q[k]))["sha256"]==expected
 assert pin(groups["source82"]["tools/current_runtime/build.py"])==q["builder"]
 return dict(index=I,groups=groups,builder=M,handoff=H,fact=dict(status="PASS_NEW_CI_COMPLETE_SOURCE_TWOPHASE_ONLY",source_index=q["source_index"],
 changed_source_owners=["normalization_cast_low_r46_v1","numeric_capacity_partition_r40_v1"],all82_and28_forward_inverse=True,
 original14_limits=True,actual_ci_source=q["static_authority"],old_ai395_readback=False))
def verify(read,q):
 v=source(read,q);M,I=v["builder"],v["index"];source82=v["groups"]["source82"]
 r=receipt(read,q["cold_authority"],600,4294967296)
 H=json.loads(read(q["cold_handoff"]));R=json.loads(read(q["cold_report"]));J=json.loads(read(H["original65"]))
 assert H["report"]==q["cold_report"]and H["native"]==R["native"]==q["native"]
 assert R["status"]==H["status"]=="PASS_KIND43_GRADIENT_BINDING_ORIGINAL64_COLD_BUILD_ONLY"
 assert R["source_index"]==q["source_index"]and R["original65"]==H["original65"]and len(R["children"])==65
 assert J["status"]=="PASS_NATIVE_BUILD_ONLY"and J["all_inputs_unchanged"]and J["objects_reused"]is False
 assert len(J["processes"])==len(J["units"])+1==65 and J["units_planned"]==64 and J["limits"]==M.LIMITS
 assert J["complete_core_bodies_matched"]==4444 and J["link_exit"]==0 and J["stack"]["maximum_path_bytes"]<=M.LIMITS["stack_path_bytes"]
 root=Path(H["original65"]["path"]).parent;objects=[]
 for row,p in zip(J["units"],J["processes"][:64]):
  n=row["name"];assert p["name"]==n and p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and not p.get("timed_out",False)
  b=source82["tools/current_runtime/source/units/"+n+".hepta"]
  assert pin(b)==dict(bytes=p["input_bytes"],sha256=p["input_sha256"])and row["source_sha256"]==pin(b)["sha256"]
  assert read(dict(path=str(root/(n+".hepta")),**pin(b)))==b
  ob=read(dict(path=str(root/(n+".o")),bytes=row["object_bytes"],sha256=row["object_sha256"]))
  assert pin(ob)==dict(bytes=p["stdout_bytes"],sha256=p["stdout_sha256"])and len(ob)<=M.LIMITS["object_bytes"]
  assert ob[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<2H",ob,16)==(1,62)
  assert read(dict(path=str(root/(n+".stderr")),bytes=p["stderr_bytes"],sha256=p["stderr_sha256"]))==b"";objects.append(ob)
 payload=b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(x))+x for x in objects)
 p=J["processes"][-1];assert p["name"]=="link"and p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and not p.get("timed_out",False)
 assert read(dict(path=str(root/"link.request.bin"),bytes=p["input_bytes"],sha256=p["input_sha256"]))==payload and len(payload)<=M.LIMITS["link_bytes"]
 nb=read(q["native"]);assert pin(nb)==dict(bytes=J["native_bytes"],sha256=J["native_sha256"])==dict(bytes=p["stdout_bytes"],sha256=p["stdout_sha256"])
 assert len(nb)<=M.LIMITS["image_bytes"]and nb[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<2H",nb,16)==(2,62)
 assert read(dict(path=str(root/"link.stderr"),bytes=p["stderr_bytes"],sha256=p["stderr_sha256"]))==b""
 for i,c in enumerate(R["children"]):
  tool=str(root/"toolchain"/("stack-module-compiler"if i<64 else"stack-linker-session"))
  assert c==dict(executable=tool,argv=[tool],cwd=str(root),env={"PATH":""})
 for n,e in J["inputs"].items():read(dict(path=n,**e))
 for e in R["watched_inputs"].values():read(e)
 return M,I,dict(status="PASS_NEW_CI_RETAINED_CAST_SOURCE_AND_ACTUAL65_ONLY",source=v["fact"],native=q["native"],source_index=q["source_index"],cold_authority=q["cold_authority"],new_CI_execution=True,original_ai395_jobs_recovered=False)
