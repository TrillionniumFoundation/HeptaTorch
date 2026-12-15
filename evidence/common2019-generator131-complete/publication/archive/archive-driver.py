import hashlib,json,pathlib,subprocess,sys
files=json.loads(sys.stdin.read())
base=pathlib.Path('/home/qian-qi/heptatorch-1b03-generator131-complete-publication-v1')
assert base.is_dir()
for name,body in files.items():
 p=base/'authority'/name;p.parent.mkdir(parents=True,exist_ok=True);assert not p.exists();p.write_text(body);p.chmod(0o644)
def pin(p):
 raw=p.read_bytes();return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
run=pathlib.Path('/home/qian-qi/heptatorch-1b03-generator131-current2019-run-v2')
report=json.loads((run/'report.json').read_bytes());raw=json.loads((run/'native-original131/report.json').read_bytes());pure=json.loads((run/'pure-readback.json').read_bytes())
assert report['status']=='PASS_COMMON2019_ORIGINAL_GENERATOR131' and report['native_qualified'] and not report['independent_CI_qualified']
assert report['source_before']==report['source_after'] and report['counts']['cases']==131 and report['counts']['persistent_children']==37 and report['counts']['persistent_frames']==4035
assert raw['status']=='PASS_CURRENT2019_GENERATOR131' and raw['cases']==131 and raw['all_inputs_unchanged']
assert pure['status']=='PASS_COMPLETE_ORIGINAL131_PURE_READBACK' and pure['counts']==report['counts'] and pure['all_original_case_and_Owner_predicates_preserved']
assert report['private_custody']['full_before_after_equal'] and report['tensor_domain_observations']==13
summary=dict(schema='heptatorch.common2019.generator131.actual-complete-summary.v1',status=report['status'],source_sha256=report['source_sha256'],native_sha256=report['native_sha256'],counts=report['counts'],original_case_groups=report['original_case_groups'],tensor_domain_observations=13,native_qualified=True,independent_CI_qualified=False,private_custody=report['private_custody'],whole_native_report=pin(run/'native-original131/report.json'),whole_outer_report=pin(run/'report.json'),whole_pure_report=pin(run/'pure-readback.json'),immutable_source_files=len(report['source_before']['files']),actual_native_tool_and_probe_processes=report['counts']['entry_tool_and_probe_processes'],all_original_case_and_Owner_predicates_preserved=True,prior_outer_failure_requalified=False,full_pytorch_rewrite_complete=False)
(base/'authority/qualification-summary.json').write_text(json.dumps(summary,sort_keys=True,indent=2)+'\n')
commands=[('plan',[str(base/'source/prepare_plan.py')]),('archive',[str(base/'source/pack.py'),'--plan',str(base/'plan.json'),'--output',str(base/'archive')])]
for label,tail in commands:
 script=pathlib.Path(tail[0]);expected={'plan':'b07e4151bcb8ae2c7a569e4632e9e36e0aa1da874986a92f48da27d4f3cae02a','archive':'683956073005674343d438c3657ca078cd62f41c3257ddc9707974c8c188201e'}[label]
 assert pin(script)['sha256']==expected
 p=subprocess.run(['/usr/bin/python3.12','-I','-S','-B']+tail,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=14400)
 (base/(label+'.stdout')).write_bytes(p.stdout);(base/(label+'.stderr')).write_bytes(p.stderr)
 (base/(label+'-process.json')).write_text(json.dumps(dict(argv=['/usr/bin/python3.12','-I','-S','-B']+tail,exit_code=p.returncode,stdout=pin(base/(label+'.stdout')),stderr=pin(base/(label+'.stderr')),stdout_EOF=True,stderr_EOF=True),sort_keys=True,indent=2)+'\n')
 assert p.returncode==0 and p.stderr==b'',(label,p.returncode,p.stderr.decode(errors='replace'))
 print(p.stdout.decode(),end='',flush=True)
print(json.dumps(summary,sort_keys=True),flush=True)
