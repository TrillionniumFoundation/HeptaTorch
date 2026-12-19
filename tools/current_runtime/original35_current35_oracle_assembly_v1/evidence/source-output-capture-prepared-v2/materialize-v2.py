import hashlib,json,os,sys,ast
from pathlib import Path
R=Path('/var/tmp/HeptaTorch-current35-assembly-source-capture-H-v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated archive')
os.umask(0o022);files=json.loads(sys.stdin.buffer.read());index=files['source-index.json'].encode()
need(pin(index)==dict(bytes=1452,sha256='660964c7cde3d53fde5a30b9671931b17793e1cdd34b3fc7b6ad417dbe2f8ab2'),'complete fixed source-index');spec=json.loads(index);need(set(files)==set(spec['files'])|{'source-index.json'},'whole capture source population')
R.mkdir(parents=True,exist_ok=False)
for rel,body in files.items():
 p=Path(rel);need(not p.is_absolute()and'..'not in p.parts,'safe frozen source member');raw=body.encode()
 if rel!='source-index.json':need(pin(raw)==spec['files'][rel],'whole source identity')
 out=R/p;out.parent.mkdir(parents=True,exist_ok=True)
 with out.open('xb')as f:f.write(raw)
 out.chmod(0o644);need(out.read_bytes()==raw,'whole source written')
old=files['basis-capture.py'];current=files['capture.py'];recipe=json.loads(files['whole-source-inverse.json'])
need(hashlib.sha256(old.encode()).hexdigest()==recipe['original_sha256']and hashlib.sha256(current.encode()).hexdigest()==recipe['derived_sha256'],'both whole archive writers')
forward=old;reverse=current
for e in recipe['replacements']:
 need(forward.count(e['before'])==e['count'],'whole forward anchor');forward=forward.replace(e['before'],e['after'])
for e in reversed(recipe['replacements']):
 need(reverse.count(e['after'])==e['count'],'whole reverse anchor');reverse=reverse.replace(e['after'],e['before'])
need(forward==current and reverse==old,'whole archive writer exact two-way inverse')
audit=dict(process_attempts=0,Torch_import_attempts=0)
def hook(event,args):
 if event in('subprocess.Popen','os.system','os.posix_spawn','os.exec','os.spawn'):
  audit['process_attempts']+=1;raise ValueError('readonly source-output archive')
 if event=='import'and str(args[0]).split('.')[0]=='torch':
  audit['Torch_import_attempts']+=1;raise ValueError('no Torch in source-output archive')
sys.addaudithook(hook);exec(compile(ast.parse(current),str(R/'capture.py'),'exec',dont_inherit=True,optimize=0),dict(__name__='__main__',__file__=str(R/'capture.py')))
need(audit==dict(process_attempts=0,Torch_import_attempts=0),'no actual producer')
print(json.dumps(dict(status='PASS_COMPLETE_CURRENT35_SOURCE_OUTPUT_ARCHIVE',audit=audit),sort_keys=True),flush=True)
