#!/usr/bin/env python3
"""Repair only predeclared top-level LF gaps; execute unchanged original source parser."""
import gzip,hashlib,importlib.util,io,json,os,pathlib,resource,signal,time,traceback,zipfile
R=pathlib.Path("/workspace/heptatorch-precision-rankn-cached-address-v1")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def bound(path,p):
 b=path.read_bytes();need((len(b),hashlib.sha256(b).hexdigest())==(p["bytes"],p["sha256"]),"complete fixed input "+str(path));return b
def save(path,b):
 with path.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(path.read_bytes()==b,"complete output readback "+path.name)
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)));started=time.monotonic();cpu=time.process_time()
out=R/"framing-repair-v1";out.mkdir(parents=True,exist_ok=False)
report=dict(schema="heptatorch.rankn-sgd.exact-top-level-framing-repair.v1",status="FAIL",controller=pin(pathlib.Path(__file__).read_bytes()),source_VM_executed=False,native_executed=False,compiler_executed=False,torch_executed=False,full64_package_check=False,qualification_granted=False)
try:
 ir=bound(R/"partition-preparation/FRAMING_INPUTS.v1.json",dict(bytes=6064,sha256="0fa72fedc03c11be17bd320617c0f32fd74d50008a73d13262613e4f528e1507"));I=json.loads(ir);report["fixed_inputs"]=pin(ir)
 bp=pathlib.Path("/tmp/heptatorch-empty-gradient-recovery-v1/parent-package/tools/current_runtime/build.py");br=bound(bp,I["builder"]);spec=importlib.util.spec_from_file_location("unchanged_original_builder",bp);M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M);report["builder"]=pin(br);report["original14_limits"]=M.LIMITS
 zr=bound(R/"source-capsule/complete.zip",I["source_zip"])
 with zipfile.ZipFile(io.BytesIO(zr)) as z:
  entries=z.infolist();need(len(entries)==3 and len({x.filename for x in entries})==3,"all three unique original ZIP members")
  original_members={x.filename:z.read(x) for x in entries}
 runtime=original_members["runtime.candidate.hepta"];need(pin(runtime)["sha256"]==I["runtime"]["sha256"] and len(runtime)==I["runtime"]["bytes"],"entire original 4506 runtime")
 unit=bound(R/"partition-preparation/CANDIDATE_UNIT24.hepta",I["unit"])
 def repair(raw,label):
  listed=I["separators"][label];need(len(listed)==23 and {x["next_name"] for x in listed}==set(I["new_names"]),"all23 exact new names")
  offsets=[x["lf_offset"] for x in listed];need(offsets==sorted(set(offsets)),"unique ordered LF positions")
  for x in listed:
   p=x["lf_offset"];need(raw[p-5:p]==b"\nend\n" and raw[p:p+1]==b"\n" and raw[p+1:].startswith(("fn "+x["next_name"]+"(").encode()),"exact predeclared complete boundary")
  try:M.parse_source(raw,unit=(label=="unit"))
  except ValueError as e:need(str(e)=="unparsed HIA top-level bytes at "+str(offsets[0]),"original exact parser rejection");rejection=str(e)
  else:raise AssertionError("old framed input unexpectedly accepted")
  chunks=[];c=0
  for p in offsets:chunks.append(raw[c:p]);c=p+1
  chunks.append(raw[c:]);new=b"".join(chunks)
  inv=new
  for j in range(len(offsets)-1,-1,-1):
   p=offsets[j]-j;inv=inv[:p]+b"\n"+inv[p:]
  need(inv==raw,"whole exact framing inverse")
  parsed=M.parse_source(new,unit=(label=="unit"))
  cursor=raw.find(b"\n")+1
  if label=="unit":need(raw[cursor:].startswith(b"exports("),"original unit exports");cursor=raw.find(b")\n",cursor)+2
  olddefs={};oldimports={};skips=[];sig={}
  while cursor<len(raw):
   if cursor in offsets:skips.append(cursor);cursor+=1
   m=M.HEADER.match(raw,cursor);need(m is not None,"only listed gap bytes permitted");name=m[1].decode();need(name not in sig,"unique whole original function");sig[name]=M.signature(m)
   if m[5]==b"external()":oldimports[name]=sig[name];cursor=m.end()
   else:
    end=raw.find(b"\nend\n",m.end());need(end>=0,"complete original function end");olddefs[name]=raw[cursor:end+5];cursor=end+5
  need(skips==offsets and olddefs==parsed["definitions"] and oldimports==parsed["imports"] and sig==parsed["signatures"],"all function bodies and import declarations unchanged")
  details=dict(before=pin(raw),after=pin(new),old_original_parser_rejection=rejection,edits=[dict(old_offset=p,new_offset=p-j,before_hex="0a",after_hex="",next_name=listed[j]["next_name"])for j,p in enumerate(offsets)],full_inverse_equal=True,all_complete_function_bodies_identical=True,definitions=len(olddefs),imports=len(oldimports),signatures=len(sig),blocks=parsed["blocks"],instructions=parsed["instructions"])
  proof=dict(label=label,relation=details,all_definitions={n:pin(b)for n,b in olddefs.items()},all_import_abis={n:[list(x)for x in sigv]for n,sigv in oldimports.items()})
  return new,parsed,details,proof
 nr,A,ar,ap=repair(runtime,"runtime");nu,U,ur,up=repair(unit,"unit")
 need(A["functions"]==4506 and len(U["definitions"])==78 and len(U["imports"])==83 and len(U["signatures"])==161,"exact full populations")
 for name,body in U["definitions"].items():need(A["definitions"][name]==body,"all78 partition bodies equal aggregate")
 for name,sig in U["imports"].items():need(A["signatures"][name]==sig,"all83 complete import signatures/effects")
 need(set(U["exports"])==set(U["definitions"]),"all78 local exports")
 def text_types(v):
  if isinstance(v,bytes):return v.decode()
  if isinstance(v,(list,tuple)):return [text_types(x)for x in v]
  if isinstance(v,dict):return {k:text_types(x)for k,x in v.items()}
  return v
 proof=enc(text_types(dict(schema="heptatorch.rankn-sgd.exact-framing-all-bodies.v1",runtime=ap,unit=up,all78_partition_bodies_equal_aggregate=True,all83_import_abis_equal=True)))
 pg=gzip.compress(proof,compresslevel=6,mtime=0);need(gzip.decompress(pg)==proof,"complete lossless all-body proof")
 save(out/"COMPLETE_FUNCTION_FRAMING_PROOF.json.gz",pg);save(out/"CANDIDATE_UNIT24.hepta",nu)
 with zipfile.ZipFile(out/"complete-source.zip","x",compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  z.writestr("runtime.candidate.hepta",nr);z.writestr("CANDIDATE_UNIT24.hepta",nu);z.writestr("COMPLETE_FUNCTION_FRAMING_PROOF.json.gz",pg)
 members=[]
 with zipfile.ZipFile(out/"complete-source.zip")as z:
  need(len(z.infolist())==3,"all three new full ZIP members")
  for info in z.infolist():b=z.read(info);members.append(dict(name=info.filename,crc32=info.CRC,complete=pin(b)))
 report.update(runtime_relation=ar,unit_relation=ur,complete_function_proof=pin(proof),compressed_proof=pin(pg),complete_source_zip=pin((out/"complete-source.zip").read_bytes()),all_zip_members=members,all78_partition_bodies_equal_aggregate=True,all83_import_abis_equal=True,all78_exports=True)
 need(bp.read_bytes()==br and (R/"partition-preparation/FRAMING_INPUTS.v1.json").read_bytes()==ir,"controls unchanged after complete checks")
 need(time.process_time()-cpu<=10 and time.monotonic()-started<=15,"actual source-only CPU/wall limits")
 report["status"]="PASS_EXACT_FRAMING_INVERSE_AND_ORIGINAL_AFFECTED_UNIT_AGGREGATE_PARSER_ONLY"
except BaseException as e:report["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
report.update(elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,observed=dict(CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),AS=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.nice(0),maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))
data=enc(report);save(out/"REPORT.json",data);signal.alarm(0);print(json.dumps(dict(status=report["status"],failure=report.get("failure"),report=pin(data),elapsed=report["elapsed_seconds"]),sort_keys=True));raise SystemExit(0 if report["status"].startswith("PASS")else 1)
