import base64,hashlib,importlib.util,json,lzma,pathlib,resource,sys,time
r=pathlib.Path('/data/heptatorch-rng-generator-write-separation-c10d-v1')
r.mkdir(parents=True,exist_ok=False)
p=json.load(sys.stdin)
def identity(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def write(name,b):
 f=r/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b);return identity(b)
written={}
for name,key in [('check.py','checker_base64'),('inputs/owner672_general.py','observer_base64'),('inputs/census.json','census_base64')]:
 written[name]=write(name,base64.b64decode(p[key],validate=True))
write('observed-local-v4.json',(json.dumps(p['local_observation'],sort_keys=True,indent=2)+'\n').encode())
originals={'actual':pathlib.Path('/data/heptatorch-view2831-c10d/cold-desktop-v1/aggregate.hepta'),'support':pathlib.Path('/data/heptatorch-view2831-c10d/cold-desktop-v1/native/rng03.hepta'),'owners':pathlib.Path('/data/heptatorch-view2831-c10d/cold-desktop-v1/native/owners.hepta'),'canonical_xz':pathlib.Path('/data/heptatorch-full35-source-c10d-v1/canonical800.hepta.xz')}
before={k:identity(v.read_bytes()) for k,v in originals.items()}
raw={k:v.read_bytes() for k,v in originals.items() if k!='canonical_xz'}
d=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);raw['canonical']=d.decompress(originals['canonical_xz'].read_bytes())
assert d.eof and not d.unused_data
raw['observer']=(r/'inputs/owner672_general.py').read_bytes()
raw['census']=(r/'inputs/census.json').read_bytes()
for k in ['actual','support','owners','canonical']:written['inputs/'+k+'.hepta']=write('inputs/'+k+'.hepta',raw[k])
spec=importlib.util.spec_from_file_location('rng_source_proof',r/'check.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
sf,_,_=m.parse(raw['support'])
for name,fn in sf.items():write('inputs/support-parts/'+name+'.hepta',fn.raw)
write('preparation.json',(json.dumps({'schema':'heptatorch.rng-generator.recovery-preparation.v1','copied_files':written,'original_inputs_before':before,'canonical_xz_full_eof':True,'original_local_report_not_recreated':True},sort_keys=True,indent=2)+'\n').encode())
started=time.monotonic()
report=m.prove(raw,r/'inputs/support-parts')
report['producer']=identity((r/'check.py').read_bytes())
report['remote_job_started']=True
report['execution_context']='Independent source-only Python analysis on desktop; no HIA/native/Torch execution'
report['original_local_report_recreated']=False
report['old_checker_recovered_git_blob']='be17c785c544f5c0309663b5d8a654e5d74c40ba'
report['source_delta']='Only WRITES set widened from store/copy_range/nonexistent fill to store/copy_range/fill_range/move_within; six bodies and support writer role proof unchanged'
after={k:identity(v.read_bytes()) for k,v in originals.items()}
assert before==after
report['original_inputs_before_after_equal']=True
report['wall_seconds']=time.monotonic()-started
report['max_rss_kib']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
ident=write('actual-source-v1/report.json',(json.dumps(report,sort_keys=True,indent=2)+'\n').encode())
write('actual-source-v1/summary.json',(json.dumps({'status':report['status'],'canonical_closure':report['canonical']['entry_closure_functions'],'actual_closure':report['actual']['entry_closure_functions'],'complete_report':ident,'producer':report['producer'],'source_only':True,'native_executed':False,'inputs_before_after_equal':True,'wall_seconds':report['wall_seconds'],'max_rss_kib':report['max_rss_kib']},sort_keys=True,indent=2)+'\n').encode())
print(json.dumps({'status':report['status'],'canonical_closure':report['canonical']['entry_closure_functions'],'actual_closure':report['actual']['entry_closure_functions'],'complete_report':ident,'producer':report['producer'],'max_rss_kib':report['max_rss_kib'],'native_executed':False},sort_keys=True),flush=True)
