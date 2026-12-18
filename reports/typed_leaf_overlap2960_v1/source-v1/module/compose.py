#!/usr/bin/env python3
"""Compose and fully check frozen2960 from the complete frozen2954 source."""
import argparse,hashlib,importlib.util,json,re,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
FUNCTION=re.compile(rb'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n',re.M)
CHANGED=('leafov1_admit','leafov1_scatter_seed','leafov1_extent','leafov1_normalize')
HELPERS=('leafbounds2960_view_span','leafbounds2960_base_shift')
PARENT=dict(bytes=9773569,sha256='9ef8ba587d086047a2a94da125583b330bae302787539e87078e04d953fc257e')
TARGET=dict(bytes=9798409,sha256='2215f496575c2779cba9fd7831c769d68aa5daf392435ddf2d85fb217b6036f6')
KERNEL_SHA='1299449b6a545c0aee5be46bcf006001e7905387f9c81e0cb4e7fa50e57c0d7a'
SUPPORT={'kernels.hepta':KERNEL_SHA,'basis-source-checker.py':'9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7','basis-full-parser.py':'6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead'}
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 path=Path(path);a=path.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink();raw=path.read_bytes();b=path.lstat();fields=('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns','st_nlink');assert all(getattr(a,k)==getattr(b,k)for k in fields)and len(raw)==a.st_size;return raw
def functions(raw):
 matches=list(FUNCTION.finditer(raw));result={m[1].decode():m[0]for m in matches};assert len(result)==len(matches)==len(re.findall(rb'^fn ',raw,re.M));return result
def load(path,raw,name):
 spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec);exec(compile(raw,str(path),'exec'),module.__dict__);return module
def compose(parent_path):
 paths=[Path(parent_path),Path(__file__).resolve(),*[HERE/name for name in SUPPORT]];snapshots=[read(p)for p in paths];parent=snapshots[0];support=dict(zip(SUPPORT,snapshots[2:]));assert pin(parent)==PARENT
 for name,digest in SUPPORT.items():assert pin(support[name])['sha256']==digest
 before=functions(parent);authored=functions(support['kernels.hepta']);assert len(before)==2954 and tuple(authored)==CHANGED+HELPERS and b''.join(authored.values())==support['kernels.hepta']
 source=parent;patches=[]
 for name in CHANGED:
  old=before[name];alias='leafbounds2960_old_'+name;assert alias not in before
  preserved=old.replace(('fn '+name+'(').encode(),('fn '+alias+'(').encode(),1);assert preserved.replace(('fn '+alias+'(').encode(),('fn '+name+'(').encode(),1)==old
  replacement=preserved+authored[name];assert source.count(old)==1;source=source.replace(old,replacement,1);patches.append((old,replacement))
 suffix=b''.join(authored[name]for name in HELPERS);source+=suffix;inverse=source[:-len(suffix)]
 for old,new in reversed(patches):assert inverse.count(new)==1;inverse=inverse.replace(new,old,1)
 assert inverse==parent and pin(source)==TARGET
 after=functions(source);added={*HELPERS,*('leafbounds2960_old_'+name for name in CHANGED)};assert len(after)==2960 and set(after)-set(before)==added and {name for name in before if before[name]!=after[name]}==set(CHANGED)
 parser=load(HERE/'basis-full-parser.py',support['basis-full-parser.py'],'viewbounds2960_original_parser');parsed=parser.parse_source(source);assert parsed['functions']==2960 and set(parsed['definitions'])==set(after)
 checker=load(HERE/'basis-source-checker.py',support['basis-source-checker.py'],'viewbounds2960_original_checker')
 for name,body in after.items():checker.check_function(name,body)
 dependencies={name:sorted({x.decode()for x in re.findall(rb'"function"\s*:\s*"(\w+)"',body)})for name,body in after.items()};old_external=checker.external(before);new_external=checker.external(after)
 assert new_external==old_external=={'cg_putw','rng_next','rng_next64','rng_restore','rng_seed','rng_unit32','rng_unit64','round_bf16','round_f16'}
 assert all(set(dependencies[name])<=set(after)for name in set(CHANGED)|added)
 arity={name:len(re.match(rb'^fn \w+\((.*?)\)',body)[1].split(b','))if re.match(rb'^fn \w+\((.*?)\)',body)[1]else 0 for name,body in after.items()}
 for body in after.values():
  for args,target in re.findall(rb' = call\((.*?)\) \{"function":"(\w+)"\}',body):
   if target.decode()in arity:assert (len(args.split(b','))if args else 0)==arity[target.decode()]
   else:assert target.decode()in old_external
 visited=set();active=set()
 def visit(name):
  assert name not in active,('recursive source call graph',name)
  if name in visited:return
  active.add(name)
  for child in dependencies[name]:
   if child in after:visit(child)
  active.remove(name);visited.add(name)
 for name in after:visit(name)
 assert all(read(path)==raw for path,raw in zip(paths,snapshots))
 report=dict(schema='heptatorch.typed-overlap-viewbounds2960.source.v1',status='PASS_COMPLETE_2954_BYTE_INVERSE_AND_ALL2960_SOURCE_ONLY',parent={**PARENT,'functions':2954},source={**TARGET,'functions':2960},functions=2960,parent_functions=2954,changed_parent_functions=list(CHANGED),unchanged_parent_functions=2950,added_functions=sorted(added),complete_parent_inverse=True,complete_parent_byte_inverse=True,complete2954_byte_inverse=True,output_identity_frozen=True,original_complete_top_level_parser_functions=2960,all_functions_ssa_and_call_arity_checked=True,complete_call_graph_acyclic=True,unchanged_external_native_dependencies=sorted(old_external),source_inputs={str(path.resolve()):{**pin(raw),'mode':stat.S_IMODE(path.stat().st_mode)}for path,raw in zip(paths,snapshots)},function_population={name:{**pin(body),'calls':dependencies[name]}for name,body in after.items()},native_executed=False,torch_executed=False,runtime_qualified=False)
 return source,report
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--parent',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 source,report=compose(a.parent);a.output.mkdir(parents=True,exist_ok=False);(a.output/'aggregate.hepta').write_bytes(source)
 for name in('report.json','source-admission.json'):(a.output/name).write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
 print(json.dumps({k:report[k]for k in('status','source','parent','complete_parent_inverse')}))
if __name__=='__main__':main()
