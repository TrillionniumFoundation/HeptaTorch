"""Original diagonal CI report chain, explicitly not a135-body replay."""
from audit_archive import *
import re
def diagonal_reports(root,m):
 prefix='runner-temp/diagonal60005-source-cold/';r=doc(body(root,m,prefix+'report.json'))
 sr=body(root,m,prefix+'task/source-execution-v2/report.json',r['new_SOURCE_report']['pin']);cr=body(root,m,prefix+'task/own-cold-v2/report.json',r['own_cold_report']['pin']);s=doc(sr);c=doc(cr)
 need(r['status']=='PASS_DIAGONAL_CI_SOURCE_AND_OWN_COLD'and c['status']=='PASS_OWN_DIAGONAL60005_COLD_ONLY'and s['status']=='PASS_NEW_SOURCE_ONLY','three actual original diagonal statuses')
 need(s['functions']==c['source_functions']==2379 and s['units']==c['source_units']==r['cold_units']==43 and s['planned_tools']==c['tool_processes']==r['tool_processes']==44 and s['planned_artifacts']==c['complete_artifacts']==r['complete_artifacts']==135,'actual2379/43/44/135 relationship')
 need(s['candidate']==c['source']and c['actual_SOURCE']==fact(sr)and r['native']['pin']==c['native'],'actual new source/report/native identity')
 need(s['candidate']==dict(bytes=7403374,git_blob_sha1='23b79aa21208882ad4c31f6707b385f0969a31a4',sha256='1200a71398286aad743ab10b0c73f5d845669a1ccb7f92c9c317c5d06ac3d62f'),'exact successor2379')
 need(c['native']==dict(bytes=9023488,git_blob_sha1='fecc80b92a4bb0de7692f5a4d581def3084397b9',sha256='5358740accc60463131bb624da41ea75785551cf2e3547aa47bb452585586e81'),'actual new diagonal ELF pin')
 need(r['inputs_before']==r['inputs_after']and r['materialized_before']==r['materialized_after']and r['all_inputs_unchanged']is True and c['all_inputs_unchanged']is True and s['all_inputs_unchanged']is True,'all original inputs stable across stages')
 need(s['complete_parent_inverse']is True and s['unchanged_noncommand_parent_bodies']==2363 and s['blocks']==25247 and s['instructions']==102837 and s['finite_recipes']==132,'actual SOURCE outcomes')
 for k in('historical_SOURCE_report_reused','old_native_process_replayed','result_executable_executed','runtime_qualified','Torch_executed'):need(r[k]is False,'original CI boundary '+k)
 for k in('prior_local2379_source_inherited','qualification_transferred','result_executable_executed','runtime_qualified','torch_executed'):need(c[k]is False,'original cold boundary '+k)
 binding=c['actual_artifact_binding'];a=binding['artifacts']
 need(binding['functions']==2379 and binding['units']==43 and len(a)==135 and binding['native_sha256']==c['native']['sha256']and binding['source_sha256']==c['source']['sha256']and binding['manifest']['sha256']==s['partition']['manifest_sha256'],'reported135 complete identity map')
 units={PurePosixPath(k).stem for k in s['outputs']if k.startswith('partition/units/')and k.endswith('.hepta')}
 need(units=={'diagonal_backward60005_successor_v2_%02d'%i for i in range(41)}|{'owners','rng03'},'actual43 SOURCE units are41 core plus2 unchanged support units')
 need(set(a)=={u+ext for u in units for ext in('.hepta','.o','.stderr')}|{'runtime.hepta','heptatorch','link.request.bin','link.stderr','toolchain/stack-module-compiler','toolchain/stack-linker-session'},'exact full135 reported artifact set')
 for u in units:need(a[u+'.hepta']=={k:s['outputs']['partition/units/'+u+'.hepta'][k]for k in('bytes','sha256')},'reported cold source equals complete original SOURCE unit pin')
 need(all(set(v)=={'bytes','sha256'}and type(v['bytes'])is int and v['bytes']>=0 and re.fullmatch('[0-9a-f]{64}',v['sha256'])for v in a.values()),'all135 full byte/hash identities')
 for p in c['processes']:
  x=p['receipt'];need(x['started']is True and x['exit_code']==0 and x['stdout_EOF']is True and x['stderr_EOF']is True and not any(x.get(k)for k in('timed_out','forced_cleanup','execution_error','cleanup_errors','running_descendants_after_cleanup')),'original embedded builder terminal')
 need([p['name']for p in c['processes']]==['partition','native'],'two complete original embedded builder receipts')
 own=doc(body(root,m,prefix+'processes/own-cold/runner.json'))
 need(own['argv'][own['argv'].index('--source-report-sha256')+1]==fact(sr)['sha256']and own['argv'][own['argv'].index('--cold-source-lock-sha256')+1]=='f1bf614e7259e717860283291dd0bd7f237af318d84252f62570359540cd6f25','actual cold request binds new SOURCE/reviewed lock')
 return dict(status='PASS_ORIGINAL_DIAGONAL_SOURCE_COLD_REPORT_CHAIN',source_report=fact(sr),cold_report=fact(cr),controller_report=fact(body(root,m,prefix+'report.json')),source=c['source'],native=c['native'],functions=2379,blocks=25247,instructions=102837,units=43,tools=44,reported_artifacts=135,artifact_identity_map=a,cross_host_bytes_identical_reported=r['cross_host_native_bytes_identical'],artifact135_bodies_in_this_compact=False,artifact_reader_locally_reexecuted=False,build44_tool_body_receipts_in_this_compact=False,result_executable_executed=False,boundary='Original SOURCE/cold/controller reports and outer process streams are transported;135 binaries and44 tool streams are not. Earlier desktop135 is a separate execution identity.')
