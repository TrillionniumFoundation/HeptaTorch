import ast,hashlib,json,pathlib
ROOT=pathlib.Path(__file__).resolve().parent
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def body(raw,name):
 text=raw.decode();tree=ast.parse(text);nodes=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name==name]
 assert len(nodes)==1;lines=raw.splitlines(keepends=True);n=nodes[0];return b''.join(lines[n.lineno-1:n.end_lineno])
factory=(ROOT/'BIND_GENUINE_REFERENCE_ENVIRONMENT.py').read_bytes();runner=(ROOT/'RUN_BIND_REFERENCES.py').read_bytes()
original=(ROOT/'ENVIRONMENT_CONTROLLER.py').read_bytes();helpers=json.loads((ROOT/'REUSED_COMPLETE_HELPERS.json').read_bytes())
assert helpers['source_controller']==pin(original)
for row in helpers['functions']:
 before=body(original,row['name']);after=body(factory,row['name']);assert before==after==row['whole_utf8'].encode();assert pin(before)=={k:row[k] for k in ('bytes','sha256')}
inverse=json.loads((ROOT/'FACTORY_DATA_PROJECTION_REFACTOR_INVERSE.json').read_bytes())
before=inverse['before']['whole_utf8'].encode();assert before==(ROOT/'PREVIOUS_BINDING_FACTORY.py').read_bytes();assert pin(before)=={k:inverse['before'][k] for k in ('bytes','sha256')}
current=before
for step in inverse['steps']:
 assert pin(current)==step['before'];at=step['offset'];old=step['old'].encode();new=step['new'].encode();assert current[at:at+len(old)]==old
 current=current[:at]+new+current[at+len(old):];assert pin(current)==step['after']
assert current==factory==inverse['after']['whole_utf8'].encode()
for step in reversed(inverse['steps']):
 at=step['offset'];new=step['new'].encode();old=step['old'].encode();assert current[at:at+len(new)]==new
 current=current[:at]+old+current[at+len(new):];assert pin(current)==step['before']
assert current==before
q=json.loads((ROOT/'RUNNER_REQUEST.ready.json').read_bytes());launch=json.loads((ROOT/'RUNNER_LAUNCH.ready.json').read_bytes())
assert q['factory']['whole_utf8'].encode()==factory and {k:q['factory'][k] for k in ('bytes','sha256')}==pin(factory)
assert q['request']==json.loads((ROOT/'BINDING_REQUEST.ready.json').read_bytes())
assert launch['stdin'].encode()==(ROOT/'RUNNER_REQUEST.ready.json').read_bytes();assert launch['args']==['-I','-S','-B','-c',runner.decode()]
assert launch['timeout_seconds']==65 and launch['memory_max_bytes']==2<<30 and launch['nice']==19 and launch['env']=={} and 'cpu_quota' not in launch
assert len(launch['stdin'].encode())<=262144
unbound=json.loads((ROOT/'BINDING_REQUEST.unbound.json').read_bytes());assert unbound['environment_report'] is None and unbound['environment_receipts'] is None
for name in ('start','status','streams'):
 item=q['request']['environment_receipts'][name];raw=(ROOT/('ENVIRONMENT_'+name.upper()+'.json')).read_bytes();assert item['whole_utf8'].encode()==raw and {k:item[k] for k in ('bytes','sha256')}==pin(raw)
ns={'__name__':'final_package_pure_factory'};exec(compile(factory,'frozen-factory','exec'),ns)
assert ns['K']==json.loads((ROOT/'BINDING_CONSTANTS.json').read_bytes());assert ns['FIXED']==json.loads((ROOT/'ENVIRONMENT_FIXED.json').read_bytes())
assert q['request']['environment_report']==ns['K']['actual_environment_report'];assert pin((ROOT/'ENVIRONMENT_ACTUAL_REPORT.json').read_bytes())=={k:q['request']['environment_report'][k] for k in ('bytes','sha256')}
assert ns['K']['comparison_files']==json.loads((ROOT/'COMPARISON_INSTALLATION.json').read_bytes())['files']
assert (ROOT/'expected/NATIVE_REQUEST.awaiting_references.json').read_bytes()==(ROOT/'NATIVE_REQUEST.unbound.json').read_bytes()
readme=(ROOT/'README.md').read_bytes();assert b'not actual factory output' in readme
parsed=[]
for p in sorted(ROOT.glob('*.py')):ast.parse(p.read_bytes());compile(p.read_bytes(),str(p),'exec');parsed.append(dict(name=p.name,**pin(p.read_bytes())))
report=dict(status='PASS_COMPLETE_LOCAL_FROZEN_BINDING_PACKAGE_ONLY',factory=pin(factory),runner=pin(runner),
            six_complete_original_helpers=len(helpers['functions']),whole_refactor_steps=len(inverse['steps']),all_steps_forward_reverse=True,
            all_Python_AST_compile=parsed,ready_stdin_bytes=len(launch['stdin'].encode()),actual_full_environment_derive=False,
            H_executed=False,Torch_executed=False,native_executed=False,reference_qualification=None,native_qualification=None)
with (ROOT/'FINAL_PACKAGE_CHECK_REPORT.json').open('xb') as f:f.write(enc(report))
names=sorted(str(p.relative_to(ROOT)) for p in ROOT.rglob('*') if p.is_file() and p.name not in ('PACKAGE_MANIFEST.json','DELIVERY_LEDGER.json'))
manifest=dict(schema='r54.smallint-classify.genuine-reference-binding.prepared-package.v1',files=[dict(name=n,path=str(ROOT/n),**pin((ROOT/n).read_bytes())) for n in names],reference_qualification=None,native_qualification=None)
with (ROOT/'PACKAGE_MANIFEST.json').open('xb') as f:f.write(enc(manifest))
print(json.dumps(dict(status=report['status'],files=len(names),bytes=sum(r['bytes'] for r in manifest['files']),factory=pin(factory),runner=pin(runner),report=pin(enc(report))),sort_keys=True))
