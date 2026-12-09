#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,importlib.util,re,sys
B=Path("/home/qq/heptatorch-cbbf7222-20261208");R=B/"development";C=R/"tools/current_runtime/empty_saved_view_lifetime";O=B/"empty-saved-view-bounds-parent-comparison-v1";O.mkdir(exist_ok=False)
def sha(b):return hashlib.sha256(b).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True)+"\n")
def load(p,n):
 t=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(t);sys.modules[n]=m;t.loader.exec_module(m);return m
qpath=C/"qualify.py";assert sha(qpath.read_bytes())=="6286ed500d257f2bccd00474eaecefe3819f465ae48b18422013d48005ec72be"
q=load(qpath,"empty_saved_bounds_probe_qualifier");ctx=q.helpers();owners=q.Owners(O);Capture=q.capture_session_class(ctx["wire"])
plan=[x for x in q.fixtures.cases() if x["family"]=="nonempty_bounds"];assert len(plan)==8
images=[("original933",B/"native933-full32-preflight-v1/candidate/native","54809adc2c64a2738d87da5aea8b1c25deceec8b8e5656641a28673a6c8e6b10","955800948b326b5457cc9b2e2b30cbeaa5d136799a4bb669c6c0675462a02284","f66caa7e62d22c01b0e5cfeaf1dbbf36401ab939310b76b44fe3f84020c22df5"),("successor938",B/"empty-saved-view-lifetime-build-v1/native-1",q.witness.SOURCE,q.witness.IMAGE,"ff9ca41f62d93a72ae5b9e09f1278ec3ca7b40af35c673039b6d9937cd844dd9")]
rows=[];bodies={}
for label,build,source,image,buildhash in images:
 raw=q.read(build/"runtime.hepta",source);q.read(build/"heptatorch",image);q.read(build/"build.json",buildhash)
 text=raw.decode();match=re.search(r"(?m)^fn to_strided_view\([^\n]*\n(?:(?!^end$)[\s\S])*?^end\n",text);assert match
 body=match[0].encode();(O/(label+"-to_strided_view.hepta")).write_bytes(body);bodies[label]=dict(sha256=sha(body),bytes=len(body))
 for index,spec in enumerate(plan):
  directory=O/"native"/label/str(index).zfill(2);s=Capture(build/"heptatorch",directory,owners)
  try:
   baseline=ctx["count"].initialize(ctx["prod"],ctx["wire"],s,ctx["Memory"],ctx["life"])
   root=q.create(ctx,s,(4,),q.fixtures.ROOT_RAW,1);rm=q.metadata(ctx,s,root)
   before=s.owner()["bytes"];request=ctx["old"].view_packet(ctx["wire"],root,spec["shape"],spec["strides"],spec["offset"])
   s.phase="same-public-nonempty-boundary-request";status,records=ctx["wire"].parse(s.exchange(ctx["wire"].packet([request])));after=s.owner()["bytes"]
   row=dict(image=label,name=spec["name"],spec=spec,source_sha256=source,native_sha256=image,observed_status=status,records=len(records),exact_owner_rollback=(before==after),before_owner_sha256=sha(before),after_owner_sha256=sha(after),pid=s.pid)
   if spec["accepted"]:
    assert status==0 and len(records)==1;v=records[0]["value"];meta=q.metadata(ctx,s,v);rr=s.run([(98,v,0,1)])[0];assert meta["numel"]==1 and rr["payload"]==q.fixtures.ROOT_RAW[-4:];q.release(s,v)
   else:assert status!=0 and not records and before==after
   assert q.metadata(ctx,s,root)==rm and ctx["prod"].physical(s,ctx["Memory"],root,rm)[0]==q.fixtures.ROOT_RAW
   q.release(s,root);assert s.run([(53,)])[0]["value"]==1
   assert ctx["life"].counts(s.owner(),ctx["Memory"])==baseline
   s.finish();row["frames"]=s.frames;row["transport_sha256"]=sha((directory/"transport.json").read_bytes());row["terminal_sha256"]=sha((directory/"native-terminal.json").read_bytes())
   rows.append(row);dump(O/"partial.json",rows)
  finally:
   if s.poll() is None:s.finish()
assert bodies["original933"]==bodies["successor938"]
for index in range(8):
 a,b=rows[index],rows[index+8];assert a["spec"]==b["spec"] and a["observed_status"]==b["observed_status"]
assert len({x["pid"] for x in rows})==16
assert q.read(qpath)==(B/"empty-saved-view-lifecycle-v2-meta/qualify.py").read_bytes()
dump(O/"owner-manifest.json",owners.records)
result=dict(schema="heptatorch.empty-view-public-bounds-parent-comparison.v1",status="PASS_SAME_PUBLIC_BOUNDS_ON_ORIGINAL933_AND_SUCCESSOR938",cases_per_image=8,native_processes=16,frames=sum(x["frames"] for x in rows),rows=rows,constructor_body_identical=bodies,all_rejected_requests_exact_owner_rollback=True,fixtures_sha256=q.FIXTURES_SOURCE,observer_expected_statuses_not_applied=True,native_source_modified=False,original_v2_failure_preserved=True,public_API_only=True,process_memory_writes=False)
dump(O/"report.json",result)
print(json.dumps(dict(status=result["status"],frames=result["frames"],report_sha256=sha((O/"report.json").read_bytes()),statuses=[dict(name=x["name"],status=x["observed_status"]) for x in rows[:8]],constructor_bodies=bodies),sort_keys=True),flush=True)
