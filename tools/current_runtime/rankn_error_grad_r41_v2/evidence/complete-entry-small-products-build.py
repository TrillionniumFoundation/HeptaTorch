#!/usr/bin/env python3
from pathlib import Path
import gzip,hashlib,io,json,os,tarfile
R=Path(__file__).resolve().parent.parent
D=R/'build/full-v25-error-grad-r2-public'
B=R/'build'
def enc(v):return (json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def parsed(v):return v.get('structuredContent')or json.loads(next(x['text']for x in v['content']if x['type']=='text'))
def put(p,b):
 with p.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
capsule=(B/'full-v25r2-public-process-capsule.json').read_bytes()
assert pin(capsule)=={"bytes":47829,"sha256":"c00f045fdbce4119d61a7bb6c91b546216374760abcd8184147d6df0a406aa59"}
c=json.loads(capsule);t=parsed(c['terminal_response']);assert t['state']=='succeeded'and t['exit_code']==0 and all(t[k]for k in['output_complete','output_durable','terminal_publication_confirmed'])
o=B/'full-v25r2-public-process';o.mkdir()
put(o/'request.json',enc(c['request']))
put(o/'start.json',enc(parsed(c['start_response'])))
put(o/'terminal.json',enc(t))
streams={}
for name in ['stdout','stderr']:
 b=bytes.fromhex(c[name+'_hex']);assert len(b)==c[name+'_bytes']==t['log_bytes'][name]['seen']==t['log_bytes'][name]['stored']
 assert c[name+'_read_through_eof']and not t['log_truncated'][name]and t['log_synced'][name]
 put(o/(name+'.bin'),b);streams[name]={**pin(b),'complete_tool_ranges_through_eof':True,'terminal_bytes_match':True}
put(o/'streams.json',enc(streams));put(o/'postchecks.json',enc(c['postchecks']))
for group in c['postchecks'].values():
 s=parsed(group['status']);assert s['state']=='succeeded'and s['exit_code']==0 and s['output_complete']and s['output_durable']and s['terminal_publication_confirmed']
d=json.loads((D/'report.json').read_bytes());assert d['status']=='PASS'and len(d['phases'])==39
assert pin((R/'Makefile').read_bytes())=={'bytes':118146,'sha256':'4fd01a34fe3fc50097af46ae7b1212a38dd9111df667ba2507fcd9e090edff21'}
paths={R/'Makefile',D/'report.json',D/'request.json',D/'legacy2130/report.json',B/'full-v25r2-public-process-capsule.json',B/'full-v25r2-public-postcheck.json',B/'full-v25r2-public-legacy-postcheck.json',Path(__file__).resolve()}
paths.update(B/n for n in ['full-v25r2-public-postcheck.py','full-v25r2-public-legacy-postcheck.py','v25r2-public-postcheck-derivation.json'])
paths.update(p for p in o.iterdir()if p.is_file())
paths.update(p for p in (D/'phases').rglob('*')if p.is_file())
for record in list(d['native_apply_chain'].values())+list(d['source_reverse46_by_stage'].values()):paths.add(Path(record['path']))
for key in ['original32_multiview8','complex184','tracked_leaf_seed6','tracked_view_seed6','leaf_selfmul16','original_leaf_selfmul_report','computed_seed6','error_gradient16','original_error_gradient16_report','seed_axes14','seed_domain_transition','original_seed6_report','launcher_controls']:
 paths.add(Path(d[key]['path']))
for name in ['regression16','reduction6','self-mul16']:paths.add(D/name/'report.json')
for name in ['build.json','manifest.json']:paths.add(D/'native'/name)
paths.update((D/'native').glob('*.stderr'))
rows=[];original={}
for p in sorted(paths):
 assert p.is_relative_to(R)and p.is_file()and not p.is_symlink()and p.stat().st_nlink==1
 n=str(p.relative_to(R));b=p.read_bytes();rows.append({'path':n,**pin(b)});original[n]=p
meta={'schema':'heptatorch.v25r2-public-summary-transfer.v1','scope':'Complete full public report, accepted population summaries, original Make, build metadata, all 39 outer process records and terminal/tool receipts; fresh raw per-case traces remain in original output','files':rows,'fresh_case_raw_included':False,'original_output_deleted':False}
index=enc(meta);expected={x['path']:x for x in rows};expected['TRANSFER_INDEX.json']={'bytes':len(index),'sha256':hashlib.sha256(index).hexdigest()}
a=B/'full-v25r2-public-summary-transfer.tar.gz';assert not a.exists()
with tarfile.open(a,'w:gz',compresslevel=6,format=tarfile.PAX_FORMAT)as archive:
 for n in sorted(expected):
  b=index if n=='TRANSFER_INDEX.json'else original[n].read_bytes();assert pin(b)=={k:expected[n][k]for k in['bytes','sha256']}
  info=tarfile.TarInfo(n);info.size=len(b);info.mtime=0;info.mode=0o600;archive.addfile(info,io.BytesIO(b))
seen=set()
with tarfile.open(a,'r:gz')as archive:
 for info in archive:
  assert info.isfile()and info.name in expected and info.name not in seen;seen.add(info.name);b=archive.extractfile(info).read();assert pin(b)=={k:expected[info.name][k]for k in['bytes','sha256']}
  assert b==(index if info.name=='TRANSFER_INDEX.json'else original[info.name].read_bytes())
assert seen==set(expected)
result={'status':'PASS_V25R2_FULL_PUBLIC_SUMMARY_TRANSFER_READBACK','archive':str(a),**pin(a.read_bytes()),'members':len(seen),'full_report':pin((D/'report.json').read_bytes()),'full_run_elapsed_seconds':d.get('elapsed_seconds'),'make':pin((R/'Makefile').read_bytes()),'streams':streams,'terminal':pin((o/'terminal.json').read_bytes()),'postchecks':{p.name:pin(p.read_bytes())for p in [B/'full-v25r2-public-postcheck.json',B/'full-v25r2-public-legacy-postcheck.json']},'all_member_bytes_match_original':True,'fresh_case_raw_included':False}
put(B/'full-v25r2-public-summary-transfer-receipt.json',enc(result))
print(json.dumps(result,sort_keys=True),flush=True)
