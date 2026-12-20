"""Validate complete new reference observations without rerunning Torch."""
import argparse,base64,hashlib,io,json,lzma,pathlib,tarfile
def need(ok,why):
 if not ok:raise ValueError(why)
def ident(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def load(p):return json.loads(p.read_bytes())
def sdk(p):
 d=load(p)
 if 'value' in d:need(d['status']=='fulfilled','actual tool result');d=d['value']
 need(not d.get('isError'),'successful original SDK')
 return json.loads(next(x['text'] for x in d['content'] if x['type']=='text'))
def main():
 a=argparse.ArgumentParser();a.add_argument('--output',type=pathlib.Path,required=True);out=a.parse_args().output.absolute();root=pathlib.Path(__file__).resolve().parent;m=load(root/'publication-manifest.json')
 for r in m['files']:need(ident((root/r['path']).read_bytes())=={k:r[k] for k in ('bytes','sha256')},'whole publication file')
 idx=load(root/'archive-manifest.json');compressed=bytearray()
 for r in idx['parts']:
  enc=(root/r['path']).read_bytes();need(ident(enc)==r['encoded'],'whole encoded part');raw=base64.b64decode(enc,validate=True);need(r['offset']==len(compressed) and ident(raw)==r['raw'],'whole contiguous archive part');compressed+=raw
 need(ident(compressed)==idx['archive'],'complete archive');dec=lzma.LZMADecompressor();raw=dec.decompress(bytes(compressed));need(dec.eof and not dec.unused_data and len(raw)==idx['expanded_bytes'],'full XZ frame')
 out.mkdir(parents=True,exist_ok=False)
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:') as tar:
  members=tar.getmembers();need(len(members)==len(idx['members'])==len({r['path'] for r in idx['members']}),'complete archive population')
  for t,r in zip(members,idx['members']):
   n=pathlib.PurePosixPath(t.name);need(t.isfile() and not n.is_absolute() and '..' not in n.parts and t.name==r['path'] and t.mode==r['mode'],'bounded regular member');content=tar.extractfile(t).read();need(ident(content)=={k:r[k] for k in ('bytes','sha256')},'whole member');p=out/t.name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(content);p.chmod(t.mode)
  end=members[-1].offset_data+(members[-1].size+511)//512*512;need(len(raw)%10240==0 and not any(raw[end:]),'all tar trailer bytes')
 counts=[]
 for version,job,stdout_size,report_size,report_sha in [('v1','1a292010793-774e-b66d',618,143917,'518ecd6d638a0728fb2d99072ac83f37c235251e8704d34791d7472ee04aae94'),('v2','1a292035d83-774e-b698',654,371162,'2ebfc091bc6d8b02326bc0427e605684861dedcbd072155363164e297c0d04c1')]:
  d=out/version;prefix='g131_lateview_reference_'+('v2_' if version=='v2' else '');report=load(d/'report.json');need(ident((d/'report.json').read_bytes())==dict(bytes=report_size,sha256=report_sha),'complete actual report')
  start=sdk(d/(prefix+'start.json'));status=sdk(d/(prefix+'status_1.json'));streams=sdk(d/(prefix+'streams.json'))
  need(start['job']['id']==status['job_id']==streams['job_id']==job and start['reused'] is False and start['job']['launch_state']=='launched','new original job')
  need(status['exit_code']==0 and status['state']=='succeeded' and status['output_complete'] is True and status['timed_out'] is False,'actual terminal success')
  for key,size in [('stdout',stdout_size),('stderr',0)]:
   r=streams[key];content=bytes.fromhex(r['bytes_hex']);need(r['offset']==0 and r['eof'] is True and r['size']==r['next_offset']==len(content)==size and r['text'].encode()==content,'complete outer streams')
  outer=json.loads(streams['stdout']['text']);launch=load(d/'launch-report.json');need(ident((d/'launch-report.json').read_bytes())==outer['launch_report'] and launch['exit_code']==0 and launch['error'] is None,'actual child launch record')
  for key in ('stdout','stderr'):need(ident((d/(key+'.bin')).read_bytes())=={k:launch[key][k] for k in ('bytes','sha256')},'complete child stream')
  summary=load(d/'stdout.bin');need(summary['report']==dict(path=launch['report']['path'],bytes=report_size,sha256=report_sha),'actual child stdout report binding')
  req=load(d/'request.json');need(req['stdin']==(d/'launcher.py').read_text() and req['executable']==start['job']['executable'] and req['args']==start['job']['args'] and req['idempotency_key']==start['job']['idempotency_key'],'entire original request and launcher')
  need(ident((d/'probe.py').read_bytes())=={k:launch['probe'][k] for k in ('bytes','sha256')},'complete actual child source')
  need(report['torch']['version']=='2.15.0+cpu' and report['torch']['git_version']=='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e' and report['torch']['cuda'] is None,'observed actual CPU reference')
  need(report['python']['pin']['sha256']=='56806810ad6a207b93255214d1670999f117a6f1f402f1210f728c1093dc3574' and report['torch']['native_extension']['sha256']=='b09d26e7781dffdf26001f7f89d85fc1e7866c9d241cde7ecc5277e11950d6e0','actual interpreter and native module identity')
  cases=report['cases'];need(len(cases)==(14 if version=='v1' else 28),'complete planned case population')
  for c in cases:
   e=next(s for s in c['steps'] if s['stage']=='base_requires_grad_enable');x,v=e['x'],e['v'];need(x['requires_grad'] and x['is_leaf'] and x['grad_fn'] is None,'actual enabled base')
   if version=='v1':need(x['base']['shape']==[6] and v['base']['shape']==[6] and not v['requires_grad'] and c['outcome']=='raised' and c['error']['type']=='RuntimeError','all original reshape refusals')
   else:
    need(x['base'] is None and c['outcome']=='completed' and c['error'] is None and v['requires_grad'],'actual true two-dimensional root')
    f=c['final_observed_state'];bs=[s for s in c['steps'] if s['stage'].startswith('backward')]
    if not c['mutate_before_enable']:need(v['is_leaf'] and v['grad_fn'] is None and v['version']==0 and f['x_grad'] is None and f['v_grad'] is None and all(s['x_grad'] is None and s['v_grad'] is None for s in bs),'complete unchanged-version observed gradients')
    else:need(not v['is_leaf'] and v['grad_fn']=='AsStridedBackward0' and v['version']==1 and f['x_grad'] is not None,'actual mutation rebase observations')
  counts.append(dict(version=version,cases=len(cases),completed=sum(c['outcome']=='completed' for c in cases),raised=sum(c['outcome']=='raised' for c in cases)))
 result=dict(status='PASS_COMPLETE_REFERENCE_BYTES_AND_RECORDED_OBSERVATIONS',archive_members=len(members),cases=counts,Torch_executed_in_this_verifier=False,pinned_31a77_execution_qualified=False,original_generator131_classification_upgraded=False)
 (out/'verification.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
