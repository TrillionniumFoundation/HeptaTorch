#!/usr/bin/env python3
"""Complete120 source handoff with explicit external evidence and exact UTF8 restore."""
from pathlib import Path
import base64,hashlib,json,stat,zlib
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");C=B/"continuation-inputs"
Q=B/"HeptaTorch/tools/current_runtime/rankn_i64_prod_qualification_v2"
O=B/"publication-rankn-i64-prod1425-qualification-source-v2"
def need(v,m):
 if not v:raise AssertionError(m)
def sha(x):return hashlib.sha256(x).hexdigest()
def js(x):return(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def stable(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"single regular input")
 raw=p.read_bytes();b=p.lstat()
 need((a.st_dev,a.st_ino,a.st_size,a.st_mode,a.st_mtime_ns,a.st_ctime_ns)==(b.st_dev,b.st_ino,b.st_size,b.st_mode,b.st_mtime_ns,b.st_ctime_ns)and len(raw)==a.st_size,"whole stable file")
 raw.decode();return raw,stat.S_IMODE(a.st_mode)
def write(p,raw,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(raw)
 p.chmod(mode)
def main():
 need(not O.exists(),"new handoff only")
 cr,cm=stable(Q/"source-contract.json");need(sha(cr)=="2841b8e5968f4997e4c18b6b39a11c7180093a1ca6f8538062ec6d095e391244","final candidate contract")
 c=json.loads(cr);files={};external=[];root="tools/current_runtime/rankn_i64_prod_qualification_v2";ev="evidence/rankn-i64-prod1425-qualification-source-v2"
 def add(path,logical):
  raw,mode=stable(path);need(logical not in files,"unique publication path");files[logical]=(raw,mode,path)
 need({p.relative_to(Q).as_posix()for p in Q.rglob("*")if p.is_file()}==set(c["local_inputs"])|{"source-contract.json"},"complete source census")
 for n,r in c["local_inputs"].items():
  raw,mode=stable(Q/n);need(len(raw)==r["bytes"]and sha(raw)==r["sha256"],"every complete source file")
  files[root+"/"+n]=(raw,mode,Q/n)
 files[root+"/source-contract.json"]=(cr,cm,Q/"source-contract.json")
 need(len(files)==120,"full120 source files")
 control_names=[
 "prepare-rankn-i64-prod1425-qualification-v1.py","prepare-rankn-i64-prod1425-qualification-v1-input.json",
 "prod154-qualification-preparation-dff3-failure-authority-v1.json",
 "complete-prod154-qualification-preparation-v2.py","complete-prod154-qualification-preparation-v2-input.json",
 "prod154-qualification-wrapper-completion-v2-actual-authority.json",
 "run-rankn-i64-prod1425-qualification-source-v1.py","run-rankn-i64-prod1425-qualification-source-v1-derivation.json",
 "prepare-prod154-arena-provenance-qualification-v2.py","prod154-arena-provenance-preparation-v2-actual-authority.json",
 "run-rankn-i64-prod1425-qualification-source-v2.py","run-rankn-i64-prod1425-qualification-source-v2-derivation.json",
 "launch-rankn-i64-prod1425-qualification-source-v2-intent.json",
 "launch-rankn-i64-prod1425-full43100-native-v1-intent.json","launch-rankn-i64-prod1425-full43100-native-v1-intent-derivation.json"]
 for name in control_names:add(C/name,ev+"/controllers/"+name)
 roots=["rankn-i64-prod1425-qualification-source-v1","rankn-i64-prod1425-qualification-source-v2",
  "rankn-i64-prod1425-qualification-preparation-v1","rankn-i64-prod1425-qualification-preparation-v2"]
 for r in roots:
  for p in sorted((B/r).rglob("*")):
   if not p.is_file():continue
   raw,mode=stable(p);relative=p.relative_to(B/r).as_posix()
   if len(raw)>262144:external.append(dict(path=str(p),bytes=len(raw),sha256=sha(raw),mode=mode,reason="large source observation/index retained outside this code handoff"))
   else:files[ev+"/actual/"+r+"/"+relative]=(raw,mode,p)
 for name,r in c["reference_files"].items():
  external.append(dict(path=str(B/"rankn-i64-prod-reference-v1"/name),**r,reason="fixed reference physical bytes are an explicit external prerequisite"))
 readme=("# Product154 qualification source and actual SOURCE results\n\n"
 "All120 files of the frozen v2 producer are included, including whole previous101 and immediate114 inverse metadata. "
 "The candidate is1425/source16ac9c87 and ELFadf92450; native qualification is not included or inferred. "
 "Actual SOURCE e102 passed73 original refusals,45 recorded135-Owner arena controls and39 synthetic growth controls. "
 "The full43100 fixed population is29672 successful outputs,11936 IndexError/status2,1492 TypeError/status7. "
 "There are1492 geometry children plus one independent protocol child;154 protocol refusals and8 late-failure transactions are separately planned. "
 "All17 fields, complete Owner/transport predicates, Session120 and outer7200/8GiB are retained.\n\n"
 "The failed preparation dff3 and failed source e09b are preserved. V2 changes provenance metadata only; all33 Python modules are whole-byte identical to v1. "
 "The original arena allocation and reclamation rules are unchanged. "
 "External identities are listed completely; large fixed reference, official installation, source input indices, "
 "product aggregate, ELF and compiler objects are not copied here. This package is not a complete offline native record.\n").encode()
 files[ev+"/README.md"]=(readme,0o644,None)
 external_bytes=js(dict(schema="heptatorch.prod154.code-handoff-external-identities.v1",files=external,
  source_build_published_commit="3bc8d44ec594c20c1223e83ab51da72fe8e527b2",native_records_included=False))
 files[ev+"/external-identities.json"]=(external_bytes,0o644,None)
 O.mkdir();entries=[];manifest=[]
 for path,(raw,mode,physical)in sorted(files.items()):
  git=hashlib.sha1(("blob "+str(len(raw))+"\0").encode()+raw).hexdigest()
  entries.append(dict(path=path,mode="100755"if mode&0o111 else"100644",type="blob",content=raw.decode()))
  manifest.append(dict(path=path,bytes=len(raw),sha256=sha(raw),git_blob_sha1=git,mode="100755"if mode&0o111 else"100644",physical_mode=mode,physical_path=str(physical)if physical else None))
  write(O/"payload"/path,raw,mode);write(O/"restored"/path,raw,mode)
  for base in("payload","restored"):
   rr,rm=stable(O/base/path);need(rr==raw and rm==mode,"complete byte and physical-mode restore")
 for path,(raw,mode,physical)in files.items():
  if physical:need(stable(physical)==(raw,mode),"all actual sources unchanged")
 tree=js(entries);man=js(dict(schema="heptatorch.publication.complete-utf8-files.v1",files=manifest,production_files=120,external_identities=len(external)))
 write(O/"tree-entries.json",tree);write(O/"manifest.json",man)
 transport=[]
 for name,raw in(("tree-entries",tree),("manifest",man)):
  packed=zlib.compress(raw,9);chunks=[]
  for index,off in enumerate(range(0,len(packed),45000)):
   part=packed[off:off+45000];text=base64.b64encode(part);path=O/"transport"/name/("part-%04d.txt"%index);write(path,text)
   chunks.append(dict(index=index,path=str(path),raw_bytes=len(part),raw_sha256=sha(part),text_bytes=len(text),text_sha256=sha(text)))
  need(zlib.decompress(packed)==raw,"complete transport inverse")
  record=dict(schema="heptatorch.zlib-text-transport.v1",original=dict(path=str(O/(name+".json")),bytes=len(raw),sha256=sha(raw)),compressed=dict(bytes=len(packed),sha256=sha(packed)),chunks=chunks)
  index_path=O/"transport"/name/"index.json";idx=js(record);write(index_path,idx);transport.append(dict(name=name,path=str(index_path),bytes=len(idx),sha256=sha(idx)))
 write(O/"transport-indexes.json",js(transport))
 report=dict(schema="heptatorch.prod154.qualification-source-handoff.v1",status="PASS_COMPLETE_SOURCE_UTF8_AND_FULL_BYTES_MODES_RESTORE_ONLY",
  production_files=120,payload_files=len(files),selected_bytes=sum(len(v[0])for v in files.values()),external_files=len(external),
  source_contract_sha256=sha(cr),tree=dict(bytes=len(tree),sha256=sha(tree)),manifest=dict(bytes=len(man),sha256=sha(man)),transport=transport,
  actual_source_job_id="1a269bb8fff-10ced-e102",native_executed=False,Torch_executed=False,native_records_included=False)
 write(O/"report.json",js(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
