#!/usr/bin/env python3
"""Pure is_contiguous query source over the exact immutable 1300-function parent."""
from pathlib import Path
import hashlib,json,re,stat
HERE=Path(__file__).resolve().parent
PARENT=Path("/home/qq/heptatorch-work/20261210-96be4b2d/integrated-retaintrue-math1300-draft-v1/source-v1/aggregate.hepta")
PARENT_SHA="3b747a4575a14809a43025ceafa3b87330a9b60bd93ea316f493af0901cb9d79"
CHANGED=("command",)
ADDED=("native_is_contiguous_channels_last","native_is_contiguous_memory_format","native_is_contiguous_command","is_contiguous_previous_command")
def need(ok,message):
 if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path,pin=None):
 path=Path(path);a=path.lstat();raw=path.read_bytes();b=path.lstat()
 sig=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and sig(a)==sig(b) and len(raw)==a.st_size,"stable complete single-link input "+str(path))
 need(pin is None or sha(raw)==pin,"complete input hash "+str(path));return raw
def bodies(raw):
 found=list(re.finditer(rb"^fn (\w+)\(.*?^end\n",raw,re.M|re.S));out={m[1].decode():m[0] for m in found}
 need(len(found)==len(out),"unique complete function bodies");return out
def rename(raw,old,new):
 prefix=("fn "+old+"(").encode();need(raw.startswith(prefix),"exact declaration prefix")
 return ("fn "+new+"(").encode()+raw[len(prefix):]
def once(raw,before,after):
 need(raw.count(before)==1,"one full-byte source occurrence");return raw.replace(before,after,1)
def construct(parent):
 need(sha(parent)==PARENT_SHA,"exact entire1300 parent");old=bodies(parent);need(len(old)==1300,"all1300 parent bodies")
 kernel=read(HERE/"kernels.hepta");dispatch=read(HERE/"command.hepta");k=bodies(kernel)
 need(set(k)==set(ADDED[:-1]) and set(bodies(dispatch))==set(CHANGED),"complete declared new function bodies")
 need(not(set(ADDED)&set(old)),"no new-name collisions")
 candidate=once(parent,old["command"],dispatch)+kernel+rename(old["command"],"command",ADDED[-1])
 new=bodies(candidate);need(len(new)==1304 and set(new)==set(old)|set(ADDED),"exact1304 source")
 need({n for n in old if old[n]!=new[n]}==set(CHANGED),"all1299 undeclared functions byte unchanged")
 return candidate
def recover_parent(candidate):
 parent=read(PARENT,PARENT_SHA);need(candidate==construct(parent),"exact complete candidate construction")
 old,new=bodies(parent),bodies(candidate);raw=candidate
 need(new[ADDED[-1]]==rename(old["command"],"command",ADDED[-1]),"complete previous dispatcher preserved")
 for name in ADDED:raw=once(raw,new[name],b"")
 raw=once(raw,new["command"],old["command"])
 need(raw==parent,"whole1300 original bytes restored");return raw
def verify_inputs():
 raw=read(HERE/"source-contract.json");contract=json.loads(raw)
 need(contract["schema"]=="heptatorch.tensor-is-contiguous-memory-format.source.v1" and contract["parent_source_sha256"]==PARENT_SHA,"source contract identity")
 need(contract["changed"]==list(CHANGED) and contract["added"]==list(ADDED) and contract["functions"]==1304,"exact source body domain")
 need(type(contract["native_qualification_transferred"])is bool and contract["native_qualification_transferred"]is False,"no inherited native result")
 result={PARENT:read(PARENT,PARENT_SHA),HERE/"source-contract.json":raw}
 for name,pin in contract["local_inputs"].items():
  path=Path(name);need(not path.is_absolute() and ".."not in path.parts and str(path)==name,"normalized local contract path")
  result[HERE/path]=read(HERE/path,pin)
 for row in contract["evidence_inputs"]:result[Path(row["path"])]=read(Path(row["path"]),row["sha256"])
 return result
def verify_source(candidate,bind=None):
 inputs=verify_inputs();contract=json.loads(inputs[HERE/"source-contract.json"])
 need(sha(candidate)==contract["source_sha256"],"frozen full candidate SHA")
 parent=recover_parent(candidate)
 if bind:
  for path,raw in inputs.items():need(bind(path,sha(raw))==raw,"complete source binding")
 for path,raw in inputs.items():need(read(path,sha(raw))==raw,"all source inputs unchanged")
 return dict(source_sha256=sha(candidate),functions=1304,parent_source_sha256=sha(parent),whole_parent_byte_inverse=True,
  changed=list(CHANGED),added=list(ADDED),native_qualification_transferred=False,full_upstream_contract_qualified=False)
