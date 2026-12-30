"""Verify every frozen fresh-environment byte and its complete derivation."""
import ast,hashlib,json
from pathlib import Path
P=Path('/dev/shm/heptatorch-d5c0a953b5f8-work/root/continuation-review/reference-environment-frozen')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k] for k in ('bytes','sha256')}
def need(v,m):
    if not v:raise AssertionError(m)
ledger_raw=Path(__file__).with_name('REFERENCE_ENVIRONMENT_FROZEN_LEDGER.json').read_bytes()
need(pin(ledger_raw)==dict(bytes=7161,sha256='589ba049e966d8cd93b4b7ec7131ab17cba082bef33a821fc0d5a004fd38ed85'),'whole frozen ledger')
ledger=json.loads(ledger_raw);files={}
for row in ledger['files']:
    name=row.get('path',row.get('name'));b=(P/name).read_bytes()
    need(pin(b)==ident(row),'frozen file '+name)
    need(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==row.get('git_blob',row.get('sha')),'Git blob '+name)
    files[name]=b
need(len(files)==19 and sum(map(len,files.values()))==530441,'all19 complete files')
source=files['FRESH_REFERENCE_ENVIRONMENT.py'];tree=ast.parse(source);compile(source,'FRESH_REFERENCE_ENVIRONMENT.py','exec')
change=json.loads(files['COMPLETE_CONTROLLER_INVERSE.json'])
before=change['original']['whole_utf8'].encode();after=change['after']['whole_utf8'].encode()
need(pin(before)==ident(change['original']) and pin(after)==ident(change['after']) and before==files['ORIGINAL_PREFIX_CONTROLLER.py'] and after==source,'entire original and new controllers')
need(len(change['steps'])==3 and len(change['preserved_original_helpers'])==7,'complete edit and helper populations')
b=before
for edit in change['steps']:
    old,new=edit['old'].encode(),edit['new'].encode();at=edit['offset']
    need(pin(b)==edit['before'] and b[at:at+len(old)]==old,'forward full input')
    b=b[:at]+new+b[at+len(old):];need(pin(b)==edit['after'],'forward full output')
need(b==after,'complete forward')
for edit in reversed(change['steps']):
    old,new=edit['old'].encode(),edit['new'].encode();at=edit['offset']
    need(pin(b)==edit['after'] and b[at:at+len(new)]==new,'reverse full input')
    b=b[:at]+old+b[at+len(new):];need(pin(b)==edit['before'],'reverse full output')
need(b==before,'complete inverse')
oldtree=ast.parse(before)
for h in change['preserved_original_helpers']:
    old=next(n for n in oldtree.body if isinstance(n,ast.FunctionDef) and n.name==h['name'])
    new=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==h['name'])
    a=ast.get_source_segment(before.decode(),old).encode();b=ast.get_source_segment(source.decode(),new).encode()
    need(a==b==h['whole_utf8'].encode() and pin(a)==ident(h),'whole unchanged helper '+h['name'])
launch=json.loads(files['LAUNCH.json']);q=json.loads(files['REQUEST.json']);fixed=json.loads(files['FIXED.json'])
need(launch['args']==['-I','-S','-B','-c',source.decode()] and launch['stdin'].encode()==files['REQUEST.json'],'entire launch source and input')
need(q['program'].encode()==source and q['controller']==pin(source) and q['fixed']==fixed,'whole request')
need(launch['host']=='ai395' and launch['executable']==fixed['source_python']['path'] and launch['timeout_seconds']==610 and launch['memory_max_bytes']==4294967296 and launch['nice']==19 and launch['env']=={} and 'cpu_quota_percent' not in launch,'explicit fresh preparation envelope')
need(fixed['limits']['cpu_seconds']==300 and fixed['limits']['alarm_seconds']==600 and fixed['limits']['pip_seconds']==180 and fixed['limits']['stdlib_smoke_seconds']==120,'original child budgets retained')
need(len(fixed['wheels'])==11 and len({r['name'] for r in fixed['wheels']})==11 and sum(r['bytes'] for r in fixed['wheels'])==236958070,'all11 whole archives')
need(fixed['expected_torch']['immutable_files']==12567 and fixed['expected_torch']['immutable_bytes']==751277549 and fixed['expected_torch']['wheel_members']==13337,'original complete Torch population')
need(all(r['url'].startswith('https://') and len(r['sha256'])==64 and r['bytes']>0 for r in fixed['wheels']),'all exact official HTTPS archive pins')
# Execute definitions only; no output creation, network, process or resource mutation.
prefix=source[:source.index(b'\nresource.setrlimit(resource.RLIMIT_CPU')]
ns={'__name__':'_root_environment_definitions'};exec(compile(prefix,'frozen-environment-definitions','exec'),ns)
need(ns['FIXED']==fixed,'exact executed fixed table')
declared=ns['verify_declared_wheels'](fixed['wheels'],json.loads(files['ORIGINAL_DOWNLOADS.json']),json.loads(files['ORIGINAL_ENVIRONMENT_REQUEST.json']))
need(pin(files['STDLIB_ONLY_SMOKE.py'])==ident(fixed['stdlib_smoke']),'whole original37 stdlib smoke')
need(pin(files['ACTUAL_COMPARISON_INSTALLATION.json'])==ident(fixed['comparison_installation']),'actual comparison input installation')
out=dict(schema='r54.smallint-classify.root-fresh-environment-package-review.v1',status='PASS_ALL19_FULL_FILES_ENTIRE3_EDIT_INVERSE_AND_ORIGINAL11_WHEELS',files=19,bytes=530441,controller=pin(source),launch=pin(files['LAUNCH.json']),original_controller=pin(before),whole_inverse_edits=3,unchanged_helpers=7,fixed_wheels=11,archive_bytes=236958070,expected_immutable_files=12567,expected_immutable_bytes=751277549,limits=fixed['limits'],H_executed=False,reference_qualification=None,native_qualification=None)
dest=Path(__file__).with_name('ROOT_REFERENCE_ENVIRONMENT_REVIEW.json');dest.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(status=out['status'],report=dict(path=str(dest),**pin(dest.read_bytes()))),sort_keys=True))
