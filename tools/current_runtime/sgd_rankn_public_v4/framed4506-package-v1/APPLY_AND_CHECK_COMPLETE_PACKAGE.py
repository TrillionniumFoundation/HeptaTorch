#!/usr/bin/env python3
"""Exact 113-file isolated package propagation; unchanged original 64-unit source check."""
import copy,hashlib,importlib.util,io,json,os,pathlib,resource,shutil,signal,stat,time,traceback,zipfile
ROOT=pathlib.Path("/workspace/heptatorch-precision-rankn-cached-address-v1")
PARENT=pathlib.Path("/tmp/heptatorch-empty-gradient-recovery-v1/parent-package")
OUT=pathlib.Path("/tmp/heptatorch-precision-rankn-package-a9d-v1")
def need(x,m):
 if not x:raise AssertionError(m)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def identity(p):
 s=p.stat();return dict(dev=s.st_dev,ino=s.st_ino,mode=s.st_mode,nlink=s.st_nlink,size=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def fixed(p,w=None):
 before=identity(p);need(stat.S_ISREG(before["mode"])and not p.is_symlink(),"regular fixed input")
 b=p.read_bytes();need(identity(p)==before,"complete stable input")
 if w:need((len(b),hashlib.sha256(b).hexdigest())==(w["bytes"],w["sha256"]),"whole input identity "+str(p))
 return b,before
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole output readback "+str(p))
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
start=time.monotonic();cpu=time.process_time();OUT.mkdir(parents=True,exist_ok=False);D=OUT/"delivery";D.mkdir();PK=OUT/"package"
report=dict(schema="heptatorch.rankn-sgd.framed4506-original64-source-package.v1",status="FAIL",controller=pin(pathlib.Path(__file__).read_bytes()),source_VM_executed=False,native_executed=False,compiler_executed=False,Torch_executed=False,full_SOURCE_admission=False,Core_gate_grant_issued=False,runtime_qualified=False)
try:
 ir,_=fixed(ROOT/"package-preparation/INPUTS.json",dict(bytes=106612,sha256="b1a1584947ec494a890773c9b71007910758ce9e4305ebf7682749a3ab10d520"));I=json.loads(ir)
 pr,ps=fixed(PARENT/"PROFILE.json",I["parent_profile"]);P=json.loads(pr)
 need(len(P["files"])==110 and P["runtime_qualified"]is False and P["expected_native_sha256"]is None,"original source-only profile")
 expected=set(P["files"])|{"PROFILE.json",P["builder"]["path"],P["stack_inspector"]["path"]}
 actual={p.relative_to(PARENT).as_posix()for p in PARENT.rglob("*")if p.is_file()}
 need(actual==expected and len(actual)==113,"all113 actual package paths exactly")
 need(not any(p.is_symlink()for p in PARENT.rglob("*")),"no symlink in original package")
 expected_bytes=sum(x["bytes"]for x in P["files"].values())+len(pr)+P["builder"]["bytes"]+P["stack_inspector"]["bytes"]
 need(shutil.disk_usage(OUT).free>=expected_bytes+16777216,"complete output package plus16MiB free precondition")
 zr,zphys=fixed(ROOT/"framing-repair-v1/complete-source.zip",I["new_source_zip"])
 with zipfile.ZipFile(io.BytesIO(zr))as z:
  need(z.namelist()==["runtime.candidate.hepta","CANDIDATE_UNIT24.hepta","COMPLETE_FUNCTION_FRAMING_PROOF.json.gz"],"all three fixed new source members in order")
  nr=z.read("runtime.candidate.hepta");nu=z.read("CANDIDATE_UNIT24.hepta");proof=z.read("COMPLETE_FUNCTION_FRAMING_PROOF.json.gz")
 need(pin(nr)==I["new_runtime"]and pin(nu)==I["new_unit"],"whole fixed corrected runtime/unit")
 rp="source82/tools/current_runtime/source/runtime.hepta";up="source82/tools/current_runtime/source/units/scan3920v1_24.hepta";mp=P["source_manifest"]
 oldruntime,rphys=fixed(PARENT/rp,I["parent_runtime"]);oldunit,uphys=fixed(PARENT/up,I["parent_unit"]);mb,mphys=fixed(PARENT/mp,P["files"][mp]);M0=json.loads(mb)
 before=I["public_complete_relation"]["before"].encode();after=I["public_complete_relation"]["after"].encode()
 need(oldruntime.count(before)==1 and oldunit.count(before)==1,"one exact original full public selector per source")
 append=b"".join(I["new_functions"][n]["source"].encode()for n in I["new_function_order"])
 for name,v in I["new_functions"].items():need(pin(v["source"].encode())["sha256"]==v["pin"]["sha256"],"all23 complete new bodies pinned")
 expected_runtime=oldruntime.replace(before,after)+append;need(expected_runtime==nr,"whole original4483 plus exact23 bodies and one full selector")
 need(nr[:-len(append)].replace(after,before)==oldruntime,"whole original4483 inverse")
 del expected_runtime
 br,bphys=fixed(PARENT/P["builder"]["path"],P["builder"]);spec=importlib.util.spec_from_file_location("original_active_source_builder",PARENT/P["builder"]["path"]);B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
 need(B.LIMITS==P["original14_limits"],"all14 original limits unchanged")
 oldU=B.parse_source(oldunit,unit=True);newU=B.parse_source(nu,unit=True)
 public=I["public_complete_relation"]["function"]
 need(set(newU["definitions"])-set(oldU["definitions"])==set(I["new_functions"]),"only23 added definitions in original unit24")
 for name,body in oldU["definitions"].items():need(newU["definitions"][name]==(after if name==public else body),"all54 old unit bodies unchanged except full selector")
 need(len(newU["definitions"])==78 and len(newU["imports"])==83 and len(newU["signatures"])==161,"entire unit24 populations")
 M1=copy.deepcopy(M0);M1["name"]=I["profile_name"];M1["runtime"].update(sha256=pin(nr)["sha256"],functions=4506,blocks=44592,instructions=210885)
 hit=[x for x in M1["units"]if x["name"]=="scan3920v1_24"];need(len(hit)==1,"unique original unit24 manifest entry");hit[0]["sha256"]=pin(nu)["sha256"]
 nm=enc(M1)
 NP=copy.deepcopy(P);NP["name"]=I["profile_name"];NP["source_counts"]=dict(functions=4506,blocks=44592,instructions=210885,units_planned=64)
 for path,body in((rp,nr),(up,nu),(mp,nm)):NP["files"][path]=dict(bytes=len(body),sha256=pin(body)["sha256"])
 NP["source_derivation"]=dict(schema="heptatorch.rankn-sgd.framed4506-exact-package-propagation.v1",parent_profile=pin(pr),parent_source_derivation=P["source_derivation"],changed_source_members=[mp,rp,up],changed_existing_functions=[public],new_functions=sorted(I["new_functions"]),unchanged_parent_function_bodies=4482,complete_core_population=4506,original14_limits_unchanged=True,whole_runtime_and_unit_inverse_required=True,exact_framing_report=I["framing_actual_report"],frame_source_install_ledger=I["frame_source_install_ledger"],native_qualification=None,parent_native_qualification_inherited=False,Owner_transaction_qualification=False,full_SOURCE_admission=False,Core_gate_grant_issued=False,legacy_versions_preserved=[1,2,3],new_explicit_version=4)
 npr=enc(NP)
 changed={rp:nr,up:nu,mp:nm,"PROFILE.json":npr};census=[];before_pins={}
 for path in sorted(expected):
  expected_pin=I["parent_profile"]if path=="PROFILE.json"else P["builder"]if path==P["builder"]["path"]else P["stack_inspector"]if path==P["stack_inspector"]["path"]else P["files"][path]
  raw,phys=fixed(PARENT/path,expected_pin);before_pins[path]=pin(raw);outbody=changed.get(path,raw);save(PK/path,outbody)
  census.append(dict(path=path,parent=pin(raw),candidate=pin(outbody),parent_physical_before=phys,parent_physical_after=identity(PARENT/path),candidate_physical=identity(PK/path),changed=raw!=outbody))
 need(len(census)==113 and sum(x["changed"]for x in census)==4,"all113 files; exactly four changes")
 bindings={}
 def bind(path,expected_sha=None):
  raw,phys=fixed(path);need(expected_sha is None or pin(raw)["sha256"]==expected_sha,"whole original-builder binding");bindings[path.relative_to(PK).as_posix()]=dict(**pin(raw),physical=phys);return raw
 runtime,units,summary=B.check_sources(M1,PK/"source82/tools/current_runtime/source",bind)
 need(runtime==nr and len(units)==64 and summary["complete_core_bodies_matched"]==4506,"all64 source units cover every4506 body")
 need(summary["functions"]==4506 and summary["blocks"]==44592 and summary["instructions"]==210885,"entire actual source counts")
 need(all(x["candidate"]==x["parent"]for x in census if not x["changed"]),"all109 other complete files identical")
 reverse=copy.deepcopy(NP);reverse["name"]=P["name"];reverse["source_counts"]=P["source_counts"];reverse["source_derivation"]=P["source_derivation"]
 for p in(rp,up,mp):reverse["files"][p]=P["files"][p]
 need(enc(reverse)==pr,"whole profile inverse")
 revm=copy.deepcopy(M1);revm["name"]=M0["name"];revm["runtime"]=M0["runtime"];revm["units"]=M0["units"];need(enc(revm)==mb,"whole manifest inverse")
 relations=dict(schema="heptatorch.rankn-sgd.complete-package-control-inverses.v1",runtime=dict(parent=pin(oldruntime),candidate=pin(nr),complete_public_before=before.decode(),complete_public_after=after.decode(),appended_complete_functions=append.decode(),whole_forward_and_inverse_equal=True),unit=dict(parent=pin(oldunit),candidate=pin(nu),full_before=oldunit.decode(),full_after=nu.decode(),old_body_count=55,new_body_count=78,only_old_changed_function=public),manifest=dict(full_before=mb.decode(),full_after=nm.decode(),whole_inverse_equal=True),profile=dict(full_before=pr.decode(),full_after=npr.decode(),whole_inverse_equal=True))
 save(D/"COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json",enc(relations));save(D/"ALL113_FILE_BINDINGS.json",enc(census));save(D/"NEW_PROFILE.json",npr);save(D/"NEW_MANIFEST.json",nm)
 zip_path=D/"complete-package.zip"
 with zipfile.ZipFile(zip_path,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for path in sorted(expected):z.writestr(path,(PK/path).read_bytes())
 with zipfile.ZipFile(zip_path)as z:
  need(z.namelist()==sorted(expected),"whole113ZIP inventory")
  for x in census:need(pin(z.read(x["path"]))==x["candidate"],"whole113 member CRC/SHA/Git/EOF")
 need(identity(PARENT/"PROFILE.json")==ps and identity(PARENT/rp)==rphys and identity(PARENT/up)==uphys and identity(PARENT/mp)==mphys and identity(PARENT/P["builder"]["path"])==bphys and identity(ROOT/"framing-repair-v1/complete-source.zip")==zphys,"original inputs stable throughout")
 report.update(parent_profile=pin(pr),candidate_profile=pin(npr),source=pin(nr),unit24=pin(nu),complete_package_zip=pin(zip_path.read_bytes()),actual_source_summary=summary,original_builder=pin(br),original14_limits=B.LIMITS,file_count=113,changed_file_count=4,unchanged_file_count=109,all64_source_bindings=bindings,all_original4482_other_bodies_unchanged=True,all23_complete_new_bodies_bound=True)
 need(time.process_time()-cpu<=10 and time.monotonic()-start<=15,"actual source-only CPU/wall bounds")
 report["status"]="PASS_COMPLETE113_PACKAGE_AND_ORIGINAL64_SOURCE_CHECK_ONLY"
except BaseException as e:report["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
report.update(elapsed_seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cpu,observed=dict(CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),AS=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.nice(0),maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))
raw=enc(report);save(D/"REPORT.json",raw);signal.alarm(0);print(json.dumps(dict(status=report["status"],failure=report.get("failure"),elapsed=report["elapsed_seconds"],report=pin(raw)),sort_keys=True));raise SystemExit(0 if report["status"].startswith("PASS")else 1)
