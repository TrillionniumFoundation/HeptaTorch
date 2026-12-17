import ast,hashlib,importlib.util,inspect,json,sys
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,'actual native supervisor -I -S -B')
q=json.load(sys.stdin);r=Path('/data/heptatorch-native-combined3033-halfmatmul192-v1')
need(set(q['files'])==set(json.loads(q['files']['source-manifest.json'])['files'])|{'source-manifest.json'},'whole source population')
for n,t in q['files'].items():
 need('/' not in n and pin(t.encode())==q['pins'][n],'entire source input')
 if n.endswith('.py'):ast.parse(t,filename=n);compile(t,n,'exec')
need(pin(q['files']['source-manifest.json'].encode())['sha256']==q['manifest'],'complete source manifest')
proof=json.loads(q['files']['driver-inverse.json']);body=q['files']['basis-clone108-driver.py']
need(pin(body.encode())=={k:proof['basis'][k] for k in ('bytes','sha256')} and pin(q['files']['driver.py'].encode())=={k:proof['derived'][k] for k in ('bytes','sha256')},'whole unchanged clone comparator basis and explicit matmul successor')
for e in proof['edits']:
 need(body.count(e['before'])==e['count'],'whole native driver forward count');body=body.replace(e['before'],e['after'])
need(body==q['files']['driver.py'],'whole native driver forward')
for e in reversed(proof['edits']):
 need(body.count(e['after'])==e['count'],'whole native driver reverse count');body=body.replace(e['after'],e['before'])
need(body==q['files']['basis-clone108-driver.py'],'entire original108 strict driver recovered')
cold=Path('/data/heptatorch-root-typed3033-cold-v1/paired')
cb=(cold.parent/'summary.json').read_bytes()
need(pin(cb)==dict(bytes=11163,sha256='c1d28dffeba6735e32d43ae272e4fdf78f38c04e84519b039ad3ebdfe9a3a7b7'),'whole actual3033 paired authority')
co=json.loads(cb);cr=co['receipt']
need(co['status']=='PASS_CURRENT3033_TWO_COLD_BUILDS' and cr['exit_code']==0 and cr['stdout_EOF'] and cr['stderr_EOF'] and cr['stderr_bytes']==0 and not cr['forced_cleanup'] and not cr['cleanup_errors'],'complete actual3033 cold terminal')
need(co['units']==57 and co['products']==178 and co['source']==dict(bytes=9933377,sha256='4d8699975dbb49f11f90109bdba7b9e36b031b49e179dad7809e2dfab36113e7') and co['native_sha256']=='bfcbbd35a2c7c6a399b0557d6475035dbc236ab260af74ae1a65749e49810143','entire independent3033 image scope')
pair_raw=(cold/'report.json').read_bytes()
need(pin(pair_raw)==co['report']==dict(bytes=90301,sha256='0dc1c3bfb1b6545c51ae0b07f3f75d4141c1eb5a90c0eabb840cfb2380ee355e'),'whole actual3033 paired report')
cp=json.loads(pair_raw)
need(cp['schema']=='heptatorch.typed-training3033.paired-build.v1' and cp['status']=='PASS_TYPED_MATMUL3033_PAIRED_COLD_BUILD_ONLY' and cp['functions']==3033 and cp['source']==co['source'] and cp['native_sha256']==co['native_sha256'] and cp['complete_parent_inverse'] and cp['complete_products_identical'] and cp['all_inputs_unchanged'] and not cp['runtime_qualified'] and not cp['parent_runtime_qualification_transferred'],'whole3033 cold source and exact products; no numerical qualification transfer')
need(cp['paired_artifacts']==178 and set(cp['builds'])=={'native-first','native-second'} and cp['builds']['native-first']['artifacts']==cp['builds']['native-second']['artifacts'],'both independent178 product identity populations')
need(set(cp['child_reports'])=={'compose','partition','native-first','native-second'} and len(cp['processes'])==4 and all(p['exit_code']==0 and p['stdout_EOF'] and p['stderr_EOF'] and not p['timed_out'] for p in cp['processes']),'all four original cold children')
child_raw={}
for name,binding in cp['child_reports'].items():
 path=Path(binding['path'])
 need(path.is_relative_to(cold) and pin(path.read_bytes())=={k:binding[k] for k in ('bytes','sha256')},'whole actual source admission partition and both build reports')
 child_raw[name]=path.read_bytes()
for side in ('native-first','native-second'):
 build=cp['builds'][side]
 need(build['path']==str(cold/side) and build['units']==57 and len(build['artifacts'])==178 and build['native_sha256']==co['native_sha256'],'one exact complete independent57unit cold')
 need(pin((cold/side/'runtime.hepta').read_bytes())==co['source'] and pin((cold/side/'heptatorch').read_bytes())==dict(bytes=11415552,sha256=co['native_sha256']),'both whole actual3033 sources and images')
r.mkdir(parents=True,exist_ok=False);s=r/'source';s.mkdir()
(r/'request.json').write_text(json.dumps(q,sort_keys=True,indent=2)+'\n')
for n,t in q['files'].items():(s/n).write_bytes(t.encode());(s/n).chmod(0o644)
authority=r/'complete-cold-authority';authority.mkdir();(authority/'summary.json').write_bytes(cb);(authority/'paired-report.json').write_bytes(pair_raw)
for name,raw in child_raw.items():(authority/(name+'.json')).write_bytes(raw)
spec=importlib.util.spec_from_file_location('half192_original9586',s/'process.py');p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
need(pin((s/'process.py').read_bytes())['sha256']=='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523','complete unchanged supervisor')
command=[sys.executable,'-I','-S','-B',str(s/'driver.py'),'--build','/data/heptatorch-root-typed3033-cold-v1/paired/native-first','--source','4d8699975dbb49f11f90109bdba7b9e36b031b49e179dad7809e2dfab36113e7','--native','bfcbbd35a2c7c6a399b0557d6475035dbc236ab260af74ae1a65749e49810143','--functions','3033','--reference','/data/heptatorch-halfmatmul192-fixed215-reference-v1','--source-manifest-sha256',q['manifest'],'--output',str(r/'native192')]
out=r/'native-process';out.mkdir();inspect.signature(p.execute).bind(command,out,3600,cwd=r)
receipt=p.execute(command,out,3600,cwd=r)
raw=(r/'native192/report.json').read_bytes();report=json.loads(raw)
need(receipt.get('exit_code') in (0,1) and receipt.get('stdout_EOF') and receipt.get('stderr_EOF') and not receipt.get('stderr_bytes') and not receipt.get('forced_cleanup') and not receipt.get('cleanup_errors'),'complete actual192 child')
need(report['cases']==192 and len(report['rows'])==192 and report['actual_native_children']==192,'all actual192 cases completed')
need((receipt['exit_code']==0)==(report['failed']==[]),'actual exit and strict case outcomes agree')
summary={k:report[k] for k in ('status','cases','failed','differences_by_field','frames','owners','source','native','build')}
result=dict(status='PASS_HALFMATMUL3033_NORMAL192_COMPLETE' if receipt['exit_code']==0 else 'FAIL_HALFMATMUL3033_NORMAL192_COMPLETE',receipt=receipt,summary=summary,complete_report=pin(raw))
(r/'outcome.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result),flush=True)
raise SystemExit(receipt['exit_code'])
