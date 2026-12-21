"""Materialize this exact successor from restored inputs; cold compilation is explicit."""
import argparse,hashlib,json,os,subprocess,sys
from pathlib import Path
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def save(p,j):
 with p.open('xb') as f:f.write((json.dumps(j,indent=2,sort_keys=True)+'\n').encode());f.flush();os.fsync(f.fileno())
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--restored',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--cold',action='store_true');a=p.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 a.output.mkdir(parents=True,exist_ok=False);root=a.restored/'originals';cur=root/'current';request_path=cur/'frozen-v3/delta/request.json';raw=request_path.read_bytes();request=json.loads(raw);before=json.loads(raw)
 for kind,folder in [('modified','after'),('added','added')]:
  for name,row in request[kind].items():
   path=cur/'frozen-v3/delta'/folder/(name+'.hepta');assert pin(path.read_bytes())['sha256']==row['sha256'];row['path']=str(path)
 reverse=json.loads(json.dumps(request))
 for kind in ('modified','added'):
  for name,row in reverse[kind].items():row['path']=before[kind][name]['path']
 assert reverse==before
 save(a.output/'request.json',request);save(a.output/'request-path-rebinding.json',{'original':pin(raw),'all_nonpath_fields_exact':True,'whole_JSON_inverse':True,'original_paths_are_not_current_physical_inputs':True})
 argv=[sys.executable,'-I','-S','-B',str(cur/'source/materialize_v3.py'),'--basis',str(root/'basis-materialized/candidate'),'--toolchain',str(root/'native/materialized-v3/toolchain'),'--request',str(a.output/'request.json'),'--output',str(a.output/'materialized')]
 save(a.output/'source-request.json',{'argv':argv});result=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=180)
 for n,b in [('source.stdout',result.stdout),('source.stderr',result.stderr)]:
  with (a.output/n).open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
 save(a.output/'source-terminal.json',{'exit_code':result.returncode,'stdout':pin(result.stdout),'stderr':pin(result.stderr),'stdout_EOF':True,'stderr_EOF':True});assert result.returncode==0 and not result.stderr
 produced=a.output/'materialized';expected=root/'native/materialized-v3'
 comparisons=[]
 for prefix in ('candidate','toolchain'):
  for path in sorted((expected/prefix).rglob('*')):
   if path.is_file():
    relative=path.relative_to(expected);b=path.read_bytes();assert (produced/relative).read_bytes()==b;comparisons.append({'path':str(relative),**pin(b)})
 report={'status':'PASS_EXACT_SOURCE_AND_TOOLCHAIN_REPRODUCTION','comparisons':comparisons,'compiler_executed':False,'native_executed':False,'Torch_executed':False,'source33_qualified':False,'default_promoted':False}
 if a.cold:
  argv=[sys.executable,'-I','-S','-B',str(cur/'source/original_run_cold_v1.py'),'--candidate',str(produced/'candidate'),'--toolchain',str(produced/'toolchain'),'--output',str(a.output/'cold')]
  save(a.output/'cold-request.json',{'argv':argv});result=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=1260)
  for n,b in [('cold.stdout',result.stdout),('cold.stderr',result.stderr)]:
   with (a.output/n).open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
  save(a.output/'cold-terminal.json',{'exit_code':result.returncode,'stdout':pin(result.stdout),'stderr':pin(result.stderr),'stdout_EOF':True,'stderr_EOF':True});assert result.returncode==0 and not result.stderr
  image=(a.output/'cold/native/heptatorch').read_bytes();assert pin(image)=={'bytes':14163968,'sha256':'ba739c958c5e2faae2de5e173d5c818ced17aadefdfe0ec438362b009dc5ca36'}
  report.update(status='PASS_NEW_COLD_REPRODUCTION_BUILD_ONLY',compiler_executed=True,image=pin(image))
 save(a.output/'report.json',report);print(json.dumps({'status':report['status'],'complete_source_toolchain_files':len(comparisons),'compiler_executed':report['compiler_executed']}))
if __name__=='__main__':main()
