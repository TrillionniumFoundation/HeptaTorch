#!/usr/bin/env python3
"""Join complete F64 clone bodies through exact retained original aliases."""
import argparse,hashlib,importlib.util,json,re,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT={"bytes":9525576,"sha256":"e135fa0aa01a23ee6cd68352cbaae0ce773286c11445150db190b869ecd8a2a9"}
FUNCTION=re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",re.M)
COMMON="tools/current_runtime/common2764_bool_bitwise_v1/compose.py"
PARSER="tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py"
OWN=("compose.py","kernels.hepta","donor-lock.json","inputs-lock.json","build.py","freeze.py")
def need(v,m):
 if not v:raise ValueError(m)
def identity(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(path):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),"ordinary complete source")
 b=p.read_bytes();z=p.lstat()
 need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete source")
 return b
def functions(b):
 rows=list(FUNCTION.finditer(b));f={m[1].decode():m[0] for m in rows}
 need(len(rows)==len(f)==len(re.findall(rb"^fn ",b,re.M)),"complete unique function census")
 return f
def rename(b,name):return re.sub(rb"^fn \w+\(",("fn "+name+"(").encode(),b,count=1)
def module(path,name):
 before=read(path);s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
 need(read(path)==before,"whole imported original unchanged");return m
def generate(parent,repository):
 root=Path(repository).resolve(strict=True);need(identity(parent)==PARENT,"whole exact typed-training2925 parent")
 before=functions(parent);need(len(before)==2925,"parent census")
 inputs=json.loads(read(HERE/"inputs-lock.json"))["files"]
 need(all(identity(read(root/p))==v for p,v in inputs.items()),"all original structural inputs")
 own={n:identity(read(HERE/n)) for n in OWN}
 raw=read(HERE/"kernels.hepta");lock=json.loads(read(HERE/"donor-lock.json"))
 need(lock["parent"]==PARENT and identity(raw)==lock["kernels"],"entire fixed extracted donor")
 k=functions(raw);added=set(lock["added"]);changes=lock["replacements"]
 need(len(added)==21 and len(changes)==8 and set(k)==added|set(changes) and not added&set(before),"entire declared native transplant")
 for n,pin in lock["added"].items():need(identity(k[n])==pin,"whole added donor "+n)
 source=parent
 for target,row in changes.items():
  original=rename(k[row["alias"]],target)
  need(original==before[target] and identity(original)==row["original_target"],"whole actual old target equals entire retained donor alias "+target)
  need(identity(k[target])==row["replacement"] and identity(rename(k[target],row["donor"]))==row["original_donor"],"whole donor replacement with only declaration relocation "+target)
  need(source.count(original)==1,"unique whole original body")
  source=source.replace(original,k[target],1)
 suffix=b"".join(k[n] for n in sorted(added));source+=suffix
 inverse=source[:-len(suffix)]
 for target,row in reversed(list(changes.items())):inverse=inverse.replace(k[target],before[target],1)
 need(inverse==parent,"every complete typed-training parent byte restored")
 after=functions(source)
 need(len(after)==2946 and all(after[n]==b for n,b in before.items() if n not in changes),"all other original bodies unchanged")
 common=module(root/COMMON,"typed_f64_clone_original_structure")
 structure=common.structural(parent,source)
 parser=module(root/PARSER,"typed_f64_clone_original_parser")
 p=parser.parse_source(parent);q=parser.parse_source(source)
 need(p["definitions"]==before and q["definitions"]==after and not p["imports"] and not q["imports"] and not p["exports"] and not q["exports"],"strict whole parent and candidate envelope")
 h=module(root/common.CHECKER,"typed_f64_clone_original_external")
 closure,external=common.closure(after,sorted(set(changes)|added),h.external(before))
 need(all(identity(read(root/n))==v for n,v in inputs.items()) and all(identity(read(HERE/n))==v for n,v in own.items()),"all whole original and new producers unchanged")
 return source,dict(schema="heptatorch.typed-training-f64-clone.source-admission.v1",status="PASS_COMPLETE_F64_CLONE_JOIN_SOURCE_ONLY",parent=PARENT,source=identity(source),functions=2946,
  changed_functions=list(changes),added_functions=sorted(added),complete_parent_inverse=True,all_other_original_functions_unchanged=True,
  original_files=inputs,own_files=own,complete_donor_extraction=lock,complete_dependency_closure=closure,complete_external_dependency_closure=external,
  structure=structure,strict_source_parser={n:q[n] for n in ("functions","blocks","instructions")},all_complete_inputs_unchanged=True,
  previous_qualification_transferred=False,native_executed=False,runtime_qualified=False,full_pytorch_rewrite_complete=False)
def expected_lock(r):
 keys=("parent","source","functions","original_files","own_files","changed_functions","added_functions","complete_dependency_closure","complete_external_dependency_closure")
 return dict(schema="heptatorch.typed-training-f64-clone.complete-source-lock.v1",**{k:r[k] for k in keys})
def compose(parent_path,expected_parent_sha256=PARENT["sha256"],repository=None):
 need(__debug__ and expected_parent_sha256==PARENT["sha256"],"exact parent with assertions")
 p=read(parent_path);source,r=generate(p,HERE.parents[2] if repository is None else repository)
 lock=read(HERE/"source-lock.json");need(json.loads(lock)==expected_lock(r),"all complete source-lock identities")
 need(read(parent_path)==p and read(HERE/"source-lock.json")==lock,"whole parent and lock unchanged")
 r["source_lock"]=identity(lock);return source,r
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",type=Path,required=True);p.add_argument("--repository",type=Path,default=HERE.parents[2]);p.add_argument("--output",type=Path,required=True)
 a=p.parse_args();source,r=compose(a.parent,PARENT["sha256"],a.repository);a.output.mkdir(parents=True,exist_ok=False);(a.output/"aggregate.hepta").write_bytes(source);(a.output/"source-admission.json").write_text(json.dumps(r,sort_keys=True,indent=2)+chr(10));print(json.dumps({k:r[k] for k in ("status","source","functions")},sort_keys=True))
if __name__=="__main__":main()
