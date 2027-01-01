#!/usr/bin/env python3
"""Preserve the failed first offline identity; support actual repeated line BOMs."""
import ast,hashlib,json
from pathlib import Path
D=Path('/workspace/library-files/heptatorch-execution-cp175/precision/composed-full65-lossless-log-v2')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def put(p,b):
 with p.open('xb')as f:need(f.write(b)==len(b),'complete new source')
 need(p.read_bytes()==b,'complete new source readback')
def main():
 sources=[]
 rb=(D/'READ_COMPRESSED_RESULT_LOG.py').read_bytes();need(pin(rb)['git_blob_sha']=='02187f073881bbbcc86603ebe4353b2b8231123b','whole first reader')
 old="if github_log and line_number==1 and content.startswith(b'\\xef\\xbb\\xbf'):\n            content=content[3:];start+=3"
 new="if github_log and content.startswith(b'\\xef\\xbb\\xbf'):\n            content=content[3:];start+=3\n            need(re.match(rb'[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9:.]+Z ',content),'line BOM only before a complete GitHub timestamp')"
 text=rb.decode();need(text.count(old)==1,'one line-BOM condition');nr=text.replace(old,new,1).encode();need(nr.decode().replace(new,old,1).encode()==rb,'whole reader inverse');ast.parse(nr)
 put(D/'READ_COMPRESSED_RESULT_LOG.v3.py',nr)
 sources.append({'role':'reader','before':pin(rb),'after':pin(nr),'before_text':rb.decode(),'after_text':nr.decode(),'edits':[{'before':old,'after':new}]})
 fb=(D/'EXACT_OFFLINE_INPUTS.json').read_bytes();need(pin(fb)['git_blob_sha']=='22ed2e4e224b8d1834235ef620f6339c7a9fb557','whole prior input manifest')
 f=json.loads(fb);oldrow=f['roles']['reader'];f['roles']['reader']={'path':str(D/'READ_COMPRESSED_RESULT_LOG.v3.py'),**pin(nr)}
 nf=(json.dumps(f,sort_keys=True,indent=2,allow_nan=False)+'\n').encode();reverse=json.loads(nf);reverse['roles']['reader']=oldrow
 need((json.dumps(reverse,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()==fb,'whole manifest inverse, original pins unchanged');put(D/'EXACT_OFFLINE_INPUTS.v2.json',nf)
 sources.append({'role':'offline_inputs','before':pin(fb),'after':pin(nf),'before_text':fb.decode(),'after_text':nf.decode(),'allowed_changed_path':'roles.reader'})
 pb=(D/'PACK_RECORDED_STDOUT_OFFLINE.py').read_bytes();need(pin(pb)['git_blob_sha']=='7f356f3917a83377069cc93c5c100844192d36d3','whole prior producer driver')
 out=pb.decode();edits=[]
 for name,prior,replacement in [('FIXTURE',fb,nf),('READER',rb,nr)]:
  a=name+'=('+str(len(prior))+",'"+pin(prior)['sha256']+"')";b=name+'=('+str(len(replacement))+",'"+pin(replacement)['sha256']+"')"
  need(out.count(a)==1,'one explicit driver pin');out=out.replace(a,b,1);edits.append({'before':a,'after':b})
 restored=out
 for e in reversed(edits):need(restored.count(e['after'])==1,'one driver inverse');restored=restored.replace(e['after'],e['before'],1)
 need(restored.encode()==pb,'whole driver inverse');np=out.encode();ast.parse(np);put(D/'PACK_RECORDED_STDOUT_OFFLINE.v2.py',np)
 sources.append({'role':'offline_driver','before':pin(pb),'after':pin(np),'before_text':pb.decode(),'after_text':np.decode(),'edits':edits})
 failure=(D/'pack-process-v1/TERMINAL.json').read_bytes()
 relation={'schema':'heptatorch.full65.log-pack.line-bom-reader.complete-source-inverse.v3','sources':sources,
           'old_failure_terminal':pin(failure),'old_failure_preserved':True,'old_job_log_bytes_unchanged':True,
           'logical_prefix_skip_only_at_line_start_in_GitHub_mode':True,'line_BOM_bytes_kept_in_original_and_reverse_offsets':True,
           'ordinary_standalone_transport_unchanged':True,'original_emitter_unchanged':True,'native_or_CI_execution':False}
 raw=(json.dumps(relation,sort_keys=True,indent=2,allow_nan=False)+'\n').encode();put(D/'COMPLETE_LINE_BOM_READER_INVERSE.json',raw)
 print(json.dumps({'status':'PASS_COMPLETE_SOURCE_DERIVATION_ONLY','reader':pin(nr),'inputs':pin(nf),'driver':pin(np),'inverse':pin(raw)},sort_keys=True));return 0
if __name__=='__main__':raise SystemExit(main())
