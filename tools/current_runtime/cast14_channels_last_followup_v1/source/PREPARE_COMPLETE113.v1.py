#!/usr/bin/env python3
"""One scoped complete-body change over the fixed df393480 complete113."""
import ast,copy,hashlib,json,os,re,resource,signal,stat,time,traceback,types,zlib
from pathlib import Path
ROOT=Path("/home/qq/HeptaTorch-work/owner-cast56-followup-r68-v1")
PARENT=Path("/home/qq/HeptaTorch-work/polynomial-a79-backward-integration-r68-v1/result-v1")
OUT=ROOT/"source-result-v1"
SR="source82/tools/current_runtime/source/"
RT=SR+"runtime.hepta"
COUNTS=dict(functions=4711,blocks=45667,instructions=216936,units_planned=64)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def ident(b):return{k:pin(b)[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"complete exclusive output")
 os.chmod(p,mode);need(p.read_bytes()==b,"complete output readback")
def module(b,p,n):
 m=types.ModuleType(n);m.__file__=str(p);exec(compile(b,str(p),"exec"),m.__dict__);return m
def defs(raw):
 ms=list(re.finditer(rb"^fn ([A-Za-z_0-9]+)\(",raw,re.M));d={m[1].decode():raw[m.start():(ms[i+1].start()if i+1<len(ms)else len(raw))]for i,m in enumerate(ms)};need(len(d)==len(ms),"unique all function names");return d
def one(b,old,new,label):
 need(b.count(old)==1,"exact single "+label);return b.replace(old,new)
resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(90)
start,cpu=time.monotonic(),time.process_time();need(os.nice(0)==19,"original nice19");OUT.mkdir(exist_ok=False)
report=dict(schema="heptatorch.cast14.channels-last.complete113-composition.v1",status="FAIL",limits=dict(CPU_seconds=60,wall_seconds=90,address_space_bytes=2147483648,nice=19),native_VM_Torch_executed=False,original10_15_256_source_gate_executed=False)
try:
 eb=(PARENT/"ENTRY.py").read_bytes();need(ident(eb)==dict(bytes=11421,sha256="afa8775a0297f6be84faf200bdb7ff1b2492d81a75803b4c077f0b471cbd71c8"),"whole original ENTRY")
 E=module(eb,PARENT/"ENTRY.py","_fixed_df_entry");parent=E.load(PARENT/"package")
 need(E.EXPECTED_PROFILE==dict(bytes=23819,sha256="efeb69fb85245800945dbad721d739262b27fee26ab1f939fee193e098632120"),"whole parent profile")
 data=parent["data"];need(len(data)==113 and ident(data[RT])==dict(bytes=16382745,sha256="df39348008989a582657798391deb646e43caa846d3a1afe6f9f091b9efd864f"),"fixed complete df113")
 pp=ROOT/"PATCH.v1.json";pr=pp.read_bytes();need(ident(pr)==dict(bytes=16962,sha256="620b8926d36391b9b4bf482f9664665273334b712042970df5df26c638659576"),"whole fixed patch")
 patch=json.loads(pr);need(patch["parent_runtime"]==ident(data[RT])and patch["new_functions"]==[]and len(patch["changed"])==1,"one-body source scope")
 x=patch["changed"][0];name=x["name"];before=x["before"].encode();after=x["after"].encode();need(name=="normalization_cast_layout_valid_r46_v1"and pin(before)==x["before_content"]and pin(after)==x["after_content"],"full function bytes")
 need(before.splitlines()[0]==after.splitlines()[0],"complete original public ABI")
 derived=before
 for edit in x["edits"]:derived=one(derived,edit["before"].encode(),edit["after"].encode(),"body forward")
 need(derived==after,"full function forward")
 for edit in reversed(x["edits"]):derived=one(derived,edit["after"].encode(),edit["before"].encode(),"body reverse")
 need(derived==before,"full function inverse")
 runtime=one(data[RT],before,after,"full runtime body");need(one(runtime,after,before,"runtime inverse")==data[RT],"entire runtime inverse")
 f0=defs(data[RT]);f1=defs(runtime);need(list(f0)==list(f1)and len(f1)==4711,"all original function order and population")
 need([n for n in f0 if f0[n]!=f1[n]]==[name]and f0[name]==before and f1[name]==after,"all4710 other whole bodies unchanged")
 units=[p for p in data if "/units/"in p and p.endswith(".hepta")];need(len(units)==64,"full64 units")
 changed=[p for p in units if before in data[p]];need(len(changed)==1,"one complete unit contains exact function")
 up=changed[0];unit=one(data[up],before,after,"whole unit");need(one(unit,after,before,"unit inverse")==data[up],"whole unit exact inverse")
 need(re.findall(rb"^fn ([^\n]+)",unit,re.M)==re.findall(rb"^fn ([^\n]+)",data[up],re.M),"all unit header types/name/order unchanged")
 head=lambda b:b[:re.search(rb"^fn ",b,re.M).start()]
 need(head(unit)==head(data[up]),"entire unit/module header and imports/exports unchanged")
 counts=dict(functions=len(f1),blocks=len(re.findall(rb"^block ",runtime,re.M)),instructions=runtime.count(b" = "),units_planned=64);need(counts==COUNTS,"exact new complete source counts")
 profile=copy.deepcopy(parent["profile"]);mp=profile["source_manifest"];manifest=json.loads(data[mp]);manifest["name"]="current4711-cast14-channels-last-real-parent-v1";manifest["runtime"].update({k:counts[k]for k in("functions","blocks","instructions")});manifest["runtime"]["sha256"]=ident(runtime)["sha256"]
 matches=0
 for u in manifest["units"]:
  if SR+u["path"]==up:u["sha256"]=ident(unit)["sha256"];matches+=1
 need(matches==1,"one original manifest unit")
 changes={RT:runtime,up:unit,mp:enc(manifest)}
 profile["name"]=manifest["name"];profile["source_counts"]=counts
 profile["source_derivation"]=dict(schema="heptatorch.cast14.channels-last-scoped-complete113.v1",parent_runtime=ident(data[RT]),parent_profile=ident(data["PROFILE.json"]),patch=pin(pr),generator=pin(Path(__file__).read_bytes()),single_changed_function=name,old_function_order_ABI_imports_exports_unchanged=True,all4710_other_bodies_and63_units_unchanged=True,original14_limits_unchanged=True,native_qualification_inherited=False)
 for p,b in changes.items():profile["files"][p]=ident(b)
 profile["expected_native_sha256"]=None;profile["runtime_qualified"]=False;profile["full_pytorch_rewrite_complete"]=False
 for field in("original14_limits","toolchain","builder","stack_inspector","original_supervised_gate","source_roots","source_origin_index"):need(profile[field]==parent["profile"][field],"original complete contract "+field)
 changes["PROFILE.json"]=enc(profile);candidate={**data,**changes};need(len(candidate)==113 and sum(candidate[p]!=data[p]for p in data)==4,"four changed source roles;109 unchanged")
 for p,b in sorted(candidate.items()):put(OUT/"package"/p,b,stat.S_IMODE((PARENT/"package"/p).stat().st_mode))
 oldline=next(q for q in eb.splitlines(keepends=True)if q.startswith(b"EXPECTED_PROFILE = "));newline=("EXPECTED_PROFILE = "+json.dumps(ident(candidate["PROFILE.json"]),separators=(",",":"))+"\n").encode()
 entry=one(eb,oldline,newline,"ENTRY profile line");need(one(entry,newline,oldline,"ENTRY inverse")==eb,"entire original ENTRY algorithm");ast.parse(entry);put(OUT/"ENTRY.py",entry)
 N=module(entry,OUT/"ENTRY.py","_new_cast14_entry");actual=N.load(OUT/"package");need(actual["data"]==candidate,"all113 candidate files fully re-read")
 rows=[];imports=0
 for p in sorted(units):
  b=candidate[p];definitions=set(re.findall(rb"^fn ([A-Za-z_0-9]+)\(",b,re.M));calls=re.findall(rb'= call[^\n]*\{"function":"([A-Za-z_0-9]+)"\}',b)
  external_calls=sum(c not in definitions for c in calls);imports+=external_calls;rows.append(dict(path=p,before=pin(data[p]),after=pin(b),unchanged=data[p]==b,imported_call_occurrences=external_calls))
 need(sum(not r["unchanged"]for r in rows)==1,"63 complete units unchanged")
 relation=dict(schema="heptatorch.cast14.channels-last.complete-source-inverse.v1",patch=patch,parent_runtime=pin(data[RT]),candidate_runtime=pin(runtime),whole_runtime_inverse=True,changed_unit=dict(path=up,before=data[up].decode(),after=unit.decode(),whole_inverse=True,header_import_export_unchanged=True),all64_units=rows,all4711_functions=[dict(name=n,before=pin(f0[n]),after=pin(f1[n]),unchanged=f0[n]==f1[n])for n in f0],full_manifest_before=data[mp].decode(),full_manifest_after=candidate[mp].decode(),full_PROFILE_before=data["PROFILE.json"].decode(),full_PROFILE_after=candidate["PROFILE.json"].decode(),full_ENTRY_before=eb.decode(),full_ENTRY_after=entry.decode(),all113_files=[dict(path=p,before=pin(data[p]),after=pin(candidate[p]),unchanged=data[p]==candidate[p])for p in sorted(data)],original14_limits=profile["original14_limits"],source_counts=counts,all64_imported_call_occurrences=imports)
 rb=enc(relation);packed=zlib.compress(rb,9);need(zlib.decompress(packed)==rb,"whole compressed relation inverse");put(OUT/"COMPLETE_SOURCE_RELATION.json",rb);put(OUT/"COMPLETE_SOURCE_RELATION.json.zlib",packed)
 E.recheck(parent);N.recheck(actual);need((PARENT/"ENTRY.py").read_bytes()==eb and pp.read_bytes()==pr,"original controls immutable")
 report.update(status="PASS_COMPLETE113_SCOPED_SOURCE_CONSTRUCTION_ONLY",runtime=pin(runtime),PROFILE=pin(candidate["PROFILE.json"]),ENTRY=pin(entry),source_counts=counts,changed_unit=up,all64_imported_call_occurrences=imports,complete_relation=pin(rb),complete_relation_zlib=pin(packed),all113_files=relation["all113_files"],all14_limits=profile["original14_limits"])
except BaseException:report["failure"]=traceback.format_exc()
finally:
 signal.alarm(0);report["CPU_seconds"]=time.process_time()-cpu;report["wall_seconds"]=time.monotonic()-start;report["maxrss_KiB"]=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
 if report["CPU_seconds"]>60 or report["wall_seconds"]>90:report["status"]="FAIL_RESOURCE"
 put(OUT/"REPORT.json",enc(report));print(json.dumps({k:report.get(k)for k in("status","runtime","PROFILE","ENTRY","source_counts","changed_unit","all64_imported_call_occurrences","CPU_seconds","wall_seconds","failure")},sort_keys=True),flush=True)
raise SystemExit(0 if report["status"].startswith("PASS_")else 1)
