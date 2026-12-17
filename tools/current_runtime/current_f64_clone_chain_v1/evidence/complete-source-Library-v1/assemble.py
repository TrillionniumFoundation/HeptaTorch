import gzip,hashlib,json,zlib
from pathlib import Path
R=Path(__file__).resolve().parent
pins={'source-admission':(341535,'17db2f73e7d8df1d30e640a24b04a4cc47063560551ddf059db8ff3e22118546',2483586,'153e25c5c0fed1a56591a97ef831dae5aebc86ddc79d7ed1b8bc3e163787bdc7'),'whole-comparison':(60562,'db133d6d654a83294c651433d30654d917d294e2870a95d86c641a8c734d9bb0',360847,'84103d2c2960f5a567cabaa13e806abb766979015a97205a5eee22bf2126675c')}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
rows=[]
for name,(n,h,rn,rh) in pins.items():
 a=sorted((R/'ranges').glob(name+'-*.ack.json'));parts=[];offset=0;version=None
 for p in a:
  j=json.loads(p.read_bytes());b=Path(j['path']).read_bytes()
  if j['offset']!=offset or pin(b)!=dict(bytes=j['bytes'],sha256=j['sha256']):raise ValueError('whole contiguous actual ranges')
  if version is None:version=j['remote_version']
  if j['remote_version']!=version or j['remote_size']!=n:raise ValueError('fixed whole file version and size')
  parts.append(b);offset=j['next_offset']
 if not a or not j['eof'] or offset!=n:raise ValueError('complete actual EOF')
 b=b''.join(parts)
 if pin(b)!=dict(bytes=n,sha256=h):raise ValueError('whole original gzip SHA')
 z=zlib.decompressobj(31);raw=z.decompress(b)+z.flush()
 if not z.eof or z.unused_data or z.unconsumed_tail or pin(raw)!=dict(bytes=rn,sha256=rh):raise ValueError('whole gzip CRC/EOF/raw SHA')
 full=json.loads(raw)
 if name=='source-admission':
  if full['status']!='PASS_COMPLETE_SOURCE_INVERSE' or full['source']!=dict(bytes=10291637,sha256='7c14a4703005a6500274744403f32a5b0a1ce976d3c7f9c92f2324477d842e6c') or full['functions']!=3143 or not full['all_complete_inputs_unchanged']:raise ValueError('whole actual source report')
  if len(full['corruption_controls'])!=5 or any(x['status']!='PASS_EXPECTED_REJECTION' for x in full['corruption_controls']):raise ValueError('all actual five corruptions')
  if len(full['complete_source_proof']['new_readonly_closures'])!=5 or len(full['complete_source_proof']['all_original_readonly_closures'])!=20:raise ValueError('all old and new read-only closures')
 nameprefix='HeptaTorch_Clone3143_Complete_Source_Admission' if name=='source-admission' else 'HeptaTorch_Clone3061_3125_Complete_Comparison'
 out=R/(nameprefix+'.json.gz')
 with out.open('xb') as f:f.write(b)
 with (R/(nameprefix+'.json')).open('xb') as f:f.write(raw)
 if out.read_bytes()!=b:raise ValueError('complete local original bytes')
 rows.append(dict(name=name,original_gzip=pin(b),complete_raw=pin(raw),path=str(out),remote_version=version,ranges=len(a),complete_CRC_EOF_SHA=True))
report=dict(schema='heptatorch.clone3143.complete-source-proof-remote-readback.v1',status='PASS',files=rows,no_native_or_Torch=True,Library_saved=False)
(R/'complete-original-readback.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps(report,sort_keys=True),flush=True)
