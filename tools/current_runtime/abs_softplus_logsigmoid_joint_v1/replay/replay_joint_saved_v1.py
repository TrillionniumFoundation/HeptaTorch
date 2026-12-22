"""Replay saved joint 3892 qualification, ten parent histories, and 11 mode controls."""
import argparse,hashlib,json,os,signal,subprocess,sys,time
from pathlib import Path
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,v):
 b=v if isinstance(v,bytes)else enc(v);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--restored',type=Path,required=True);ap.add_argument('--manifest',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 packet=Path(__file__).resolve().parent;out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);started=time.monotonic()
 source_pins=json.loads((packet/'public-source-pins.json').read_bytes())
 for rel,want in source_pins.items():assert pin((packet/rel).read_bytes())==want
 terminals=[]
 def execute(name,script,args):
  control=out/'controls'/name;control.mkdir(parents=True,exist_ok=False)
  argv=[sys.executable,'-I','-S','-B',str(script),*map(str,args)]
  save(control/'request.json',{'argv':argv,'cwd':str(out),'timeout_seconds':600,'producer_execution':False})
  t=time.monotonic();proc=subprocess.Popen(argv,cwd=out,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
  save(control/'started.json',{'pid':proc.pid,'started_ns':time.time_ns()});timeout=False
  try:stdout,stderr=proc.communicate(timeout=600)
  except subprocess.TimeoutExpired:
   timeout=True;os.killpg(proc.pid,signal.SIGTERM)
   try:stdout,stderr=proc.communicate(timeout=5)
   except subprocess.TimeoutExpired:os.killpg(proc.pid,signal.SIGKILL);stdout,stderr=proc.communicate()
  save(control/'stdout.bin',stdout);save(control/'stderr.bin',stderr)
  term={'name':name,'exit_code':proc.returncode,'stdout_EOF':True,'stderr_EOF':True,'process_stopped':True,'timed_out':timeout,'stdout':pin(stdout),'stderr':pin(stderr),'seconds':time.monotonic()-t}
  save(control/'terminal.json',term);terminals.append(term);print(json.dumps(term,sort_keys=True),flush=True)
  assert proc.returncode==0 and not timeout and not stderr
 execute('histories',packet/'histories/recheck_histories_v1.py',['--restored',a.restored,'--manifest',a.manifest,'--runs',packet/'history-plan.json','--offline',packet/'offline.py','--output',out/'histories'])
 execute('regressions471',packet/'regressions/replay_current_regressions_v1.py',['--restored',a.restored,'--manifest',a.manifest,'--output',out/'regressions471'])
 h=json.loads((out/'histories/report.json').read_bytes());r=json.loads((out/'regressions471/report.json').read_bytes())
 assert h['run_count']==22 and h['replayed_cases']==7535 and h['profile_whole_byte_inverses']==23
 current=[x for x in h['runs']if x['acceptance_coverage_claimed']];historical=[x for x in h['runs']if not x['acceptance_coverage_claimed']]
 assert len(current)==12 and len(historical)==10 and all(x['cases']==x['semantic_passed']for x in current)
 assert sorted(x['semantic_passed']for x in historical if x['name'].startswith('abs294-'))==[76,208,250,294,294]
 assert sorted(x['semantic_passed']for x in historical if x['name'].startswith('softplus756-'))==[0,706,756]
 assert sorted(x['semantic_passed']for x in historical if x['name'].startswith('logsigmoid188-'))==[0,188]
 assert r['cases']==471 and r['sessions']==472 and r['frames']==54412 and not r['new_native_Torch_compiler_execution']
 totals={k:sum(x[k]for x in current)+r[k]for k in('cases','sessions','frames')}
 assert totals=={'cases':3892,'sessions':3893,'frames':437266}
 assert (h['control_checks'],h['control_sessions'],h['control_frames'])==(11,3,122)
 assert r['historical_outer39_frame_failure_preserved']and r['two_actual_mode_setter_frames_verified']
 assert r['historical_093_original_policy_failure_preserved']and not r['old_RNG18_custody_gap_recovered']
 for rel,want in source_pins.items():assert pin((packet/rel).read_bytes())==want
 result={'schema':'heptatorch.abs-softplus-logsigmoid-joint.saved-record-replay-result.v1','status':'PASS_FINAL3892_PARENT_HISTORIES10_AND_MODE_CONTROLS11','final_numerical':totals,'final_modern12_cases':3729,'frozen11_cases':163,'mode_controls':{'checks':11,'sessions':3,'frames':122},'total_sessions_including_controls':3896,'total_frames_including_controls':437388,'parent_history_runs':historical,'historical_instances_not_added_to_final_coverage':4114,'all_original_numeric_policies_observers_references_and_comparers_unchanged':True,'complete_saved_wire_replayed':True,'historical_failure_differences_preserved':True,'new_native_Torch_compiler_execution':False,'default_original35_source33_or_full_pytorch_rewrite_qualified':False,'histories_report':pin((out/'histories/report.json').read_bytes()),'regressions_report':pin((out/'regressions471/report.json').read_bytes()),'terminals':terminals,'seconds':time.monotonic()-started}
 save(out/'report.json',result);print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
