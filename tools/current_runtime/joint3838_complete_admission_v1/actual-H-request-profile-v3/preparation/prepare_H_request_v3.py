"""Bind the four-key request actually executed by the frozen original supervisor."""
from pathlib import Path
import ast,hashlib,json
ROOT=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644);assert p.read_bytes()==b
def changes(before,after,rows):
 value=before
 for row in rows:
  a,b=row['before'].encode(),row['after'].encode();assert value.count(a)==row['count'];value=value.replace(a,b)
 assert value==after
 for row in reversed(rows):
  a,b=row['before'].encode(),row['after'].encode();assert value.count(b)==row['count'];value=value.replace(b,a)
 assert value==before
 return dict(original=pin(before),derived=pin(after),changes=rows,whole_forward=True,whole_reverse=True)
fixture_root=ROOT/'evidence-H-request'
wants={'source-request-actual-H.json':dict(bytes=1400,sha256='20b597b389b196f98af62558c483ff6ab9d1a794c0d65a7103d029293f2bf636'),'source-outer-request-actual-H.json':dict(bytes=1835,sha256='615f0fe544ed12b4625335ae0bee3dfc0f0510563d68b50b309f5e4c95fa1aec')}
delivery=[]
for name,want in wants.items():
 p=fixture_root/name;b=p.read_bytes()
 if pin(b)!=want:
  assert b.endswith(b'\n')and pin(b[:-1])==want
  save(fixture_root/'initial-local-newline-delivery'/name,b);p.write_bytes(b[:-1]);p.chmod(0o644)
  delivery.append(dict(path=name,first_local_delivery=pin(b),exact_original_delivery=pin(b[:-1]),removed_bytes=1,remote_original_untouched=True))
 assert pin(p.read_bytes())==want
save(fixture_root/'delivery-verification.json',enc(dict(status='EXACT_COMPLETE_REMOTE_REQUEST_BYTES',inputs=wants,local_transport_corrections=delivery)))
fixture=(fixture_root/'source-request-actual-H.json').read_text();outer=json.loads((fixture_root/'source-outer-request-actual-H.json').read_bytes());request=json.loads(fixture)
assert set(request)=={'argv','cwd','timeout_seconds','original_supervisor'}and request['timeout_seconds']==1200
assert outer['original_phase_timeout_seconds']==1200 and outer['timeout_seconds']==1260 and outer['argv'][-len(request['argv']):]==request['argv']
new=ROOT/'draft-v3';new.mkdir(exist_ok=False)
for p in (ROOT/'draft').rglob('*'):
 if p.is_file():save(new/p.relative_to(ROOT/'draft'),p.read_bytes())
helper='''def validate_source_request(request,source_root):
 need(type(request)is dict and set(request)=={"argv","cwd","timeout_seconds","original_supervisor"},"exact four-key actually executed source request")
 need(type(request["timeout_seconds"])is int and request["timeout_seconds"]==1200 and request["original_supervisor"]==SUPERVISOR,"entire original source supervisor and1200 budget")
 argv=request["argv"];names=["--parent","--parent-source-package","--joint-package","--incoming-package","--verifier-package","--parent-admission-original","--output"]
 need(type(argv)is list and len(argv)==19 and all(type(v)is str and v for v in argv),"entire19 source arguments")
 need(argv[1:4]==["-I","-S","-B"]and argv[5::2]==names,"unchanged original interpreter flags and seven source flags in order")
 need(all(Path(argv[i]).is_absolute()and ".."not in Path(argv[i]).parts for i in [0,4,*range(6,19,2)]),"bounded absolute interpreter/controller/input/output paths")
 need(source_root.is_absolute()and ".."not in source_root.parts and argv[-1]==str(source_root),"same actual source output")
 need(type(request["cwd"])is str and Path(request["cwd"]).is_absolute()and ".."not in Path(request["cwd"]).parts and Path(request["cwd"])==source_root.parent,"same actual source controller working directory")
 return argv
'''
old_e=(new/'source-evidence-template.py').read_bytes();text=old_e.decode();marker='def admit(source_root,source_package,projection_package,preflight,basis,canonical,read,*,binding,previous,math):\n'
old_call=''' request=json.loads(R(roots["source_request"],pins["source_request"]));argv=request["argv"]
 names=["--parent","--parent-source-package","--joint-package","--incoming-package","--verifier-package","--parent-admission-original","--output"]
 need(len(argv)==19 and argv[1:4]==["-I","-S","-B"]and Path(argv[0]).is_absolute()and argv[5::2]==names and request["phase_timeout_seconds"]==1200 and request["original_supervisor"]==SUPERVISOR,"entire original source invocation and budget")
'''
new_call=' request=json.loads(R(roots["source_request"],pins["source_request"]));argv=validate_source_request(request,source_root)\n'
rows=[dict(before=marker,after=helper+marker,count=1),dict(before=old_call,after=new_call,count=1)]
for row in rows:assert text.count(row['before'])==1;text=text.replace(row['before'],row['after'])
e_new=text.encode();e_inverse=changes(old_e,e_new,rows);(new/'source-evidence-template.py').write_bytes(e_new)
old_check=(new/'source_check.py').read_bytes();text=old_check.decode()
test='''def source_request_controls(E):
 raw=__RAW__
 need(pin(raw.encode())==dict(bytes=1400,sha256="20b597b389b196f98af62558c483ff6ab9d1a794c0d65a7103d029293f2bf636"),"entire actual H request fixture bytes")
 request=json.loads(raw);root=Path(request["argv"][-1]);need(E.validate_source_request(request,root)==request["argv"],"actual four-key original request accepted")
 controls=[]
 def reject(name,bad,path=root):
  try:E.validate_source_request(bad,path)
  except ValueError:controls.append(dict(name=name,rejected=True))
  else:raise ValueError("invalid source request accepted "+name)
 def clone():return json.loads(raw)
 for seconds in (1199,1201):
  bad=clone();bad["timeout_seconds"]=seconds;reject("source-timeout-"+str(seconds),bad)
 bad=clone();bad["timeout_seconds"]=1200.0;reject("source-timeout-type",bad)
 bad=clone();bad["phase_timeout_seconds"]=bad.pop("timeout_seconds");reject("source-old-key-without-real-key",bad)
 bad=clone();bad["phase_timeout_seconds"]=1200;reject("source-extra-posthoc-key",bad)
 bad=clone();bad["cwd"]+="/wrong";reject("source-working-directory",bad)
 bad=clone();bad["original_supervisor"]["sha256"]="0"*64;reject("source-supervisor-identity",bad)
 bad=clone();bad["argv"][0]="python3";reject("source-relative-interpreter",bad)
 bad=clone();bad["argv"][4]="relative/controller.py";reject("source-relative-controller",bad)
 bad=clone();bad["argv"][2]="-s";reject("source-interpreter-flag",bad)
 bad=clone();bad["argv"][5],bad["argv"][7]=bad["argv"][7],bad["argv"][5];reject("source-flag-order",bad)
 bad=clone();bad["argv"][-1]+="/wrong";reject("source-output-root",bad)
 bad=clone();bad["argv"][6]="/tmp/../wrong";reject("source-parent-path-traversal",bad)
 bad=clone();bad["argv"].append("unexpected");reject("source-extra-argument",bad)
 need(len(controls)==14,"all actual source request refusal controls")
 return dict(actual_raw_request=pin(raw.encode()),actual_four_keys=sorted(request),original_worker_budget=1200,negative_controls=controls,producer_executed=False)
'''.replace('__RAW__',repr(fixture))
marker='def validate():\n';rows_c=[dict(before=marker,after=test+marker,count=1),dict(before=' for name,raw in data.items():need((HERE/name).read_bytes()==raw,"complete final source reread")\n',after=' request_controls=source_request_controls(load(HERE/"source_evidence.py","complete3838_actual_request_profile"))\n for name,raw in data.items():need((HERE/name).read_bytes()==raw,"complete final source reread")\n',count=1),dict(before='negative_controls=controls,native_executed=False',after='negative_controls=controls,actual_source_request_controls=request_controls,native_executed=False',count=1)]
for row in rows_c:assert text.count(row['before'])==1;text=text.replace(row['before'],row['after'])
check_new=text.encode();check_inverse=changes(old_check,check_new,rows_c);(new/'source_check.py').write_bytes(check_new)
prep_old=(ROOT/'prepare.py').read_bytes();text=prep_old.decode();rows_p=[dict(before='DRAFT=ROOT/"draft"',after='DRAFT=ROOT/"draft-v3"',count=1),dict(before='OUT=ROOT/"package-v2"',after='OUT=ROOT/"package-v3"',count=1)]
for row in rows_p:assert text.count(row['before'])==1;text=text.replace(row['before'],row['after'])
prep_new=text.encode();prep_inverse=changes(prep_old,prep_new,rows_p);save(ROOT/'prepare_v3.py',prep_new)
for b in (check_new,prep_new):ast.parse(b)
save(ROOT/'H-request-profile-v3-inverses.json',enc(dict(schema='heptatorch.joint3838.actual-request-four-key.whole-inverses.v1',source_evidence_template=e_inverse,source_checker=check_inverse,generator=prep_inverse,actual_request=wants,original3837_parent_unchanged=True,original_source_and_native_budgets_unchanged=True,physical_qualification_pending=True)))
print(json.dumps(dict(status='PREPARED_ACTUAL_FOUR_KEY_REQUEST_SUCCESSOR_ONLY',source_profile=pin(e_new),source_checker=pin(check_new),generator=pin(prep_new),request=wants),sort_keys=True))
