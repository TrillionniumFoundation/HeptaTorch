#!/usr/bin/env python3
"""Pure actual1433 whole-ELF allocator/accounting binding; no native execution or transferred resource qualification."""
from pathlib import Path
import hashlib,importlib.util,json,struct,sys
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");T=B/"HeptaTorch/tools/current_runtime"
O=B/"rankn152-singleton1433-role7-allocation-authority-v2";D=B/"rankn152-singleton-copy1433-draft-v1/native-build-recovery-v3";COLD=B/"rankn152-singleton-copy1433-draft-v1/own-cold-recovery-v3"
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(x):return(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def read(p,pin):
 b=p.read_bytes();need(sha(b)==pin,"whole pinned input "+str(p));return b
def write(p,b):
 with p.open("xb")as f:f.write(b)
def unwrap(x):
 need(x["isError"]is False,"successful actual tool response");return json.loads(next(t["text"]for t in x["content"]if t["type"]=="text"))
need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"pure source-only binder")
prior_path=B/"rankn152-resource-allocation-authority-v1/allocator-authority.json";prior_raw=read(prior_path,"62509d399274bfa09721a40114da1db018aabcfaac938c6788344e56281de516");prior=json.loads(prior_raw)
path=T/"rankn_i64_dims_resources_v2/capacity.py";raw=read(path,"5fce118d28d02a46f4eea097836c0f18b6189e7f4ea17c1dde118c744c300722")
cap=type(sys)("frozen1409_capacity");cap.__file__=str(path);exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),cap.__dict__)
authority_raw=read(COLD/"actual-authority-raw-v1.json","75579883b89d083d0c07bb5cccf331b39328c6e80823e10fef60675848f30eda");authority=json.loads(authority_raw)
need(set(authority)=={"schema","job_id","request","intent","root_review","launch","terminal","output","physical_report","physical_build","full_emitted_and_physical_report_equal","raw_H_JSON_strings_preserved","original_unknown_job","original_historical_execution_outcome","original_future_launch_fenced","previous_failed_recovery_job","previous_failed_recovery_retained","only_complete_compilation_and_linking","native_behavior_qualification_transferred"},"entire actual ee11 raw-authority schema")
terminal=unwrap(authority["terminal"]);output=unwrap(authority["output"])
need(terminal["job_id"]==output["job_id"]=="1a26a471bba-10ced-ee11"and terminal["state"]=="succeeded"and terminal["exit_code"]==0 and terminal["output_complete"]is True and terminal["output_durable"]is True and terminal["terminal_publication_confirmed"]is True,"actual successful own cold")
for name,count in(("stdout",6647),("stderr",0)):
 stream=output[name];data=bytes.fromhex(stream["bytes_hex"]);need(len(data)==stream["size"]==stream["next_offset"]==count and stream["offset"]==0 and stream["eof"]is True and data.decode()==stream["text"],"full actual cold logs")
report=json.loads(read(COLD/"report.json","0e5e853022659497941e045e8ed5426b4421ec9b6f5c60559f8b713d53106d12"));need(json.loads(output["stdout"]["text"].splitlines()[-1])==report,"complete emitted cold report")
build_raw=read(D/"build.json","4d7e44d78c7a12df32cfae3df4c62a2be8aeb9878503bb3cc7e126198945ccea");build=json.loads(build_raw)
source="87bff1d98bd790374bebaff036945ed9f5d7b0a817dfbe80ec7eff157e12e685";native_sha="d0d3186aa178d03c45b9f89425ae5dcb4cf7e2bbb9e010f5d10e1700773c2817"
need(build["source_sha256"]==report["source_sha256"]==source and build["native_sha256"]==report["native_sha256"]==native_sha and build["status"]=="PASS_NATIVE_BUILD_ONLY"and build["functions"]==1433 and len(build["units"])==27 and build["objects_reused"]is False,"actual candidate source/build")
native=read(D/"heptatorch",native_sha);need(len(native)==6033408 and native[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",native,18)[0]==62,"full actual x86_64 ELF")
allocator=native.find(cap.ALLOCATOR_CODE);free=native.find(cap.FREE_CODE);need(allocator>=0 and free==allocator+149,"full adjacent bodies")
for code,offset in((cap.ALLOCATOR_CODE,allocator),(cap.FREE_CODE,free),(cap.ALLOCATOR_CODE+cap.FREE_CODE,allocator)):
 need(native.find(code)==offset and native.find(code,offset+1)==-1,"three complete unique machine-code matches")
phoff=struct.unpack_from("<Q",native,32)[0];entsize=struct.unpack_from("<H",native,54)[0];count=struct.unpack_from("<H",native,56)[0]
need(entsize==56 and count>0 and phoff+count*entsize<=len(native),"complete program header table");segments=[]
for i in range(count):
 kind,flags,offset,vaddr,paddr,size,memsize,alignment=struct.unpack_from("<IIQQQQQQ",native,phoff+i*entsize)
 need(offset+size<=len(native),"every full ELF file extent")
 if kind==1 and flags&1 and offset<=allocator and free+47<=offset+size:segments.append(dict(offset=offset,bytes=size,virtual_address=vaddr,flags=flags))
need(len(segments)==1,"entire allocator/free in one executable PT_LOAD")
source_rows=[(Path(p),r)for p,r in build["inputs"].items()if Path(p).name=="runtime.hepta"];owner_rows=[(Path(p),r)for p,r in build["inputs"].items()if Path(p).name=="owners.hepta"]
need(len(source_rows)==len(owner_rows)==1,"complete runtime/owners build input identity")
O.mkdir();(O/"bodies").mkdir();bodies={}
for rows,pin,wanted in((source_rows,source,cap.CORE_PINS),(owner_rows,cap.OWNERS,cap.OWNER_PINS)):
 p,r=rows[0];whole=read(p,pin);need(len(whole)==r["bytes"]and r["sha256"]==pin,"complete source file");functions=cap.functions(whole)
 for name,digest in wanted.items():
  body=functions[name];need(sha(body)==digest and body==read(Path(prior["source_bodies"][name]["path"]),digest),"whole unchanged allocation/accounting function")
  target=O/"bodies"/(name+".hepta");write(target,body);bodies[name]=dict(prior["source_bodies"][name],path=str(target),bytes=len(body),sha256=digest,whole_parent1409_equal=True)
current=dict(prior,schema="heptatorch.rankn152.singleton1433-cold-allocation-authority.v1",functions=1433,source_sha256=source,native_sha256=native_sha,build_directory=str(D),build_sha256=sha(build_raw),build_authority_path=str(COLD/"actual-authority-raw-v1.json"),build_authority_sha256=sha(authority_raw),allocator_offset=allocator,free_offset=free,executable_segment=segments[0],owners_path=str(owner_rows[0][0]),source_bodies=bodies,candidate_source_contract_sha256="a2663013cdbf989192d90376e708be27364b1de411d614d7c043ff1cdefa994a",parent1409_authority_path=str(prior_path),parent1409_authority_sha256=sha(prior_raw),original_resource_role7_native_qualification_transferred=False)
out=js(current);write(O/"allocator-authority.json",out)
result=dict(status="PASS_ACTUAL1433_FULL_ELF_UNIQUE_ALLOCATOR_AND8_WHOLE_BODIES_ONLY",source_sha256=source,native_sha256=native_sha,build_sha256=sha(build_raw),authority_bytes=len(out),authority_sha256=sha(out),allocator_offset=allocator,free_offset=free,source_functions=8,whole_original_formula_unchanged=True,original_margin65536=True,old_pressure128_unchanged=True,Owner_capture_limit512MiB_unchanged=True,native_executed=False,allocation_failure_site_observed=False)
write(O/"report.json",js(result));print(json.dumps(result,sort_keys=True),flush=True)
