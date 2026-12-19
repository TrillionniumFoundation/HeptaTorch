from pathlib import Path
import hashlib,json,shlex,subprocess
R=Path(__file__).resolve().parent
T='native3838-retain800-build'
checks=[]
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
for name,extra,python,output in [('default',[],'python3',str(R/'build/joint3838-retain800')),('spaces',['HT3838_RETAIN800_PYTHON=/opt/Python Test/bin/python3','HT3838_RETAIN800_OUTPUT=/tmp/hepta3838 result'],'/opt/Python Test/bin/python3','/tmp/hepta3838 result')]:
 argv=['make','--no-print-directory','-n','-f','Makefile',T]+extra
 p=subprocess.run(argv,cwd=R,capture_output=True,timeout=30)
 (R/(name+'.stdout')).write_bytes(p.stdout);(R/(name+'.stderr')).write_bytes(p.stderr)
 expected=[python,'-I','-S','-B',str(R/'tools/current_runtime/f32_saved_fill_incoming3838_v1/portable-retain800/build.py'),'--repository',str(R),'--output',output]
 actual=shlex.split(p.stdout.decode().replace('\\\n',''))
 if p.returncode or p.stderr or actual!=expected:raise ValueError((name,p.returncode,p.stdout,p.stderr,actual,expected))
 checks.append({'name':name,'argv':argv,'exit_code':p.returncode,'stdout':pin(p.stdout),'stderr':pin(p.stderr),'resolved_argv':actual,'native_executed':False})
inputs=[{'path':str(p.relative_to(R)),**pin(p.read_bytes())}for p in sorted(R.rglob('Makefile*'))if p.is_file()]
report={'status':'PASS_COMPLETE_MAKE_PARSE_AND_LITERAL_ARGUMENT_DRY_RUN','inputs':inputs,'checks':checks,'native_executed':False,'public_entry_execution_qualified_by_dry_run':False}
raw=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode();(R/'report.json').write_bytes(raw);print(raw.decode(),end='')
