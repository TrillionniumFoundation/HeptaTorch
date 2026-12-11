#!/usr/bin/env python3
"""Independent c5e successor with the repaired targeted entry; no numerical execution."""
import hashlib,importlib.util,json,re,stat,sys,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");T=B/"HeptaTorch/tools/current_runtime"
O=B/"negative-softmax1265-targeted-entry-v1/source-v1"
P=B/"negative-softmax1251-composition-v1"
F=B/"targeted-grad-subset-leaves-draft-v1/source-v4-single-owner-abi"
N=T/"negative_f32_preserve_format_v1"
PARENT="c5e448bb4ad371ba6290ce73069bf9fa4a4faa65445f0446f705dc612777f0ca"
FIXED="5bc91c0cf280169c5207b4012ee1cc6bc24f0b6b891b9f76d978e8c4e4a2a05b"
BUILD="9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d"
ALPHA="0ca374eb37a893313e7127d73d9934f47ad5e5b9ec648853bd59e1eac147bc80"
PROVIDER="94315de3466c3b51801b507a8b44ec2758ea44402cdcf3ad1710e95db5a3af53"
NP="dfb2f83ec3896242e62e7d60ce2d69e2d9dfdfd0ef9936ef929fda8e508b5d20"
NC="650a97ae677f8e8a826931e660c4622fdb379b4b6a77965a2f20495b051c3c27"
WATCH={}
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
def read(p,pin=None):
 p=Path(p);a=p.lstat();raw=p.read_bytes();z=p.lstat()
 sig=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 need(p.is_absolute()and p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode)and a.st_nlink==1 and sig(a)==sig(z)and len(raw)==a.st_size,"whole stable regular input "+str(p))
 need(pin is None or sha(raw)==pin,"whole input SHA "+str(p));need(p not in WATCH or WATCH[p]==raw,"one input identity");WATCH[p]=raw;return raw
def module(p,pin,name):
 raw=read(p,pin);spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def emit(name,raw):
 p=O/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(raw)
 return dict(path=str(p),bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(p.stat().st_mode))
def js(name,x):return emit(name,(json.dumps(x,sort_keys=True,indent=2)+"\n").encode())
def rows(raw):
 matches=list(re.finditer(rb"^fn (\w+)\(.*?^end\n",raw,re.M|re.S));out={m[1].decode():m[0]for m in matches};need(len(out)==len(matches),"unique function names");return out
def once(raw,old,new):
 need(old!=new and old and raw.count(old)==1,"unique complete replacement");return raw.replace(old,new,1)
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12),"frozen isolated unoptimized Python3.12")
 O.mkdir(parents=True,exist_ok=False);read(Path(__file__).resolve())
 parent=read(P/"aggregate.hepta",PARENT);fixed=read(F/"aggregate.hepta",FIXED);old=rows(parent);fns=rows(fixed)
 census=json.loads(read(B/"negative-softmax1251-targeted-entry-census-v1/report.json","aaf5e1c7810dce54a53a01816e14235a8e6846b60a0c76aa016a0c0b042a103e"))
 need(census["source_sha256"]==PARENT and census["fixed_entry_source_sha256"]==FIXED and census["existing_family_in_c5e"]==[]and census["complete_previous_command_alias_equal"]is True,"actual independent source census")
 names=[n for n in fns if n.startswith("native_targeted_grad_")or n=="targeted_grad_previous_command"]
 need(len(old)==1251 and len(fns)==1251 and len(names)==14 and not(set(names)&set(old)),"different whole1251 sources; absent family")
 need(sorted(names)==census["proposed_added_names"],"exact fourteen declared additions")
 before=old["command"];after=fns["command"]
 need(fns["targeted_grad_previous_command"]==before.replace(b"fn command(",b"fn targeted_grad_previous_command(",1),"entire actual c5e command alias")
 family={name:fns[name]for name in names}
 for row in census["fixed_family"]:
  need(sha(family[row["name"]])==row["sha256"]and len(family[row["name"]])==row["bytes"],"every imported complete family body")
 abi=("execute","mark","cone","apply","capture","command")
 for name in abi:
  fn="native_targeted_grad_"+name;need(read(F/"after"/(fn+".hepta"),sha(family[fn]))==family[fn],"actual repaired six-body file "+fn)
 read(F/"same-owner-precondition.json","7784be07cc571957992d7016993d10f68e6c5cdf060d55a2cc3575fe3e672035")
 read(F/"whole-source-derivation.json","149c95c59cc4d1274662c9d7a594bdda2eb2f46ff0acfda347cdfc370742ed21")
 read(B/"targeted-grad-subset-leaves-draft-v1/compiler-single-owner-v1/report.json","d0933684bae41de3f896f41995a0dc3a50a402f947212ff26dc1f0e8557262d4")
 tail=b"".join(family[n]for n in names);candidate=once(parent,before,after)+tail;expected=sha(candidate);new=rows(candidate)
 need(len(new)==1265 and set(new)==set(old)|set(names),"actual1265 function set")
 need({n for n in old if new[n]!=old[n]}=={"command"},"only existing command changes")
 need(all(new[n]==old[n]for n in old if n!="command"),"1250 complete parent functions unchanged")
 need(all(new[n]==family[n]for n in names)and new["command"]==after,"all fifteen complete entry bodies equal actual fixed source")
 def construct(raw):
  need(raw==parent and sha(raw)==PARENT,"whole c5e parent");return once(raw,before,after)+tail
 def inverse(raw):
  need(sha(raw)==expected and raw.endswith(tail),"entire candidate and exact complete suffix")
  restored=once(raw[:-len(tail)],after,before)
  need(restored==parent and construct(restored)==raw,"whole c5e bidirectional inverse");return restored
 need(inverse(candidate)==parent,"complete inverse before parser")
 build=module(T/"build.py",BUILD,"c5e_targeted1265_original_builder")
 alpha=module(T/"integrated_activation1119_ssa/alpha.py",ALPHA,"c5e_targeted1265_original_alpha")
 provider=module(T/"integrated_activation1119_ssa/project.py",PROVIDER,"c5e_targeted1265_original_signatures")
 need(build.LIMITS["parameters"]==16,"unchanged original parameter limit")
 parsed=build.parse_source(candidate);need(parsed["functions"]==1265,"actual original complete parser")
 support={};sigs=provider.signatures(parsed["definitions"],support)
 for path,raw in support.items():need(read(path,sha(raw))==raw,"actual whole signature support")
 audits={name:alpha.audit(body,sigs,True)for name,body in parsed["definitions"].items()}
 block_parameters=[len(m[1].split(b","))if m[1]else 0 for m in re.finditer(rb"^block \w+\(([^)]*)\)$",candidate,re.M)]
 need(block_parameters and max(block_parameters)<=16,"all actual blocks within16")
 private={"native_targeted_grad_"+n for n in ("execute","mark","cone","apply","capture")}
 private_calls=[]
 for caller,body in new.items():
  for line in body.splitlines():
   m=re.search(rb"call\(([^)]*)\)\s+\{\"function\":\"([^\"]+)\"\}",line)
   if m and m[2].decode()in private:
    name=m[2].decode();args=[a.strip().decode()for a in m[1].split(b",")]
    mut=[i for i,t in enumerate(sigs[name][0])if t=="mutbuf"]
    need(len(mut)==1 and len(args)==len(sigs[name][0]),"one actual Owner capability on repaired private call")
    need(caller in set(names),"no undeclared parent caller of imported private API")
    private_calls.append(dict(caller=caller,callee=name,arguments=args,mutable_parameter_indexes=mut,complete_line=line.decode()))
 need(private_calls and any(q["caller"]=="native_targeted_grad_command"and q["callee"]=="native_targeted_grad_execute"for q in private_calls),"real command to execute single-Owner call")
 neg=module(N/"project.py",NP,"c5e_targeted1265_original_neg")
 nc=json.loads(read(N/"source-contract.json",NC))
 controls=module(N/"source_controls.py",nc["local_inputs"]["source_controls.py"],"c5e_targeted1265_neg_controls")
 variants=controls.variants(neg,candidate);need(len(variants)==18,"all original eighteen Neg variants")
 refusals=[]
 for name,bad,edits in variants:
  replay=candidate
  for edit in edits:
   replay=once(replay,edit["before"].encode(),edit["after"].encode())if edit["before"]else replay+edit["after"].encode()
  need(replay==bad,"actual full mutation construction")
  rejected=[]
  for role,fun in (("whole_inverse",inverse),("whole_construct",lambda raw:need(raw==construct(parent),"entire construction"))):
   try:fun(bad)
   except ValueError as e:rejected.append(dict(role=role,error=str(e)))
   else:raise AssertionError("accepted "+name)
  refusals.append(dict(name=name,bytes=len(bad),sha256=sha(bad),complete_edits=edits,rejections=rejected))
 emit("aggregate.hepta",candidate);emit("complete-parent.hepta",parent)
 emit("original/command.hepta",before);emit("changes/command.hepta",after)
 for name in names:emit("helpers/"+name+".hepta",family[name])
 js("complete-derivation.json",dict(schema="heptatorch.c5e-single-owner-targeted-entry.complete-inverse.v1",parent_sha256=PARENT,candidate_sha256=expected,imported_family_source_sha256=FIXED,changed=[dict(name="command",before=before.decode(),after=after.decode())],added=[dict(name=n,complete_body=family[n].decode())for n in names],unchanged=[dict(name=n,bytes=len(old[n]),sha256=sha(old[n]))for n in sorted(old)if n!="command"],whole_parent_byte_inverse=True,private_calls=private_calls))
 js("all-function-ssa.json",dict(source_sha256=expected,functions=1265,results=audits))
 js("source-controls.json",dict(status="PASS_ALL_ORIGINAL18_NEG_CONTROLS_ON_ENTRY_SUCCESSOR",source_sha256=expected,variants=18,refusals=36,records=refusals))
 for path,raw in list(WATCH.items()):need(read(path,sha(raw))==raw,"all before/after source inputs unchanged")
 inventory={str(path):dict(bytes=len(raw),sha256=sha(raw))for path,raw in WATCH.items()};js("input-inventory.json",inventory)
 result=dict(status="PASS_INDEPENDENT_C5E_TARGETED_ENTRY_SOURCE_PARSER_SSA_INVERSE_ONLY",source_sha256=expected,parent_sha256=PARENT,imported_family_source_sha256=FIXED,functions=1265,blocks=parsed["blocks"],instructions=parsed["instructions"],changed_functions=["command"],added_functions=names,unchanged_parent_functions=1250,all_14_imported_bodies_complete_equal=True,whole_c5e_byte_inverse=True,private_single_owner_calls=len(private_calls),original_parameter_limit=16,actual_maximum_block_parameters=max(block_parameters),original_neg_variants=18,original_neg_refusals=36,all_inputs_unchanged=True,source_input_count=len(WATCH),compiler_executed=False,model_executed=False,native_executed=False,old_model_qualification_transferred=False,old_compiler_qualification_transferred=False,whole800_source_seal=False)
 js("report.json",result);print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException:
  if O.exists()and not(O/"failure.json").exists():js("failure.json",dict(status="FAIL",traceback=traceback.format_exc(),native_executed=False))
  raise
