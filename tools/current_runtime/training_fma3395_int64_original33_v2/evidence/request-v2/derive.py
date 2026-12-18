import ast,hashlib,json
from pathlib import Path
ROOT=Path('/tmp/HeptaTorch-I64-full35-next-v1');REPO=ROOT/'repository';REL='tools/current_runtime/training_fma3395_int64_original33_v2';P=REPO/REL
P.mkdir(parents=True,exist_ok=True);E=P/'evidence/request-v2';E.mkdir(parents=True,exist_ok=True)
enc=lambda x:(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
pin=lambda b:dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
req=json.loads((ROOT/'owner-tags/basis-source33-request-v1.json').read_bytes());payload=json.loads(req['stdin'])
files={Path(x['path']).name:x['content'].encode()for x in payload['files']}
original=files['run_source33.py'];text=original.decode();edits=[]
pins=json.loads((ROOT/'owner-tags/actual-v7-preparation-pins.json').read_bytes())
def change(label,a,b):
 global text
 assert text.count(a)==1 and a!=b and b not in text,label
 text=text.replace(a,b,1);edits.append(dict(label=label,original=a,derived=b,count=1))
change('independent original33 output identity','H=Path("/tmp/HeptaTorch-I64-full35-original33-source-v1")','H=Path("/tmp/HeptaTorch-I64-full35-original33-source-v2")')
change('new complete206 prepared tree preserves all prior stages','O=Path("/tmp/HeptaTorch-I64-full35-consumer-prepared-v6")','O=Path("/tmp/HeptaTorch-I64-full35-consumer-prepared-v7")')
change('same actual complete cold reader in independent result path','A=Path("/tmp/HeptaTorch-I64-full35-consumer-preparation-v6/actual-profile/admission.json")','A=Path("'+pins['admission']['path']+'")')
assert pins['admission']['size']==918886 and pins['admission']['sha256']=='50750530bd1681c79ddfd4facd9561a046af2d79c8cba50737efe85162132e89'
change('complete new preparation outer path','OUTER=Path("/tmp/HeptaTorch-I64-full35-consumer-preparation-v6/report.json")','OUTER=Path("'+pins['outer']['path']+'")')
change('fixed whole new preparation outer receipt','OUTER_PIN=dict(bytes=463039,sha256="a9558465d1b40e310762815aa3b73f216b0f3ad69f2eb93946b3d4dbfd17e807")','OUTER_PIN=dict(bytes='+str(pins['outer']['size'])+',sha256="'+pins['outer']['sha256']+'")')
change('fixed entire206 preparation and all complete inverses','PREPARATION_PIN=dict(bytes=1927041,sha256="8ba213a81ff095bc89497699fb41747272f113f52bcf68e7bed619598cf56f38")','PREPARATION_PIN=dict(bytes='+str(pins['preparation']['size'])+',sha256="'+pins['preparation']['sha256']+'")')
change('distinct attempt schema without changing source verdicts','schema="heptatorch.I64-fma3395.original33-source.actual.v1"','schema="heptatorch.I64-fma3395.original33-source.actual.v2"')
raw=text.encode();reverse=text
for row in reversed(edits):assert reverse.count(row['derived'])==1;reverse=reverse.replace(row['derived'],row['original'],1)
assert reverse.encode()==original
def funcs(b):
 lines=b.splitlines(keepends=True);return{n.name:b''.join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(b).body if isinstance(n,ast.FunctionDef)}
assert funcs(raw)==funcs(original)
compile(raw,'run_source33_v2.py','exec',dont_inherit=True,optimize=0)
proof=dict(schema='heptatorch.complete-original33-owner-tag-successor.v2',original=pin(original),derived=pin(raw),edits=edits,whole_original_recovered=True,all_original_function_bodies_unchanged=True,all33_35_16365_1124_1175_unchanged=True,original7200_7800_resources_unchanged=True,prior32_PASS_1_FAIL_preserved=True)
files['basis-source33-I64-v1.py']=original;files['run_source33.py']=raw;files['source33-tags-inverse.json']=enc(proof)
files['actual-preparation-pins.json']=(ROOT/'owner-tags/actual-v7-preparation-pins.json').read_bytes()
bootstrap=req['args'][-1];old_bootstrap=bootstrap;boot_edits=[]
def boot(label,a,b):
 global bootstrap
 assert bootstrap.count(a)==1 and a!=b and b not in bootstrap,label
 bootstrap=bootstrap.replace(a,b,1);boot_edits.append(dict(label=label,original=a,derived=b,count=1))
boot('execute complete previous layer against its exact whole basis','current=(root/p["script"]).read_bytes()','current=(pkg/"basis-source33-I64-v1.py").read_bytes()')
added='''inv2=json.loads((pkg/"source33-tags-inverse.json").read_bytes());candidate=(root/p["script"]).read_bytes()
assert len(current)==inv2["original"]["bytes"] and hashlib.sha256(current).hexdigest()==inv2["original"]["sha256"]
assert len(candidate)==inv2["derived"]["bytes"] and hashlib.sha256(candidate).hexdigest()==inv2["derived"]["sha256"]
x=current.decode()
for edit in inv2["edits"]:
 assert edit["count"]==1 and x.count(edit["original"])==1;x=x.replace(edit["original"],edit["derived"],1)
assert x.encode()==candidate
for edit in reversed(inv2["edits"]):
 assert x.count(edit["derived"])==1;x=x.replace(edit["derived"],edit["original"],1)
assert x.encode()==current
ast.parse(candidate)
'''
boot('append complete new third inverse before unchanged original33 execution','runpy.run_path(str(root/p["script"]),run_name="__main__")',added+'runpy.run_path(str(root/p["script"]),run_name="__main__")')
reverse=bootstrap
for row in reversed(boot_edits):assert reverse.count(row['derived'])==1;reverse=reverse.replace(row['derived'],row['original'],1)
assert reverse==old_bootstrap;compile(bootstrap,'bootstrap_v2.py','exec',dont_inherit=True,optimize=0)
files['basis-bootstrap-I64-v1.py']=old_bootstrap.encode();files['bootstrap.py']=bootstrap.encode();files['bootstrap-tags-inverse.json']=enc(dict(original=pin(old_bootstrap.encode()),derived=pin(bootstrap.encode()),edits=boot_edits,whole_original_recovered=True,all_unknown_fences_and_absence_checks_unchanged=True))
for name,b in files.items():(P/name).write_bytes(b);(P/name).chmod(0o644)
payload['root']='/tmp/HeptaTorch-I64-full35-original33-source-code-v2/repository';payload['script']=REL+'/run_source33.py';payload['files']=[dict(path=REL+'/'+name,content=b.decode(),**pin(b))for name,b in sorted(files.items())]
req['args'][-1]=bootstrap;req['stdin']=enc(payload).decode();req['idempotency_key']='heptatorch-I64-full35-all-original33-source-v2-20261216'
assert(req['timeout_seconds'],req['memory_max_bytes'],req['cpu_quota_percent'],req['nice'])==(7800,3221225472,200,10)
for name,b in [('request.json',enc(req)),('derive.py',Path(__file__).read_bytes()),('source-check.json',enc(dict(status='PASS_COMPLETE_THREE_LAYER_INVERSE_SOURCE_ONLY',controller=pin(raw),bootstrap=pin(bootstrap.encode()),original_helpers_equal=True,all33_pending=True)))]:
 (E/name).write_bytes(b);(E/name).chmod(0o644)
print(json.dumps(dict(files=len(files)+3,request=pin(enc(req)),controller=pin(raw),bootstrap=pin(bootstrap.encode())),sort_keys=True))
