"""Verify the complete two-case observed Torch reference packet; run no target."""
import argparse,hashlib,json,stat
from pathlib import Path,PurePosixPath
P=Path(__file__).resolve().parent
def need(v,s):
 if not v:raise ValueError(s)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,'ordinary complete local packet member');b=p.read_bytes();t=p.lstat()
 need((s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns),'stable complete member');return b
def js(p):return json.loads(read(p))
def sdk(p):
 x=js(p);need(not x.get('isError'),'successful authoritative SDK');return json.loads(next(r['text']for r in x['content']if r['type']=='text'))
def main():
 a=argparse.ArgumentParser();a.add_argument('--output',type=Path,required=True);args=a.parse_args();manifest=js(P/'publication-manifest.json')
 for row in manifest['files']:
  rel=PurePosixPath(row['path']);need(not rel.is_absolute()and str(rel)==row['path']and all(x not in('.','..','')for x in rel.parts),'exact safe relative packet path')
  b=read(P/str(rel));need(pin(b)=={k:row[k]for k in('bytes','sha256')},'complete public member');need(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==row['git_blob'],'whole public Git identity')
 report=js(P/'originals/report.json');terminal=js(P/'originals/controller-result.json');request=js(P/'originals/request.json');status=sdk(P/'sdk/numericReshapeOracleStatus4.json');streams=sdk(P/'sdk/numericReshapeOracleRead2.json')
 need(status['job_id']=='1a293e1df8f-774e-c9f3'and status['state']=='succeeded'and status['exit_code']==0 and status['output_complete']and status['terminal_publication_confirmed'],'unique actual durable terminal')
 for name in('stdout','stderr'):
  record=streams[name];b=read(P/('durable-'+name+'.txt'));need(record['eof']and record['offset']==0 and record['size']==record['next_offset']==len(b)and bytes.fromhex(record['bytes_hex'])==b==record['text'].encode(),'complete durable process stream to EOF')
  child=read(P/'originals'/(name+'.txt'));need(pin(child)==terminal[name],'complete actual child process stream')
 need(js(P/'durable-stdout.txt')==terminal and terminal['exit_code']==0 and not terminal['timed_out']and terminal['stderr']['bytes']==0,'actual child exit0 and full outer stdout')
 need(js(P/'originals/stdout.txt')==report and report['status']=='PASS'and report['strict_original35_qualification']is False,'whole JSON child output equals whole observation report')
 need(pin(read(P/'originals/probe.py'))==request['source'],'complete actually executed probe source')
 need(js(P/'controller-request.json')['args'][-1]==read(P/'controller.py').decode(),'exact complete durable controller source')
 need(report['interpreter_before']==report['interpreter_after']and report['interpreter_before']['sha256']=='56806810ad6a207b93255214d1670999f117a6f1f402f1210f728c1093dc3574','whole fixed interpreter before/after equality')
 torch=report['torch'];need(torch['version']=='2.15.0+cpu'and torch['git_version']=='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e','actual reference version identity')
 need(torch['module_before']==torch['module_after']and torch['extension_before']==torch['extension_after'],'whole selected module and extension before/after equality')
 need([x['name']for x in report['cases']]==['reshape','flatten'],'exact two new observation cases')
 for row in report['cases']:
  x,y=row['x_before'],row['y_before'];need(row['status']=='PASS'and row['input_is_root']and row['view_base_is_x']and row['same_storage'],'actual root leaf and storage alias observations')
  need(x['dtype']=='torch.float64'and x['shape']==[2,3]and x['stride']==[3,1]and x['is_leaf']and x['requires_grad']and x['grad']is None,'actual complete input metadata')
  need(y['dtype']=='torch.float64'and y['shape']==[6]and y['stride']==[1]and y['requires_grad']and not y['is_leaf']and y['grad_fn']=='ViewBackward0','actual view metadata')
  need(row['seed']==[1,2,3,4,5,6]and row['x_after']['grad']==[[1,2,3],[4,5,6]]and row['matches_independent_gradient'],'complete weighted backward result')
 out=dict(status='PASS_COMPLETE_TWO_CASE_OBSERVATION_PACKET',cases=2,public_members_verified=len(manifest['files']),whole_selected_identities_unchanged=True,durable_terminal_and_streams_complete=True,reference_version=torch['version'],strict_original35_qualification=False,heptatorch_native_executed=False)
 with args.output.open('x')as f:json.dump(out,f,sort_keys=True,indent=2);f.write('\n')
 print(json.dumps(out,sort_keys=True))
if __name__=='__main__':main()
