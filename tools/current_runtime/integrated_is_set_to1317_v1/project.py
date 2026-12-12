#!/usr/bin/env python3
"""Whole-source admission for the HIA is_set_to extension over fixed1313."""
from pathlib import Path
import hashlib,json,re,stat,types
HERE=Path(__file__).resolve().parent
EXPECTED_SOURCE_SHA256="f7a9153ac3b0be12eae8c1b540a4ec02581ed69cbba4e7b66ccca32fd6c39a79"
PARENT=Path("/home/qq/heptatorch-work/20261210-96be4b2d/integrated-memory-formats1313-draft-v1/source-v1/aggregate.hepta")
PARENT_SHA="95b74ae1bf719b74bbfd4255ce4801382589382a7d447cf5bac48647d40d9cce"
PARENT_PROJECT_SHA="21d96b98fb8b520114415e0b81504d8b43076aaaecac02fe2af1c6b1f44a42bb"
PARENT_CONTRACT_SHA="4334726dbf4fe585890db6965ac1ff4fe685a3189c9111b4f2f100bdc2abe8a3"
ATOMS={"before/command.hepta":"68252c5e05f7616a7d54591f454e6e087a960036078380cf3101dce058e0fdc0","after/command.hepta":"e41f80b041838edd26d80dfb78347ea863b202160b3945f19c3094d8f39c9b5f","added/native_tensor_is_set_to_offset.hepta":"13274ecc0517325229d545f78f227be0b0e9b77151355bc566643e9f5f05fa8e","added/native_tensor_is_set_to.hepta":"b2ff6f5ec9c1c9d0ca19d6b9a2b8a321e59862576b4cbad94962589fc94e710e","added/native_tensor_is_set_to_command.hepta":"166469c89906ab884d6f01f5dbfbf3080e96785601241af8101357cb5b03ace6","added/is_set_to_previous_command.hepta":"925104bc469f8432f1c4dc196fef4b9dfc79fe142c5847ad36c8c1392360a253"}
ADDED_ORDER=["added/native_tensor_is_set_to_offset.hepta","added/native_tensor_is_set_to.hepta","added/native_tensor_is_set_to_command.hepta","added/is_set_to_previous_command.hepta"]
LOCAL_PATHS=set(ATOMS)|{"aggregate.hepta","project.py"}
def need(v,m):
 if not v:raise ValueError(m)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def stable(path,pin=None):
 path=Path(path);need(path.is_absolute()and path.resolve(strict=True)==path,"canonical source path")
 for item in(path,*path.parents):need(not stat.S_ISLNK(item.lstat().st_mode),"no source symlinks")
 a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single regular source")
 raw=path.read_bytes();b=path.lstat()
 fields=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(fields(a)==fields(b)and len(raw)==a.st_size and(pin is None or sha(raw)==pin),"whole stable pinned source: "+str(path))
 return raw
def functions(raw):
 matches=list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",raw,re.M))
 out={m[1].decode():m[0]for m in matches}
 need(len(out)==len(matches),"unique full HIA functions")
 return out
def evidence(bind=None):
 inputs={}
 def capture(path,pin=None):
  path=Path(path);raw=stable(path,pin)
  need(path not in inputs or inputs[path]==raw,"one source identity")
  if bind is not None:need(bind(path,sha(raw))==raw,"complete external binding")
  inputs[path]=raw;return raw
 pp=PARENT.parent/"project.py";pr=capture(pp,PARENT_PROJECT_SHA)
 capture(PARENT.parent/"source-contract.json",PARENT_CONTRACT_SHA)
 parent=capture(PARENT,PARENT_SHA)
 previous=types.ModuleType("_is_set_to_complete_previous_source");previous.__file__=str(pp)
 exec(compile(pr,str(pp),"exec",dont_inherit=True,optimize=0),previous.__dict__)
 prior_proof=previous.verify_source(parent,capture)
 for path,raw in previous.verify_inputs().items():need(capture(path,sha(raw))==raw,"entire previous source input")
 cr=capture(HERE/"source-contract.json");contract=json.loads(cr)
 need(contract["schema"]=="heptatorch.is-set-to1317.source-contract.v1"and contract["source_sha256"]==EXPECTED_SOURCE_SHA256 and contract["previous_source_sha256"]==PARENT_SHA,"fixed complete source contract")
 need(contract["functions"]==1317 and contract["previous_functions"]==1313 and contract["opcode"]==146,"exact declaration domain")
 need(set(contract["local_inputs"])==LOCAL_PATHS and contract["changed_previous_functions"]==["command"],"exact full local and changed-function domain")
 need(contract["native_executed"]is False and contract["native_qualification_transferred"]is False and contract["full_rewrite_complete"]is False,"source-stage scope")
 for path,pin in contract["local_inputs"].items():
  need(str(Path(path))==path and not Path(path).is_absolute()and".."not in Path(path).parts,"canonical local source")
  capture(HERE/path,pin)
 for path,pin in ATOMS.items():need(sha(inputs[HERE/path])==pin,"fixed entire new kernel or dispatcher")
 before=inputs[HERE/"before/command.hepta"];after=inputs[HERE/"after/command.hepta"]
 need(parent.count(before)==1 and before.startswith(b"fn command(")and after.startswith(b"fn command("),"whole command replacement")
 tail=b"".join(inputs[HERE/n]for n in ADDED_ORDER)
 alias=inputs[HERE/"added/is_set_to_previous_command.hepta"]
 need(alias==before.replace(b"fn command(",b"fn is_set_to_previous_command(",1),"whole previous command alias")
 candidate=parent.replace(before,after,1)+tail
 need(sha(candidate)==EXPECTED_SOURCE_SHA256 and inputs[HERE/"aggregate.hepta"]==candidate,"complete construction and actual aggregate")
 need(candidate[:-len(tail)].replace(after,before,1)==parent,"entire previous source inverse")
 old,new=functions(parent),functions(candidate)
 need(len(old)==1313 and len(new)==1317 and set(old).issubset(new),"complete source declaration population")
 need([n for n in old if old[n]!=new[n]]==["command"],"all1312 other previous function bodies unchanged")
 need(set(new)-set(old)=={Path(n).stem for n in ADDED_ORDER},"exact four added bodies")
 for path,raw in list(inputs.items()):need(stable(path,sha(raw))==raw,"all complete inputs unchanged")
 return candidate,parent,inputs,prior_proof,previous,sha(cr)

def verify_inputs():
 candidate,parent,inputs,proof,previous,contract_sha=evidence()
 return inputs
def verify_source(candidate,bind=None):
 actual,parent,inputs,proof,previous,contract_sha=evidence(bind)
 need(type(candidate)is bytes and candidate==actual,"entire supplied candidate")
 return dict(proof,source_sha256=EXPECTED_SOURCE_SHA256,functions=1317,
  source_contract_sha256=contract_sha,previous_source_sha256=PARENT_SHA,
  previous_functions=1313,changed_previous_functions=["command"],
  added_previous_functions=[Path(n).stem for n in ADDED_ORDER],
  added=proof["added"]+[Path(n).stem for n in ADDED_ORDER],
  whole_previous_parent_byte_inverse=True,all1312_other_previous_functions_unchanged=True,
  native_qualification_transferred=False,full_upstream_contract_qualified=False)
def recover_previous(candidate):
 actual,parent,inputs,proof,previous,contract_sha=evidence()
 need(type(candidate)is bytes and candidate==actual,"whole candidate before previous inverse")
 return parent
def recover_parent(candidate):
 actual,parent,inputs,proof,previous,contract_sha=evidence()
 need(type(candidate)is bytes and candidate==actual,"whole candidate before original1300 inverse")
 return previous.recover_parent(parent)
def recover_typed_parent(candidate):
 actual,parent,inputs,proof,previous,contract_sha=evidence()
 need(type(candidate)is bytes and candidate==actual,"whole candidate before typed1300 inverse")
 return previous.recover_typed_parent(parent)
