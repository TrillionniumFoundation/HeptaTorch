#!/usr/bin/env python3
"""Execute only the unchanged resource-refusal prefix, with explicitly synthetic observations."""
import ast,hashlib,json,os,platform,sys,time
from pathlib import Path
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def need(x,m):
 if not x:raise AssertionError(m)
def main():
 start=time.monotonic();root=Path(__file__).resolve().parent;rawself=Path(__file__).read_bytes()
 need(hashlib.sha256(rawself).hexdigest()==sys.argv[1],'frozen checker')
 raw=(root/'TEST_PROCESS_AND_RESOURCES.py').read_bytes();runner=(root/'RUN_ONCE.py').read_bytes()
 need(pin(raw)==dict(bytes=6757,sha256='184b278124bdab392cc7e5530bd1eae284ab7c4bc5b17ebc0c98ff8bf0dc838e'),'whole original test')
 need(pin(runner)==dict(bytes=24176,sha256='966e840c14abb23fde7d44308f1a764b4705024d351736d352ca4ef94d372b47'),'whole final runner')
 tree=ast.parse(raw);fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='main')
 indexes=[i for i,n in enumerate(fn.body)if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='libc'for t in n.targets)]
 need(len(indexes)==1,'one explicit boundary before Linux subreaper and process tests')
 selected=fn.body[:indexes[0]];fragment=ast.fix_missing_locations(ast.Module(body=selected,type_ignores=[]))
 source=raw.decode();segments=[ast.get_source_segment(source,n)for n in selected];need(all(isinstance(x,str)for x in segments),'every original statement source')
 namespace={'__name__':'frozen_test_definitions','__file__':str(root/'TEST_PROCESS_AND_RESOURCES.py')}
 exec(compile(tree,'TEST_PROCESS_AND_RESOURCES.py','exec'),namespace)
 work=root/'resource-case-stage-v1';work.mkdir()
 with(work/'RUN_ONCE.py').open('xb')as f:f.write(runner)
 namespace['ROOT']=work
 try:exec(compile(fragment,'original_resource_refusal_prefix','exec'),namespace)
 finally:
  for key,value in namespace.get('saved',{}).items():
   if value is None:os.environ.pop(key,None)
   else:os.environ[key]=value
 need(len(namespace['rejected'])==26,'all26 unchanged refusals completed')
 report=dict(schema='heptatorch.owner-fusion.actual-original26-resource-refusals.v1',status='PASS_ALL26_ORIGINAL_RESOURCE_REFUSALS',checker=pin(rawself),original_test=pin(raw),original_runner=pin(runner),selected_original_statement_count=len(selected),selected_original_statement_pins=[pin(x.encode())for x in segments],all_original_resource_case_assertions_unchanged=True,fixture_directory_relocated=True,positive=namespace['positive'],refusals=namespace['rejected'],refusal_count=26,elapsed_seconds=time.monotonic()-start,platform=platform.system(),Python=sys.version,resource_snapshots_are_synthetic=True,actual_cgroup_qualification=False,actual_pipe_test_processes=0,formal_test_main_executed=False,HIA_or_native_executed=False)
 result=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 with(root/'ACTUAL_ORIGINAL26_RESOURCE_REFUSALS.json').open('xb')as f:f.write(result)
 need((root/'ACTUAL_ORIGINAL26_RESOURCE_REFUSALS.json').read_bytes()==result,'whole create-only result')
 sys.stdout.buffer.write(result);sys.stdout.buffer.flush()
if __name__=='__main__':main()
