#!/usr/bin/env python3
"""Independent readback and source-route review. No VM, native or Torch execution."""
import ast,base64,collections,hashlib,json,re,resource,signal,struct,sys,time,zlib
from pathlib import Path
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175")
BASE=ROOT/"precision/lowprecision-rankn-sgd-v5"
D=BASE/"actual-captured-audit-diagnostic-v1"
C=BASE/"actual-overlap-source-v1/case-03/result"
OUT=ROOT/"owner/public53-lowp-overlap-independent-v1/actual-v1"
CONTEXT=OUT.parent/"CONTEXT.v3.json"
PINS={
"context":(574324,"1910a8e2bf34343f43ce611665ab98ac6a4350fa36c8da5219173af859cbea58"),
"case":(150363,"8390af3bf86019ebb8f16f82058099d4dc262e143c5b1059adb8c1738d98725f"),
"diagnostic":(27134,"5638a1626a35eb1a5f97db4e482df2e85b487197d5e08b6fec125b16865625c1"),
"terminal":(2003,"69cd1ed6af6d9f95350ff9c1839b57121c10b1d31af74710a975d2088593fd65"),
"request":(1853,"16f574a522f25f32066e92383d1b1dbe44856fb9e6cf686fa848d4ed28b23222"),
"rankn":(6812,"8c343dfda138ce854f0c27d1a6605e54db4eaffaa24076aecee0d716363d1919"),
"tensor":(199374,"05a542ec221c8219c9419a61d054b95a9330f9b50aeb481d221cf88445f43cfd"),
"case_control":(15852,"0d781a0379234e2ef85b36ac78be02f661f92165c724a60d50749bd44088bbc4")}
checks=0;inputs={};cache={};compressed={}
def need(v,m):
 global checks
 checks+=1
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(p):
 s=p.lstat();return {k:getattr(s,k)for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")}
def read(p,w=None):
 p=Path(p);need(p.is_absolute()and p.is_file()and not p.is_symlink(),"regular absolute input")
 a=physical(p);b=p.read_bytes();need(physical(p)==a,"stable complete read");q=pin(b)
 if w is not None:
  if isinstance(w,tuple):need((q["bytes"],q["sha256"])==w,"fixed tuple "+str(p))
  else:need(all(q[k]==w[k]for k in q if k in w),"fixed content "+str(p))
 row=dict(path=str(p),physical=a,content=q)
 if str(p)in inputs:need(inputs[str(p)]==row,"repeat input identity")
 inputs[str(p)]=row;cache[str(p)]=b;return b
def inflate(p,w,decoded=None):
 b=read(p,w);z=zlib.decompressobj(31);raw=z.decompress(b)+z.flush()
 need(z.eof and not z.unused_data and not z.unconsumed_tail,"complete single gzip CRC ISIZE EOF")
 if decoded is not None:need(pin(raw)=={k:decoded[k]for k in ("bytes","sha256","git_blob_sha")},"whole decoded pin")
 compressed[str(p)]=b;return raw
def definitions(raw):
 ms=list(re.finditer(rb"^fn (\w+)\([^\n]*\) -> [\s\S]*?^end\n",raw,re.M));d={m[1].decode():m[0].decode()for m in ms}
 need(len(d)==len(ms),"unique whole definitions");return d
def u64(b,o):need(type(o)is int and 0<=o<=len(b)-8,"bounded u64 read");return struct.unpack_from("<Q",b,o)[0]
def ptr(b,p):return 139264+552*u64(b,139280)+144+(p&((1<<63)-1))if p>>63 else p
def descriptor(b,n):return ptr(b,(u64(b,4096+8*(n>>8))+672*(n&255))&((1<<64)-1))
def worddiff(a,b):
 need(len(a)==len(b)and len(a)%8==0,"complete aligned equal extent")
 return [dict(offset=i,before=struct.unpack_from("<Q",a,i)[0],after=struct.unpack_from("<Q",b,i)[0])for i in range(0,len(a),8)if a[i:i+8]!=b[i:i+8]]
def emit(name,b):
 p=OUT/name
 with p.open("xb")as f:f.write(b)
 need(p.read_bytes()==b,"full output readback");return dict(path=name,**pin(b))
def forbid(e,a):
 if e in ("subprocess.Popen","os.system","os.exec","os.posix_spawn")or e.startswith("socket."):raise PermissionError("readback cannot execute model/native or access network")
def main():
 OUT.mkdir(parents=True,exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(60);sys.addaudithook(forbid)
 start,cpu=time.monotonic(),time.process_time()
 report=dict(schema="heptatorch.public53-lowp-overlap.independent-readback.v1",status="FAIL",new_VM_execution=False,new_native_execution=False,new_Torch_execution=False,modified_original_inputs=False,full_Owner_qualification=False,public_constructor_executed_by_this_review=False,limits=dict(review_CPU=30,review_wall=60,review_AS=536870912))
 try:
  ctx=json.loads(read(CONTEXT,PINS["context"]));case=json.loads(read(C/"REPORT.json",PINS["case"]));r=json.loads(read(D/"result/REPORT.json",PINS["diagnostic"]));term=json.loads(read(D/"TERMINAL.json",PINS["terminal"]));request=json.loads(read(D/"REQUEST.json",PINS["request"]))
  need(r["status"]=="PASS_COMPLETE_CAPTURED_STAGE_AUDITS_OBSERVED_ONLY","original observed status")
  need(not any(r[k]for k in("Torch_execution","native_execution","new_SGD_execution","qualification")),"diagnostic scope")
  need(term["argv"]==request["argv"]and term["exit_code"]==0 and term["reaped"]and term["stdout_EOF"]and term["stderr_EOF"]and not term["outer_timeout"]and term["retry_count"]==0,"complete original terminal identity")
  need(term["limits"]==request["limits"]==dict(AS=2147483648,CPU=90,child_wall=120,nice=19,outer_wall=150),"original unchanged limits")
  need(term["child_total_CPU_seconds"]<=90 and term["elapsed_seconds"]<=150 and r["CPU_seconds"]<=90 and r["wall_seconds"]<=120,"observed bounded completion")
  for name in ("stdout","stderr"):read(D/(name+".bin"),term[name])
  need(term["stderr"]["bytes"]==0 and term["aggregate_cgroup_qualification"]is False,"no cgroup transfer")
  for p,w in request["controls"].items():read(p,w)
  defs={label:definitions(read(r[label]["path"],r[label]))for label in("parent","candidate")}
  need(len(defs["parent"])==4525 and len(defs["candidate"])==4539,"both whole source populations")
  need(len(ctx["functions"])==65,"exact source context population")
  for n,row in ctx["functions"].items():
   need(row["source"]==defs["candidate"][n]==defs["parent"][n],"whole unchanged function "+n)
   need(pin(row["source"].encode())==row["content"]==row["original_content"]and row["identical_original_9f61"]is True,"entire body pin")
  closure=json.loads(read(D/"result"/r["closure"]["path"],r["closure"]))
  for n,s in closure.items():need(s==defs["parent"][n]==defs["candidate"][n],"actual audit closure body "+n)
  cf={x["path"]:x for x in case["files"]};stages=["fixture.complete-owner.gz","public92-gradient-assignment.trial-owner.after.gz","first-error.trial-owner.after.gz"]
  snaps={n:inflate(C/n,cf[n]["content"],cf[n]["decoded"])for n in stages}
  need(all(len(x)==436880 for x in snaps.values()),"complete Owner extent")
  need(len(r["rows"])==6,"all three snapshots times two sources")
  pairs={};seen_calls=set();rows=[];stream_total=0
  focus={"so_audit","half_dtype_audit","gradient_audit","retainedlayout_leaf_valid","r45_ad_leaf_valid","native_half_cast_fill_audit_r47_v1","rankn_as_strided_vjp_nonoverlap","gradient_leaf_state_r53_v1"}
  for row in r["rows"]:
   key=(row["stage"],row["source"]);need(key not in pairs and row["stage"]in stages and row["source"]in defs,"exact row identity")
   need(row["source_pin"]==r[row["source"]]and row["snapshot"]==pin(snaps[row["stage"]]),"full source and snapshot binding")
   need(len(row["files"])==5,"four buffers plus trace")
   decoded=[inflate(D/"result"/f["path"],f)for f in row["files"]];stream_total+=sum(map(len,decoded))
   for j in range(4):need(pin(decoded[j])==row["all_after"][j],"all output buffers")
   need(pin(snaps[row["stage"]])==row["all_before"][2],"full input Owner")
   req=struct.pack("<12Q",3978420459511174216,1,96,1,53,0,0,0,0,0,0,0)
   need(decoded[0]==req and row["all_before"][0]==row["all_after"][0],"exact actual public53 request")
   need(decoded[3]==bytes(5056)and row["all_before"][3]==row["all_after"][3],"immutable scratch")
   need(row["all_before"][1]==pin(bytes(256)),"full response input")
   need(list(struct.unpack_from("<10Q",decoded[1]))==row["reply"]and u64(decoded[2],0)==row["owner_status"],"actual reply and status")
   expected=0 if row["stage"]==stages[0]else 9
   need(row["result"]==64 and row["owner_status"]==row["reply"][3]==row["reply"][5]==expected and row["reply"][4]==53,"transition 0 then9 then9")
   need(pin(decoded[4])==row["full_trace"],"entire trace pin");t=json.loads(decoded[4])
   need(t["exception"]is None and t["result"]==row["result"]and t["steps"]==row["steps"],"complete trace result")
   need(dict(collections.Counter(x["function"]for x in t["returns"]))==t["calls"],"one recorded return per actual call")
   seen_calls.update(t["calls"]);need(set(t["calls"])<=set(closure),"complete called population")
   for n,b,k in t["blocks"]:need(type(k)is int and k>0 and re.search(r"^block "+re.escape(b)+r"\(",closure[n],re.M)is not None,"executed block bound to source")
   for n in("half_dtype_audit","so_audit"):need([x["result"]for x in t["returns"]if x["function"]==n]==[[expected]],"exact audit result "+n)
   rows.append(dict(stage=row["stage"],source=row["source"],source_pin=row["source_pin"],snapshot=row["snapshot"],reply=row["reply"],result=row["result"],steps=row["steps"],whole_trace=row["full_trace"],calls=sum(t["calls"].values()),returns=len(t["returns"]),stores=len(t["stores"]),selected_returns=[x for x in t["returns"]if x["function"]in focus]))
   pairs[key]=decoded
  need(seen_calls==set(closure),"exact complete actual closure population")
  for n in stages:need(pairs[n,"parent"]==pairs[n,"candidate"],"four buffers and full trace identical old/new")
  owners=[snaps[n]for n in stages];diff01=worddiff(owners[0],owners[1]);diff12=worddiff(owners[1],owners[2]);p1,p2=descriptor(owners[0],1),descriptor(owners[0],2)
  expected_changes=[(80,4395630597,0),(p1+360,0,1),(p1+384,0,2),(p1+392,0,2),(p2+208,0,1),(p2+400,0,1)]
  need(diff01==[dict(offset=i,before=a,after=b)for i,a,b in expected_changes],"all and only six post92 words")
  descriptors={str(n):[[u64(b,descriptor(b,n)+o)for o in range(0,672,8)]for b in owners]for n in(1,2,3)}
  need(descriptors["1"][1]==descriptors["1"][2]and descriptors["2"][1]==descriptors["2"][2],"whole parameter and gradient descriptor unchanged by611304")
  rankn=read(ROOT/"frontend-rankn-sgd-v1/current-client14-original/heptatorch/_rankn.py",PINS["rankn"]).decode()
  tensor=read(ROOT/"frontend-rankn-sgd-v1/current-client14-original/heptatorch/_tensor.py",PINS["tensor"]).decode()
  need("command = ((202, 1, 1, reference(1)) if dtype.value in (5, 6)"in rankn and "else (90, reference(1), 1))"in rankn,"original typed leaf selector")
  an=[x for x in ast.walk(ast.parse(tensor))if isinstance(x,ast.FunctionDef)and x.name=="audit"];need(len(an)==1,"one client audit")
  audit_src=ast.get_source_segment(tensor,an[0]);need("self.native.command(53)"in audit_src and "row.value != 1 or row.payload"in audit_src,"historical public53 success contract")
  cc=read(BASE/"controls/CHECK_OVERLAP.v1.py",PINS["case_control"]).decode()
  need('m.run("rankn_create_from_wire"'in cc and 'm.run("u1524_rankn_leaf_enable"'in cc,"fixture used original internal helpers")
  route_checks={
  "rankn_i64_reduce_previous_command":['{"value":147}','{"function":"rankn_command"}'],
  "rankn_command":['{"function":"rankn_wire_range"}','{"function":"rankn_create_from_wire"}','{"function":"rankn_created_result"}'],
  "rankn_half_arithmetic_previous_command":['{"value":202}','{"function":"u1524_rankn_leaf_command"}'],
  "u1524_rankn_leaf_command":['{"function":"u1524_rankn_leaf_enable"}','{"function":"finish_command"}'],
  "gradient_object_command":['{"value":92}','{"function":"gradient_leaf_state_r53_v1"}','{"function":"ranknshared3230_assign_finish"}'],
  "ranknshared3230_previous_gradient_assign":['{"function":"gradient_leaf_state_r53_v1"}','{"function":"rankn_half_gradient_operation_r54_v1"}'],
  "gradient_leaf_state_r53_v1":['{"function":"scanad3845_basic"}','{"function":"scanad3845_binding"}'],
  "rankn_half_gradient_operation_r54_v1":['{"function":"rankn_half_binding_census_r54_v1"}','{"function":"scanad3845_gradient"}','{"function":"ranknmmad3128_shape_equal"}','{"function":"gradient_leaf_state_r53_v1"}'],
  "rankn_half_binding_count_r54_v1":['r54_same_type:bool = compare.eq(r54_owner_type,r54_value_type)','{"value":4294967295}'],
  "native_half_cast_fill_audit_r47_v1":['{"function":"rankn_as_strided_vjp_nonoverlap"}','{"function":"rankn_half_binding_count_r54_v1"}','shv_multiple:bool = compare.gt(shv_count,shv_one)']}
  for n,terms in route_checks.items():
   for q in terms:need(q in defs["candidate"][n],"whole source route assertion "+n)
  report.update(status="PASS_INDEPENDENT_COMPLETE_READBACK_AND_STATIC_ROUTE_REVIEW_ONLY",source_context=pin(cache[str(CONTEXT)]),whole_unchanged_selected_functions=65,complete_actual_closure_functions=len(closure),all_six_original_diagnostic_rows=rows,all_thirty_streams_decoded_bytes=stream_total,old_new_all_buffers_and_full_traces_equal=True,post92_all_word_differences=diff01,post611304_all_word_differences=diff12,all_three_original_descriptors_all84_words=descriptors,client_audit_method=audit_src,source_route_checks=route_checks,public_source_route=[147,202,92,53],scope="Existing source-VM traces only. Full public147+202 construction was not run here. Existing predicates may support a guarded HIA extension; no replacement or first-trap equivalence proved.")
  members={};bindings=[]
  for p,b in sorted(compressed.items()):
   q=pin(b);key=q["git_blob_sha"];members.setdefault(key,dict(content=q,base64=base64.b64encode(b).decode()));bindings.append(dict(original_path=p,body=key))
  for key,x in members.items():need(pin(base64.b64decode(x["base64"],validate=True))==x["content"]and key==x["content"]["git_blob_sha"],"complete carrier inverse")
  outputs=[emit("ORIGINAL_COMPRESSED_INPUTS.json",enc(dict(schema="heptatorch.exact-original-gzip.readback-carrier.v1",members=members,bindings=bindings)))]
  copies={"ORIGINAL_CASE03_REPORT.json":C/"REPORT.json","ORIGINAL_DIAGNOSTIC_REPORT.json":D/"result/REPORT.json","ORIGINAL_DIAGNOSTIC_TERMINAL.json":D/"TERMINAL.json","ORIGINAL_DIAGNOSTIC_REQUEST.json":D/"REQUEST.json","ORIGINAL_DIAGNOSTIC_STDOUT.txt":D/"stdout.bin","ORIGINAL_DIAGNOSTIC_STDERR.txt":D/"stderr.bin","COMPLETE_ACTUAL_AUDIT_CLOSURE.json":D/"result"/r["closure"]["path"]}
  for name,p in copies.items():outputs.append(emit(name,cache[str(p)]))
  for p,row in list(inputs.items()):need(pin(Path(p).read_bytes())==row["content"]and physical(Path(p))==row["physical"],"final complete identity reread")
  report.update(compressed_carrier=dict(original_paths=len(bindings),unique_complete_bodies=len(members),unique_bytes=sum(x["content"]["bytes"]for x in members.values())),outputs=outputs,input_census=emit("COMPLETE_INPUT_CENSUS.json",enc(list(inputs.values()))))
 except BaseException as e:
  import traceback
  report["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 finally:
  report.update(assertions=checks,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,review_input_files=len(inputs),review_input_bytes=sum(x["content"]["bytes"]for x in inputs.values()))
  if report["status"].startswith("PASS")and(report["CPU_seconds"]>30 or report["wall_seconds"]>60):report["status"]="FAIL_REVIEW_RESOURCE_BOUND"
  emit("REPORT.json",enc(report));print(json.dumps({k:report[k]for k in("status","assertions","CPU_seconds","wall_seconds","review_input_files","review_input_bytes")}));print(json.dumps({"report":pin(enc(report)),"failure":report.get("failure")}))
 return 0 if report["status"].startswith("PASS")else 1
if __name__=="__main__":raise SystemExit(main())
