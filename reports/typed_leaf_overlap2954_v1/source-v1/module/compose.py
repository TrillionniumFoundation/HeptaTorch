#!/usr/bin/env python3
"""Compose the frozen2954 true-overlap candidate from the complete2939 source."""
import argparse,hashlib,importlib.util,json,re,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
FUNCTION=re.compile(rb'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n',re.M)
CHANGED=('leaflayout2849_geometry','leaflayout2849_dense','leaflayout2849_admit','leaflayout2849_plan','leaflayout2849_scatter')
HELPERS=('leafov1_domain','leafov1_admit','leafov1_sums','leafov1_counts','leafov1_find','leafov1_initialize','leafov1_build','leafov1_scatter_seed','leafov1_extent','leafov1_normalize')
SUPPORT={'kernels.hepta':(52928,'a9b6baa005dbd9432a81b8efa51cb0c299b6cef6abcd789edfe19d79d6c69ad5'),'basis-source-checker.py':(None,'9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7'),'basis-full-parser.py':(None,'6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead')}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def pin(raw):return dict(bytes=len(raw),sha256=sha(raw))
def read(path):
 path=Path(path);before=path.lstat();assert stat.S_ISREG(before.st_mode)and not path.is_symlink();raw=path.read_bytes();after=path.lstat()
 fields=('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns','st_nlink')
 assert len(raw)==before.st_size and all(getattr(before,k)==getattr(after,k)for k in fields)
 return raw
def functions(raw):
 matches=list(FUNCTION.finditer(raw));result={m[1].decode():m[0]for m in matches}
 assert len(result)==len(matches)==len(re.findall(rb'^fn ',raw,re.M));return result
def load(path,raw,name):
 spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec);exec(compile(raw,str(path),'exec'),module.__dict__);return module
def compose(parent_path):
 paths=[Path(parent_path),Path(__file__).resolve(),*[HERE/name for name in SUPPORT]]
 snapshots=[read(path)for path in paths];parent=snapshots[0];support=dict(zip(SUPPORT,snapshots[2:]))
 assert pin(parent)==dict(bytes=9720581,sha256='74764611917fe95fc1edb7b30a5724e7689686449aca4e52507b36e97b421f44')
 for name,(size,digest)in SUPPORT.items():assert (size is None or len(support[name])==size)and sha(support[name])==digest
 before=functions(parent);authored=functions(support['kernels.hepta']);assert len(before)==2939 and tuple(authored)==CHANGED+HELPERS and b''.join(authored.values())==support['kernels.hepta']
 source=parent;patches=[]
 for name in CHANGED:
  old=before[name];alias='leafov1_old_'+name;assert alias not in before
  previous=old.replace(('fn '+name+'(').encode(),('fn '+alias+'(').encode(),1)
  assert previous.replace(('fn '+alias+'(').encode(),('fn '+name+'(').encode(),1)==old
  replacement=previous+authored[name];assert source.count(old)==1;source=source.replace(old,replacement,1);patches.append((old,replacement))
 suffix=b''.join(authored[name]for name in HELPERS);source+=suffix;inverse=source[:-len(suffix)]
 for old,new in reversed(patches):assert inverse.count(new)==1;inverse=inverse.replace(new,old,1)
 assert inverse==parent and pin(source)==dict(bytes=9773569,sha256='9ef8ba587d086047a2a94da125583b330bae302787539e87078e04d953fc257e')
 after=functions(source);added={*HELPERS,*('leafov1_old_'+name for name in CHANGED)}
 assert len(after)==2954 and set(after)-set(before)==added and {name for name in before if before[name]!=after[name]}==set(CHANGED)
 parser=load(HERE/'basis-full-parser.py',support['basis-full-parser.py'],'overlap2954_original_parser');parsed=parser.parse_source(source)
 assert parsed['functions']==2954 and set(parsed['definitions'])==set(after)
 checker=load(HERE/'basis-source-checker.py',support['basis-source-checker.py'],'overlap2954_original_checker')
 for name,body in after.items():checker.check_function(name,body)
 dependencies={name:sorted({x.decode()for x in re.findall(rb'"function"\s*:\s*"(\w+)"',body)})for name,body in after.items()}
 old_external=checker.external(before);new_external=checker.external(after)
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
 report=dict(schema='heptatorch.typed-leaf-overlap2954.source.v1',status='PASS_COMPLETE_2939_BYTE_INVERSE_AND_ALL2954_SOURCE_ONLY',parent={**pin(parent),'functions':2939},source={**pin(source),'functions':2954},functions=2954,parent_functions=2939,changed_parent_functions=list(CHANGED),unchanged_parent_functions=2934,added_functions=sorted(added),complete_parent_inverse=True,complete_parent_byte_inverse=True,complete2939_byte_inverse=True,output_identity_frozen=True,original_complete_top_level_parser_functions=2954,all_functions_ssa_and_call_arity_checked=True,complete_call_graph_acyclic=True,unchanged_external_native_dependencies=sorted(old_external),source_inputs={str(path.resolve()):{**pin(raw),'mode':stat.S_IMODE(path.stat().st_mode)}for path,raw in zip(paths,snapshots)},function_population={name:{**pin(body),'calls':dependencies[name]}for name,body in after.items()},native_executed=False,torch_executed=False,runtime_qualified=False)
 return source,report
def main():
 parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument('--parent',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 source,report=compose(args.parent);args.output.mkdir(parents=True,exist_ok=False)
 (args.output/'aggregate.hepta').write_bytes(source)
 for name in('report.json','source-admission.json'):(args.output/name).write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
 print(json.dumps({k:report[k]for k in('status','source','parent','complete_parent_inverse')}))
if __name__=='__main__':main()
