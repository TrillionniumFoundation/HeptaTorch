#!/usr/bin/env python3
"""Whole workflow/context/initializer/marker controls; no Git or native execution."""
import ast,copy,hashlib,json,os,re,subprocess
from pathlib import Path
from unittest.mock import patch
import yaml
from types import SimpleNamespace
R=Path(__file__).resolve().parent
BASE=R/'workflow-context-fix-v2/final-v3'
W=BASE/'after.yml'
O=BASE/'controls'
L='9ab6a2c357bd93f1a66e4588bde789b0ed0edddaa3eed8ddd401cd6a1c7eab76'
M='tools/ci/portable_training3478_cold_v1/execute-v2.json'
DOC='https://docs.github.com/en/actions/reference/workflows-and-actions/contexts#context-availability'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def save(p,v):
 p.parent.mkdir(parents=True,exist_ok=True)
 b=v if type(v)is bytes else(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
 with p.open('xb')as f:f.write(b)
def roots(value):
 return [x.group(1)for expression in re.findall(r'\$\{\{(.*?)\}\}',str(value))for x in re.finditer(r'\b([a-zA-Z_][a-zA-Z_0-9]*)\s*\.',expression)]
def main():
 O.mkdir();raw=W.read_bytes();oldraw=(BASE/'before.yml').read_bytes()
 w=yaml.load(raw,Loader=yaml.BaseLoader);old=yaml.load(oldraw,Loader=yaml.BaseLoader)
 need(pin(raw)=={'bytes':9126,'sha256':'414c7c7529d8dad5d358760e8f70c30ababcc9caeede28f6a82b691b9ac8828d'},'fixed corrected workflow')
 need(w['on']=={'push':{'branches':['main'],'paths':[M]}},'one new marker-only push')
 need(w['concurrency']==old['concurrency']and w['permissions']==old['permissions'],'unchanged permissions and serialization')
 j=w['jobs']['double-cold'];ss=j['steps'];oj=old['jobs']['double-cold'];os_=oj['steps']
 need(j['runs-on']=='ubuntu-24.04'and j['timeout-minutes']=='360'and j['env']['INPUT_LOCK']==L,'fixed runner budget and consumer lock')
 need(j['env']=={'PYTHONDONTWRITEBYTECODE':'1','INPUT_LOCK':L,'MARKER':M},'no job-level runner context')
 allowed_job={'github','needs','strategy','matrix','vars','secrets','inputs'}
 violations=[{'scope':'jobs.double-cold.env','key':k,'context':root}for k,v in oj['env'].items()for root in roots(v)if root not in allowed_job]
 need(violations==[{'scope':'jobs.double-cold.env','key':k,'context':'runner'}for k in('HOSTED_RUNNER_ENVIRONMENT','ATTEMPT_ROOT','ARCHIVE_ROOT')],'all three observed original errors reproduced by official context table')
 need(not[k for k,v in j['env'].items()for root in roots(v)if root not in allowed_job],'all final job environment contexts admitted')
 allowed_step={'github','needs','strategy','matrix','job','runner','env','vars','secrets','steps','inputs'}
 step_contexts=[]
 for index,step in enumerate(ss):
  for field in('env','with'):
   for k,v in step.get(field,{}).items():
    for root in roots(v):
     need(root in allowed_step,'valid used step environment/with context')
     step_contexts.append({'step':index,'field':field,'key':k,'context':root})
 need(len(ss)==10 and ss[6]['timeout-minutes']=='330'and ss[7]['timeout-minutes']=='15','complete finite stages')
 guard=" && env.ATTEMPT_ROOT != '' && env.ARCHIVE_ROOT != ''"
 need(ss[2]['if']=='always()','initializer also attempted after setup failure')
 need(ss[7]['if']=='always()'+guard and ss[8]['if']=='always()'+guard and ss[9]['if']=="always() && steps.preserve.outcome != 'success'"+guard,'complete/partial preservation requires both paths')
 path_guards=[]
 for attempt_root,archive_root in (('',''),('/tmp/attempt',''),('','/tmp/archive'),('/tmp/attempt','/tmp/archive')):
  for outcome in ('success','failure'):
   actual=[]
   for index in (7,8,9):
    expression=ss[index]['if'].replace('always()','True').replace('&&','and')
    value=eval(compile(expression,'<explicit-if-control>','eval'),{'__builtins__':{}},{'env':SimpleNamespace(ATTEMPT_ROOT=attempt_root,ARCHIVE_ROOT=archive_root),'steps':SimpleNamespace(preserve=SimpleNamespace(outcome=outcome))})
    expected=bool(attempt_root and archive_root)and(index!=9 or outcome!='success')
    need(type(value)is bool and value==expected,'no upload or preserve when either runtime path is missing')
    actual.append({'step':index,'runs':value})
   path_guards.append({'attempt_root':attempt_root,'archive_root':archive_root,'preserve_outcome':outcome,'actual':actual,'scope':'EXPLICIT_BOOLEAN_MODEL_OF_EXACT_IF_SOURCE_NOT_GITHUB_EXECUTION'})
 preserved=[]
 for oldi,newi in((0,0),(1,1),(2,3),(3,4),(4,5),(5,6),(6,7),(7,8),(8,9)):
  expected=copy.deepcopy(os_[oldi])
  if oldi==2:expected['run']=expected['run'].replace('"launch_id":"portable3478-source-derived-double-cold-v1"','"launch_id":"portable3478-source-derived-double-cold-v2"')
  if oldi==4:expected['env']={'HOSTED_RUNNER_ENVIRONMENT':'${{ runner.environment }}'}
  if oldi in (6,7,8):expected['if']+=guard
  need(ss[newi]==expected,'every original step remains complete except explicit marker/context edits')
  preserved.append({'original_step':oldi,'derived_step':newi,'all_fields_equal_after_exact_context_marker_or_missing_path_guard_change':True,'original_run':pin(os_[oldi]['run'].encode())if'run'in os_[oldi]else None})
 shell=[];blocks=[]
 for i,s in enumerate(ss):
  if'run'not in s:continue
  b=s['run'].encode();q=subprocess.run(['/usr/bin/bash','-n'],input=b,capture_output=True,timeout=10)
  receipt={'argv':['/usr/bin/bash','-n'],'scope':'SYNTAX_ONLY_NOT_SCRIPT_EXECUTION','stdin':pin(b),'exit_code':q.returncode,'stdout':pin(q.stdout),'stderr':pin(q.stderr),'stdout_EOF':True,'stderr_EOF':True}
  for name,value in(('script.sh',b),('stdout',q.stdout),('stderr',q.stderr),('receipt.json',receipt)):save(O/'shell'/str(i)/name,value)
  need(q.returncode==0 and not q.stdout and not q.stderr,'actual complete Bash syntax')
  shell.append(receipt);lines=s['run'].splitlines();k=0
  while k<len(lines):
   if lines[k].rstrip().endswith("<<'PY'"):
    end=lines.index('PY',k+1);body='\n'.join(lines[k+1:end])+'\n';ast.parse(body);compile(body,str(W),'exec')
    blocks.append({'step':i,'code':body,'pin':pin(body.encode())});k=end
   k+=1
 need(len(shell)==6 and len(blocks)==4,'all Bash and embedded Python bodies checked')
 init=next(b['code']for b in blocks if b['step']==2);initializer=[]
 def init_case(name,kind='valid',accept=False):
  d=O/'initializer'/name;d.mkdir(parents=True);temp=d/'temp';temp.mkdir();envfile=d/'github-env';prefix=b'UNCHANGED=value\n'if kind=='append'else b''
  envfile.write_bytes(prefix);temp_value=str(temp);runid='50255430754';attempt='1'
  if kind=='bad_run_id':runid='a${runner.temp}'
  if kind=='zero_attempt':attempt='0'
  if kind=='symlink':link=d/'temp-link';link.symlink_to(temp);temp_value=str(link)
  if kind=='newline':bad=d/'temp\nnew';bad.mkdir();temp_value=str(bad)
  if kind=='relative':temp_value='relative-temp'
  env={'RUNNER_TEMP':temp_value,'GITHUB_RUN_ID':runid,'GITHUB_RUN_ATTEMPT':attempt,'GITHUB_ENV':str(envfile)};failure=None
  with patch.dict(os.environ,env):
   try:exec(compile(init,str(W)+':initializer','exec'),{})
   except BaseException as e:failure={'type':type(e).__name__,'message':str(e)}
  need((failure is None)==accept,'initializer boundary '+name)
  if accept:
   expected=prefix+('ATTEMPT_ROOT='+str(temp/('portable3478-double-cold-'+runid+'-'+attempt))+'\nARCHIVE_ROOT='+str(temp/('portable3478-double-cold-archive-'+runid+'-'+attempt))+'\n').encode()
   need(envfile.read_bytes()==expected,'exact two GITHUB_ENV entries and preserved prefix')
   need(list(temp.iterdir())==[],'initializer creates neither attempt nor archive')
  else:need(envfile.read_bytes()==prefix,'rejected initializer does not append environment')
  initializer.append({'name':name,'accepted':accept,'exception':failure,'actual_environment_file':pin(envfile.read_bytes()),'scope':'REAL_LOCAL_FILE_APPEND_NO_GITHUB_RUNNER'})
 init_case('valid',accept=True);init_case('append_existing','append',True)
 for kind in('bad_run_id','zero_attempt','symlink','newline','relative'):init_case(kind,kind)
 code=next(b['code']for b in blocks if b['step']==3)
 base={'schema':'heptatorch.portable3478.execution-marker.v1','launch_id':'portable3478-source-derived-double-cold-v2','profile':'SOURCE_DERIVED_FRESH_COLD_3478','controller_inputs_sha256':L,'execute':'ONE_NEW_DOUBLE_COLD','historical_physical_binding_transferred':False,'runtime_numerical_qualification_transferred':False}
 save(O/'marker-template.json',base);results=[]
 def case(name,change=None,attempt='1',diff=None,extra_raw=None,existing=False,accept=False):
  d=O/'markers'/name;d.mkdir(parents=True);v=copy.deepcopy(base)
  if change:change(v)
  b=(json.dumps(v,sort_keys=True)+'\n').encode()if extra_raw is None else extra_raw
  save(d/M,b);out=d/'attempt'
  if existing:out.mkdir()
  env={'MARKER':M,'INPUT_LOCK':L,'ATTEMPT_ROOT':str(out),'GITHUB_RUN_ATTEMPT':attempt,'GITHUB_RUN_ID':'50255430754','GITHUB_SHA':'1'*40};failure=None;oldcwd=Path.cwd()
  with patch.dict(os.environ,env),patch('subprocess.check_output',return_value=M+'\n'if diff is None else diff)as fake:
   try:os.chdir(d);exec(compile(code,str(W)+':marker-control','exec'),{})
   except BaseException as e:failure={'type':type(e).__name__,'message':str(e)}
   finally:os.chdir(oldcwd)
   calls=[{'args':c.args,'kwargs':c.kwargs}for c in fake.call_args_list]
  need((failure is None)==accept,'exact marker control '+name)
  if accept:need((out/'execution-marker.json').read_bytes()==b,'whole marker preserved')
  results.append({'name':name,'accepted':accept,'scope':'EXPLICIT_GIT_DIFF_INJECTION_NO_GIT_COMMAND','exception':failure,'calls':calls})
 case('valid',accept=True);case('rerun',attempt='2');case('multiple_changed_paths',diff=M+'\nother.py\n');case('wrong_path',diff='other.py\n')
 case('wrong_lock',lambda v:v.__setitem__('controller_inputs_sha256','0'*64));case('wrong_launch',lambda v:v.__setitem__('launch_id','other'))
 case('old_launch_v1',lambda v:v.__setitem__('launch_id','portable3478-source-derived-double-cold-v1'))
 case('extra_field',lambda v:v.__setitem__('extra',True));case('missing_field',lambda v:v.pop('execute'));case('bool_int',lambda v:v.__setitem__('historical_physical_binding_transferred',0))
 case('duplicate_key',extra_raw=json.dumps(base).encode()[:-1]+b',"execute":"ONE_NEW_DOUBLE_COLD"}');case('existing_attempt',existing=True)
 report={'schema':'heptatorch.portable3478.workflow-context-source-controls.v2','status':'PASS_WORKFLOW_CONTEXT_AND_SOURCE_CONTROLS_ONLY','workflow':pin(raw),'original_workflow':pin(oldraw),'yaml_version':yaml.__version__,'positive':3,'rejections':16,'original_context_violations':violations,'official_context_table_url':DOC,'allowed_jobs_env_contexts':sorted(allowed_job),'step_contexts':step_contexts,'path_guard_matrix':path_guards,'scope_of_context_check':'ALL_EXPRESSIONS_IN_THIS_WORKFLOW_JOB_ENV_AND_STEP_ENV_WITH_ONLY_NOT_FULL_GITHUB_VALIDATOR','original_steps':preserved,'actual_Bash_syntax_only_processes':6,'shell':shell,'embedded_python':[{'step':b['step'],'pin':b['pin']}for b in blocks],'initializer_controls':initializer,'marker_controls':results,'actual_Git_or_compiler_or_native_or_Torch_processes':0,'execution_marker_published':False,'remote_GitHub_validation_pending':True}
 save(O/'report.json',report);print(json.dumps({k:report[k]for k in('status','positive','rejections','actual_Bash_syntax_only_processes')}))
if __name__=='__main__':main()
