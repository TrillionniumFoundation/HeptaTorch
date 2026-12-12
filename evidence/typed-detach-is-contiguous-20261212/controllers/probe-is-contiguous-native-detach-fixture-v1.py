from pathlib import Path
import importlib.util,sys,json,traceback,hashlib
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");D=B/"is-contiguous-native-draft-v1";O=D/"detach-fixture-native-probe-v1"
P=B/"HeptaTorch/tools/current_runtime/tensor_is_contiguous_memory_format_qualification_v1/qualify.py"
raw=P.read_bytes();assert hashlib.sha256(raw).hexdigest()=="1af4717b1d58e2c346e11a904aafa9fe3b95e39802c5e2994ab741fa7d8e0065"
sp=importlib.util.spec_from_file_location("frozen_query_native",P);q=importlib.util.module_from_spec(sp);sys.modules[sp.name]=q;exec(compile(raw,str(P),"exec"),q.__dict__)
O.mkdir(parents=True,exist_ok=False)
try:
 rows,ctx,half,metadata=q.admission(O,"e43c2c2b37599a4bd13b5539ba48969c99798cb7cdba3f9a1d250a3d23a56783")
 selected=[];seen=set()
 for row in rows:
  s=row["spec"]
  if s["memory_format"]!="omitted":continue
  rank=len(s["shape"])
  if rank not in (0,2,4):continue
  key=(s["dtype"],s["requires_grad"],rank)
  if key in seen:continue
  seen.add(key);selected.append(row)
 assert len(selected)==21
 live=half.Live(q.COLD/"cold/heptatorch",ctx["wire"],O/"native",q.read);n=q.API(live,ctx,metadata)
 results=[];finish=None
 try:
  baseline=q.initialize(n,ctx)
  for row in selected:
   s=row["spec"];n.phase="detach-fixture-case-%d"%s["index"]
   data=bytes.fromhex(s["physical_hex"]);root=ctx["prod"].create(ctx["wire"],n,s["dtype"],[len(data)//s["width"]],data,0)
   view=n.run([ctx["old"].view_packet(ctx["wire"],root,s["shape"],s["strides"],s["offset"])])[0]["value"]
   request=ctx["wire"].packet([(19,view)])
   response=n.exchange(request);status,recs=ctx["wire"].parse(response);before,after,_=n.last
   actual=dict(index=s["index"],dtype=s["dtype"],requires_grad=s["requires_grad"],rank=len(s["shape"]),status=status,records=[dict(opcode=r["opcode"],value=r["value"],payload_hex=r["payload"].hex())for r in recs],whole_owner_rollback=(before==after),expected_before=row["before"])
   if status==0:
    assert len(recs)==1 and recs[0]["opcode"]==19
    value=recs[0]["value"]
    n.one(41,view)
    if s["requires_grad"]:assert n.one(90,value,1)["value"]==value
    observed=q.capture_tensor(n,ctx,value);actual["actual_before"]=observed;actual["differences"]={k:dict(actual=observed[k],expected=v)for k,v in row["before"].items()if observed[k]!=v};actual["full_input_match"]=observed==row["before"]
    n.one(41,value)
   else:
    assert before==after
    n.one(41,view)
   n.one(41,root);results.append(actual)
  end=q.final_counts(n,ctx,baseline)
 finally:finish=n.finish()
 q.dump(O/"results.json",dict(results=results,finish=finish))
 report=dict(status="COMPLETE_NATIVE_DETACH_FIXTURE_DIAGNOSTIC_ONLY",query144_executed=False,source_sha256=q.SOURCE,native_sha256=q.ELF,cases=len(results),success=sum(r["status"]==0 for r in results),refused=sum(r["status"]!=0 for r in results),full_input_matches=sum(r.get("full_input_match",False)for r in results),statuses=[dict(index=r["index"],dtype=r["dtype"],requires_grad=r["requires_grad"],rank=r["rank"],status=r["status"],differences=r.get("differences"))for r in results],frames=finish["physical"]["frames"],baseline=baseline,terminal=end)
 q.dump(O/"report.json",report);q.dump(O/"input-inventory.json",q.WATCH);print(json.dumps(report,sort_keys=True),flush=True)
except BaseException:
 q.dump(O/"failure.json",dict(traceback=traceback.format_exc()));raise
