#!/usr/bin/env python3
"""Compose the Half computed-gradient Version fix with all original source checks."""
import argparse,hashlib,importlib.util,json,re,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT={"bytes":9738753,"sha256":"239be01e53e46e86c33fe15bfee5587e7bd60d14ae0664b568c2f2e8c36b7dc2"}
TARGET="halfclone2806_backward"
ALIAS="halfgradversion2990_previous_backward"
NAMES=("halfgradversion2990_computed_accumulate","halfgradversion2990_computed_backward","halfgradversion2990_has_computed_path",ALIAS)
COMMON="tools/current_runtime/common2764_bool_bitwise_v1/compose.py"
PARSER="tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py"
OWN=("compose.py","emit.py","kernels.hepta","emission.json","inputs-lock.json","build.py","freeze.py")
FUNCTION=re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",re.M)
def need(v,m):
 if not v:raise ValueError(m)
def identity(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def read(path):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"ordinary complete input")
 b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable whole input");return b
def functions(b):
 rows=list(FUNCTION.finditer(b));f={m[1].decode():m[0] for m in rows};need(len(rows)==len(f)==len(re.findall(rb"^fn ",b,re.M)),"complete unique census");return f
def rename(b,n):return re.sub(rb"^fn \w+\(",("fn "+n+"(").encode(),b,count=1)
def module(p,n):
 before=read(p);s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);need(read(p)==before,"whole imported source unchanged");return m
def inverse(parent,source):
 before,after=functions(parent),functions(source)
 need(set(after)==set(before)|set(NAMES),"entire expected function set")
 suffix=b"".join(after[n] for n in sorted(NAMES));need(source.endswith(suffix),"entire ordered helper suffix")
 old=rename(after[ALIAS],TARGET);need(old==before[TARGET],"entire retained original backward")
 restored=source[:-len(suffix)];need(restored.count(after[TARGET])==1,"single complete target");restored=restored.replace(after[TARGET],old,1)
 need(restored==parent,"every original2986 byte and separator")
 need(all(after[n]==b for n,b in before.items() if n!=TARGET),"all other2985 original functions")
 return True
def corruptions(parent,source,common):
 out=[]
 def reject(name,body,check):
  try:check(body)
  except Exception as e:out.append({"name":name,"rejected":True,"error_type":type(e).__name__,"message":str(e)})
  else:raise ValueError("corruption accepted "+name)
 def change(a,b):
  need(source.count(a)==1,"unique whole corruption target");return source.replace(a,b,1)
 reject("undefined_SSA_use",change(b"call(classify_s,classify_node) {\"function\":\"halfgradversion2990_has_computed_path\"}",b"call(classify_s,classify_undefined) {\"function\":\"halfgradversion2990_has_computed_path\"}"),lambda x:common.structural(parent,x))
 reject("wrong_block_arity",change(b"  jump loop(s,node)\n",b"  jump loop(s)\n"),lambda x:common.structural(parent,x))
 reject("recursive_call_DAG",change(b'{\"function\":\"halfgradversion2990_computed_backward\"}',b'{\"function\":\"halfclone2806_backward\"}'),lambda x:common.structural(parent,x))
 after=functions(source);alias=after[ALIAS];damaged=alias.replace(b'const() {\"value\":1}',b'const() {\"value\":2}',1);need(damaged!=alias,"actual alias mutation")
 reject("changed_retained_original",source.replace(alias,damaged,1),lambda x:inverse(parent,x))
 before=functions(parent);old=before["gradient_binding"];damaged=old.replace(b'const() {\"value\":220}',b'const() {\"value\":221}',1);need(old!=damaged,"actual protected original mutation")
 reject("changed_protected_parent_body",source.replace(old,damaged,1),lambda x:inverse(parent,x))
 need(len(out)==5 and all(r["rejected"] for r in out),"all five actual corruption rejections")
 return out
def generate(parent,repository):
 root=Path(repository).resolve(strict=True);need(identity(parent)==PARENT,"whole exact2986 parent")
 before=functions(parent);need(len(before)==2986,"entire parent census")
 original=json.loads(read(HERE/"inputs-lock.json"))["files"]
 need(all(identity(read(root/p))==v for p,v in original.items()),"whole fixed original source checks")
 own={n:identity(read(HERE/n)) for n in OWN}
 emitter=module(HERE/"emit.py","typed_half_gradient_version_emitter")
 kernels,emission=emitter.derive(parent)
 need(kernels==read(HERE/"kernels.hepta") and emission==json.loads(read(HERE/"emission.json")),"entire deterministic authored code and derivation")
 k=functions(kernels);need(set(k)==set(NAMES)|{TARGET} and not set(NAMES)&set(before),"exact one replacement and four helpers")
 source=parent.replace(before[TARGET],k[TARGET],1)+b"".join(k[n] for n in sorted(NAMES))
 need(inverse(parent,source),"whole original source inverse")
 common=module(root/COMMON,"typed_half_gradient_version_original_structure");structure=common.structural(parent,source)
 parser=module(root/PARSER,"typed_half_gradient_version_strict_parser")
 p,q=parser.parse_source(parent),parser.parse_source(source);after=functions(source)
 need(p["definitions"]==before and q["definitions"]==after and not p["imports"] and not q["imports"] and not p["exports"] and not q["exports"],"strict whole source envelopes")
 helper=module(root/common.CHECKER,"typed_half_gradient_version_original_abi")
 closure,external=common.closure(after,[TARGET,*NAMES],helper.external(before))
 controls=corruptions(parent,source,common)
 need(all(identity(read(root/p))==v for p,v in original.items()) and all(identity(read(HERE/n))==v for n,v in own.items()),"all original and new whole inputs unchanged")
 return source,dict(schema="heptatorch.typed-training-half-gradient-version.source-admission.v1",status="PASS_COMPLETE_COMPUTED_GRADIENT_VERSION_SOURCE_ONLY",parent=PARENT,source=identity(source),functions=2990,
  changed_functions=[TARGET],added_functions=sorted(NAMES),original_files=original,own_files=own,
  complete_parent_inverse=True,all_other_original_functions_unchanged=True,complete_emission=emission,
  structure=structure,strict_source_parser={n:q[n] for n in ("functions","blocks","instructions")},
  complete_dependency_closure=closure,complete_external_dependency_closure=external,corruption_controls=controls,all_complete_inputs_unchanged=True,
  native_executed=False,runtime_qualified=False,full_pytorch_rewrite_complete=False)
def expected_lock(r):
 return dict(schema="heptatorch.typed-training-half-gradient-version.source-lock.v1",**{k:r[k] for k in ("parent","source","functions","changed_functions","added_functions","original_files","own_files","complete_dependency_closure","complete_external_dependency_closure")})
def compose(parent_path,expected_parent_sha256=PARENT["sha256"],repository=None):
 need(__debug__ and expected_parent_sha256==PARENT["sha256"],"fixed parent with assertions")
 raw=read(parent_path);source,r=generate(raw,HERE.parents[2] if repository is None else repository);lock=read(HERE/"source-lock.json")
 need(json.loads(lock)==expected_lock(r) and read(parent_path)==raw and read(HERE/"source-lock.json")==lock,"whole source lock and parent unchanged")
 r["source_lock"]=identity(lock);return source,r
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",type=Path,required=True);p.add_argument("--repository",type=Path,default=HERE.parents[2]);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 s,r=compose(a.parent,PARENT["sha256"],a.repository);a.output.mkdir(parents=True,exist_ok=False);(a.output/"aggregate.hepta").write_bytes(s);(a.output/"source-admission.json").write_text(json.dumps(r,sort_keys=True,indent=2)+"\n");print(json.dumps({k:r[k] for k in ("status","functions","source")},sort_keys=True))
if __name__=="__main__":main()

