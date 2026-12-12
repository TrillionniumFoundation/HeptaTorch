#!/usr/bin/env python3
"""Create-only source/cold report increment; no compiler, Tensor, Torch or Git mutation."""
from pathlib import Path
import hashlib,json,os,stat,zlib,base64,sys
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");C=B/"continuation-inputs";T=B/"HeptaTorch/tools/current_runtime"
Q=T/"rankn_i64_cumsum_v1";REFQ=T/"rankn_i64_cumsum_reference_v1"
S=B/"rankn-i64-cumsum-draft-v1/source-v1";D=B/"rankn-i64-cumsum-draft-v1/native-build-v1"
REF=B/"rankn-i64-cumsum-fixed-reference-v1";V=B/"scope-cumsum155-observation-census-v1"
P=B/"publication-cumsum1431-source-cold-increment-v1";E="evidence/cumsum1431-source-cold-20261212"
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def js(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def read(p,h=None):
 a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"whole single-link source")
 raw=p.read_bytes();b=p.lstat();fields=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_size,x.st_mtime_ns,x.st_ctime_ns,x.st_nlink)
 need(fields(a)==fields(b)and len(raw)==a.st_size and(h is None or sha(raw)==h),"stable pinned whole source "+str(p));return raw,stat.S_IMODE(a.st_mode)
def write(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 p.chmod(mode);need(p.read_bytes()==b,"full byte write")
def main():
 need(not P.exists()and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"one source-only packaging run")
 P.mkdir();entries=[];manifest=[];seen=set();physical={}
 def add(p,name,pin=None):
  raw,mode=read(p,pin);need(name not in seen,"distinct Git leaf");seen.add(name);text=raw.decode("utf-8")
  target=P/"payload"/name;write(target,raw,mode)
  row=dict(path=name,mode="100755"if mode&0o111 else"100644",posix_mode=mode,bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),source=str(p))
  manifest.append(row);entries.append(dict(path=name,mode=row["mode"],type="blob",content=text));physical[str(p)]=(raw,mode)
 for root,contract,pin,prefix in(
  (Q,"source-contract.json","bfe5e4b2f974be8b923bc6991b6339a6ee8260c63475da3bd6e52b2eea2e1fc7","tools/current_runtime/rankn_i64_cumsum_v1"),
  (REFQ,"reference-contract.json","2dd3d14aa52fdc8ef239370997cc82cc1bf48d8d8255ae46fe94c758f291a225","tools/current_runtime/rankn_i64_cumsum_reference_v1")):
  raw,_=read(root/contract,pin);contract_obj=json.loads(raw)
  need({p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(contract_obj["local_inputs"])|{contract},"whole frozen production source census")
  for name,h in contract_obj["local_inputs"].items():add(root/name,prefix+"/"+name,h)
  add(root/contract,prefix+"/"+contract,pin)
 add(S/"aggregate.hepta","tools/current_runtime/rankn_i64_cumsum_v1/aggregate.hepta","64fc2b62ff5d0057be6b5718b62fc72faad097876ad5f41fcdd6adb34823034a")
 for name in("report.json","actual-authority-raw-v1.json","source-proof.json","source-controls.json","source-controller.py","source-controller-origin.py","source-controller-derivation.json","input-inventory.json","partition.stdout","partition.stderr","partition-process.json","partition/manifest.json","partition/partition.json"):
  add(S/name,E+"/source/"+name)
 for name in("build.json","own-controller-report.json","actual-authority-raw-v1.json","own-cold-controller.py","controller-input-inventory.json","manifest.json"):
  add(D/name,E+"/cold/"+name)
 add(D.parent/"cold-v1-admission.json",E+"/cold/admission.json")
 for name in("report.json","actual-authority-raw-v1.json"):
  add(REF/name,E+"/fixed-reference/"+name)
 for name in("report.json","examples.json","actual-authority-raw-v1.json"):
  add(V/name,E+"/reference-census/"+name)
 for name in("scope-cumsum155-fixed-reference-intent-v1.json","root-reviewed-cumsum155-fixed-reference-v1.json","scope-cumsum1431-source-intent-v1.json","scope-cumsum1431-own-cold-intent-v1.json","root-reviewed-cumsum1431-own-cold-v1.json","scope-cumsum1431-own-cold-launch-receipt-v1.json"):
  add(C/name,E+"/launch/"+name)
 add(Path(__file__),E+"/packager.py")
 outside={}
 for name,root in(("whole_reference",REF),("whole_SOURCE",S),("whole_cold",D)):
  rows={}
  for p in sorted(root.rglob("*")):
   if p.is_file():
    raw,mode=read(p);rows[p.relative_to(root).as_posix()]=dict(bytes=len(raw),sha256=sha(raw),mode=mode,in_increment=str(p)in physical)
  outside[name]=dict(root=str(root),files=rows)
 write(P/"external-complete-files.json",js(outside));add(P/"external-complete-files.json",E+"/external-complete-files.json")
 readme="""# CPU I64 Cumsum155: independent source and cold build
The complete22 frozen production files and23 fixed-reference files are preserved byte for byte. aggregate.hepta is an additional direct full-source leaf, not a mutation of the frozen physical production directory. Source e257 passed complete1431/1425 inverse, original parser/global SSA/ABI,10 source variants/20 rejections and27-unit partition. Own cold e3bd compiled all27 fresh objects and linked the exact380feee image under the unchanged tools and budgets.
The independent21422-case fixed Torch reference and semantic census passed. No Cumsum155 Tensor native qualification or pure numerical replay has run at this publication boundary. Full API/schema, allocation-pressure, float, autograd, dtype conversion and out= parity remain unclaimed.
This increment publishes code, full source proof/inverses/controls and actual source/cold/reference authority and reports. Complete raw reference observations, compiler objects, linked ELF and transitive raw originals remain outside this increment; external-complete-files.json pins the exact physical files. This is not a claim of standalone offline restoration of those raw datasets. Existing parent source packages remain explicit dependencies. No Git ref is changed by this packager.
"""
 write(P/"README.md",readme.encode());add(P/"README.md",E+"/README.md")
 for p,(raw,mode)in physical.items():need(read(Path(p))==(raw,mode),"all source bytes/modes unchanged")
 manifest.sort(key=lambda x:x["path"]);entries.sort(key=lambda x:x["path"])
 write(P/"manifest.json",js(dict(schema="heptatorch.cumsum1431.source-cold-increment.v1",files=manifest,scope="SOURCE_AND_COLD_BUILD_ONLY_WITH_FIXED_REFERENCE",raw_offline_complete=False)))
 write(P/"tree-entries.json",js(entries))
 indexes={}
 for name in("manifest.json","tree-entries.json"):
  raw=(P/name).read_bytes();packed=zlib.compress(raw,9);need(zlib.decompress(packed)==raw,"whole metadata inverse")
  root=P/"metadata-transport"/name;root.mkdir(parents=True);chunks=[]
  for ordinal,at in enumerate(range(0,len(packed),45000)):
   part=packed[at:at+45000];encoded=base64.b64encode(part);leaf="chunk-%04d.b64"%ordinal
   write(root/leaf,encoded);chunks.append(dict(name=leaf,bytes=len(part),sha256=sha(part),base64_bytes=len(encoded),base64_sha256=sha(encoded)))
  index=dict(schema="heptatorch.zlib-text-transport.v1",original_path=str(P/name),original_bytes=len(raw),original_sha256=sha(raw),compressed_bytes=len(packed),compressed_sha256=sha(packed),chunk_directory=str(root),chunks=chunks)
  write(root/"index.json",js(index));indexes[name]=dict(path=str(root/"index.json"),bytes=(root/"index.json").stat().st_size,sha256=sha((root/"index.json").read_bytes()))
 report=dict(status="PASS_COMPLETE_FROZEN_SOURCE_COLD_REPORTS_INCREMENT",entries=len(entries),production_files=45,additional_direct_aggregate=True,bytes=sum(r["bytes"]for r in manifest),manifest=dict(path=str(P/"manifest.json"),bytes=(P/"manifest.json").stat().st_size,sha256=sha((P/"manifest.json").read_bytes())),tree=dict(path=str(P/"tree-entries.json"),bytes=(P/"tree-entries.json").stat().st_size,sha256=sha((P/"tree-entries.json").read_bytes())),metadata_transport=indexes,all_original_bytes_modes_unchanged=True,native_qualification_transferred=False,Tensor_executed=False,Git_refs_changed=False,raw_datasets_included=False)
 write(P/"report.json",js(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
