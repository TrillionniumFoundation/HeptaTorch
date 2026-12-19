#!/usr/bin/env python3
"""Validate the original84 successor source; never run the candidate runtime."""
from pathlib import Path
import argparse,ast,hashlib,importlib.util,json,subprocess,sys
def module(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for name in('package','source-root','parent-root','joint-package','incoming-package','output'):p.add_argument('--'+name,type=Path,required=True)
 a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False);R=module(a.package/'run.py','incoming3838_original84_draft_source');R.source();B=module(a.package/'source_binding.py','incoming3838_whole_bound_projection_source')
 q=a.joint_package;c=a.incoming_package
 paths=dict(metadata_before=c/'before-metadata.hepta',metadata_after=c/'metadata.hepta',incoming_added=c/'incoming.hepta',incoming_original=c/'before-incoming.hepta',reshape_before=q/'reshape/before-to_command.hepta',reshape_after=q/'reshape/to_command.hepta',fill_before=q/'fill/before-admit.hepta',fill_after=q/'fill/admit.hepta')
 parts={k:path.read_bytes()for k,path in paths.items()};current=(a.source_root/'joint3838/aggregate.hepta').read_bytes();previous=(a.source_root/'joint3837/aggregate.hepta').read_bytes();parent=(a.parent_root/'source/aggregate.hepta').read_bytes();historical=(a.parent_root/'source/metadata3815/aggregate.hepta').read_bytes();proof=B.verify_projection(current,previous,parent,historical,parts)
 controls=[]
 mutations=[('alter_current',(current+b'\n',previous,parent,historical,parts)),('remove_incoming',(current[:-len(parts['incoming_added'])],previous,parent,historical,parts)),('alter_previous',(current,previous+b'\n',parent,historical,parts)),('alter_parent',(current,previous,parent+b'\n',historical,parts)),('alter_historical',(current,previous,parent,historical+b'\n',parts)),('missing_component',(current,previous,parent,historical,{k:v for k,v in parts.items()if k!='incoming_original'})),('changed_counter',(current,previous,parent,historical,{**parts,'incoming_added':parts['incoming_original']})),('changed_metadata',(current,previous,parent,historical,{**parts,'metadata_after':parts['metadata_before']}))]
 for name,values in mutations:
  try:B.verify_projection(*values)
  except ValueError as e:controls.append(dict(name=name,rejected=True,error=str(e)))
  else:raise ValueError('accepted source mutation '+name)
 for path in a.package.glob('*.py'):ast.parse(path.read_bytes())
 help_argv=[sys.executable,'-I','-S','-B',str(a.package/'run.py'),'--help'];help_result=subprocess.run(help_argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30);need(help_result.returncode==0 and not help_result.stderr,'real complete CLI help')
 argv=[sys.executable,'-I','-S','-B',str(a.package/'run.py'),'--source-root',str(a.source_root),'--source-package',str(c),'--build-root',str(a.output/'unused-native'),'--basis',str(a.parent_root/'inputs/build-basis'),'--admission-package',str(a.output/'pending-admission'),'--source-only','--output',str(a.output/'pending-refusal')]
 refused=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30);need(refused.returncode!=0 and b'complete actual3838 admission binding is required'in refused.stderr,'actual pending binding rejects before any native path')
 for name,process in [('help',help_result),('pending-refusal',refused)]:
  for stream in('stdout','stderr'):(a.output/(name+'.'+stream)).write_bytes(getattr(process,stream))
 report=dict(status='PASS_WHOLE_OBSERVER_SOURCE_INVERSES_AND_SOURCE_PROJECTIONS_ONLY',files=len(list(a.package.iterdir())),source_report=proof,whole_projection_negative_controls=controls,real_help=dict(argv=help_argv,exit_code=help_result.returncode,stdout=pin(help_result.stdout),stderr=pin(help_result.stderr),timeout_seconds=30),actual_pending_binding_refusal=dict(argv=argv,exit_code=refused.returncode,stdout=pin(refused.stdout),stderr=pin(refused.stderr),timeout_seconds=30),cases=84,expected_snapshots=504,expected_fields=7056,successful_backward_required=72,real_Saved_errors_required=12,complete_J_pending=True,native_executed=False,Torch_executed=False,numerical_qualification_granted=False)
 (a.output/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps({k:report[k]for k in('status','files','cases','expected_snapshots','expected_fields','successful_backward_required','real_Saved_errors_required','complete_J_pending','native_executed')},sort_keys=True))
if __name__=='__main__':main()
