"""Select complete scientific records; private operator originals stay in place."""
import gzip,hashlib,io,json,os,stat,sys,tarfile
from pathlib import Path,PurePosixPath

F=Path('/var/tmp/HeptaTorch-root-env6-axis-copy-mse-fusion-v1')
P=Path('/var/tmp/HeptaTorch-joint-publication-v1')
D=Path('/var/tmp/HeptaTorch-compat-mse-publication-v1/public-v2-entry-v1/core/restore')
L=Path('/var/tmp/HeptaTorch-root-env6-loadstate286-v1')
MSE_MANIFEST=(4683986,'fced2a23a7cc90059263f54741288dc81e1f6f2d592057a68ef7165dcd5bc153')
PHYS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
PRIVATE_TOKENS=(b'"audit_recorded"',b'"ssh_target"',b'"launch_nonce"',b'"request_fingerprint"',b'"remote_job_dir"')
EXCLUDED={
 'numeric-regressions163-v1/operator/private-transport-custody-v1.json':'complete private H transport SDK; selected scientific sources and failure streams exported separately',
 'numeric-regressions163-v1/custody-v1/private-seal-transport-v1.json.xz':'complete private H sealing SDK',
 'numeric-regressions163-v1/custody-v1/private-finalization-sdk-v1.json':'complete private H/Git finalization SDK',
 'numeric-regressions163-v1/custody-v1/complete-originals.tar.xz':'mixed private container; every public scientific member selected separately',
 'numeric-regressions163-v1/frozen-inputs-v1.tar.xz':'mixed input container includes private host launch request; individual scientific members retained',
 'numeric-regressions163-v1/work/required-regressions-v10r1/rng18/frozen/torch-request.json':'private H process launch request; complete scientific producer/cases/reference retained; offline replay does not consume this request',
}

def encoded(x):return (json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def physical(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1,str(p)
 return {k:str(getattr(s,k)) for k in PHYS}
def safe(s):
 q=PurePosixPath(s);assert s and str(q)==s and not q.is_absolute() and '\\' not in s
 assert all(x not in ('','.','..') for x in q.parts)
 return q
def put(p,b):
 if not isinstance(b,bytes):b=encoded(b)
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return pin(b)
def read(p):
 before=physical(p);b=p.read_bytes();assert physical(p)==before and len(b)==int(before['st_size'])
 return b,before
def public_content(name,b):
 # This is an explicit SDK leakage check, not a claim of a general secret scanner.
 if name.endswith(('.json','.jsonl')):
  assert not any(token in b for token in PRIVATE_TOKENS),('private SDK marker in candidate',name)
 if name.endswith(('.tar.xz','.tar.gz')):
  with tarfile.open(fileobj=io.BytesIO(b),mode='r:*') as t:
   seen=set()
   for m in t:
    assert m.isfile() and str(safe(m.name))==m.name and m.name not in seen
    seen.add(m.name);c=t.extractfile(m).read();assert len(c)==m.size
    assert not any(x in m.name for x in ('private-transport','private-seal','private-finalization','torch-request.json')),(name,m.name)
    if m.name.endswith(('.json','.jsonl')):assert not any(token in c for token in PRIVATE_TOKENS),(name,m.name)

def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 W=P/'scientific-v1';W.mkdir(exist_ok=False)
 put(P/'source/prepare_scientific_v1.py',sys.orig_argv[sys.orig_argv.index('-c')+1].encode())
 old=json.loads(gzip.decompress((P/'private/inventory-v1.json.gz').read_bytes()))
 assert old['root']==str(F) and len(old['rows'])==4576
 mr,mp=read(D/'manifest.json');assert (len(mr),pin(mr)['sha256'])==MSE_MANIFEST
 mse=json.loads(mr);assert len(mse['files'])==6125
 ancestor={};ancestor_rows={r['path']:r for r in mse['files']}
 for r in mse['files']:
  safe(r['path']);ancestor.setdefault(r['sha256'],r)
 selected=[];excluded=[];source_ledger=[];atoms={};paths=set();checked_ancestor={}
 atom_root=W/'atoms';atom_root.mkdir()
 def add(logical,p,expected=None,origin=None):
  assert str(safe(logical))==logical and logical not in paths;paths.add(logical)
  b,ph=read(p);info=pin(b);mode=stat.S_IMODE(int(ph['st_mode']))
  if expected is not None:
   assert info['bytes']==expected['bytes'] and info['sha256']==expected['sha256']
   assert mode==expected['mode']
  public_content(logical,b)
  if info['sha256'] in ancestor:
   ar=ancestor[info['sha256']];ap=D/'restored'/ar['path']
   if ar['path'] not in checked_ancestor:
    ab,aph=read(ap);assert pin(ab)=={k:ar[k] for k in ('bytes','sha256')}
    assert stat.S_IMODE(int(aph['st_mode']))==ar['mode']
    checked_ancestor[ar['path']]={'source':str(ap),'physical':aph,**pin(ab)}
   assert ap.read_bytes()==b
   recipe={'kind':'mse-record','path':ar['path'],'sha256':info['sha256']}
  else:
   key=info['sha256']
   if key not in atoms:put(atom_root/key,b);atoms[key]=len(b)
   else:assert (atom_root/key).read_bytes()==b
   recipe={'kind':'atom','sha256':key}
  row={'path':logical,'source':str(p),**info,'mode':mode,'physical':ph,'recipe':recipe}
  if origin is not None:row['ancestor_original_source']=origin
  selected.append(row);source_ledger.append({'source':str(p),'physical':ph,**info})
 for r in old['rows']:
  p=Path(r['path']);assert physical(p)==r['physical_decimal'],('F changed before selection',r['relative'])
  if r['relative'] in EXCLUDED:
   b,ph=read(p)
   excluded.append({'path':'fusion/'+r['relative'],'source':str(p),**pin(b),'mode':r['mode'],'reason':EXCLUDED[r['relative']],'original_retained_unchanged':True})
  else:add('fusion/'+r['relative'],p)
 assert set(EXCLUDED)=={r['path'].removeprefix('fusion/') for r in excluded}
 # Exact basis input closure required by the frozen source/products checker.
 hp=json.loads((F/'scan-independent-products-v2/inputs.json').read_bytes())
 if isinstance(hp,dict):
  for key in ('files','inputs','rows'):
   if key in hp and isinstance(hp[key],list):hp=hp[key];break
 assert isinstance(hp,list) and len(hp)==224
 basis=L/'primary-entry-v1/replay/basis/candidate';basis_count=0
 for row in hp:
  p=Path(row.get('path',row.get('source','')))
  try:rel=p.relative_to(basis)
  except ValueError:continue
  add('basis/'+rel.as_posix(),p);basis_count+=1
 assert basis_count==35
 # Complete scientific producer/reference closure for the three current-client suites.
 prefixes=('mse/frozen/source/','mse/frozen/plans/',
           'mse/reference/actual-v1/',
           'mse/current-client-composition-v1/candidate-v1/heptatorch/',
           'dependency/originals/task/source/',
           'dependency/originals/task/frozen-v1/',
           'dependency/originals/task/reference-v1/restored-originals/actual-v1/')
 exact={'mse/current-client-composition-v1/report.json'}
 extras=0
 for ar in mse['files']:
  if ar['path'] in exact or any(ar['path'].startswith(pre) for pre in prefixes):
   add('ancestors/'+ar['path'],D/'restored'/ar['path'],expected=ar,origin=ar['source']);extras+=1
 assert extras>150
 # Export exact scientific source/failure bytes from the private SDK envelope.
 priv=F/'numeric-regressions163-v1/operator/private-transport-custody-v1.json'
 raw,ph=read(priv);assert pin(raw)=={'bytes':61938,'sha256':'2272e0e18e00819a2521d0faa42df23f6c75cca23724731396e689b31bf7512d'}
 bundle=json.loads(raw);br={r['member']:r for r in bundle['rows']};deriv=[]
 extraction=W/'extracted-scientific';extraction.mkdir()
 for name in ('source/bootstrap_remote_v1.py','source/bootstrap_remote_v2.py','source/package_inputs_v1.py','source/prepare_input_copy_v1.py','source/seal_results_v1.py','operator/bootstrap-v2-derivation.json','input-package-report.json'):
  r=br[name];b=r['text'].encode();assert pin(b)=={k:r[k] for k in ('bytes','sha256')}
  q=extraction/name;put(q,b);add('numeric-bootstrap-history/'+name,q)
  deriv.append({'member':name,'source_envelope_sha256':pin(raw)['sha256'],**pin(b),'transform':'exact UTF-8 member bytes, no SDK wrapper'})
 def payload(name):
  row=br[name];b=row['text'].encode();assert pin(b)=={k:row[k] for k in ('bytes','sha256')}
  sdk=json.loads(b);return json.loads(sdk['content'][0]['text'])
 status=payload('operator/capture-status-v1.json');streams=payload('operator/capture-streams-v1.json')
 assert status['exit_code']==1 and status['state']=='failed' and status['output_complete'] and status['output_durable']
 for name in ('stdout','stderr'):
  s=streams[name];b=bytes.fromhex(s['bytes_hex']);assert b.decode()==s['text'] and s['eof'] and len(b)==s['size']==s['next_offset']
  q=extraction/('failed-bootstrap-'+name+'.bin');put(q,b);add('numeric-bootstrap-history/'+q.name,q)
 terminal={k:status[k] for k in ('state','exit_code','output_complete','output_durable','terminal_publication_confirmed','timed_out','cancelled')}
 terminal.update(stdout_EOF=True,stderr_EOF=True,stdout_bytes=0,stderr_bytes=353,native_dispatched=False,source_sdk_retained_private=True)
 q=extraction/'failed-bootstrap-terminal-public.json';put(q,terminal);add('numeric-bootstrap-history/'+q.name,q)
 put(W/'scientific-export-derivation.json',{'schema':'heptatorch.joint.scientific-export.v1','private_source':str(priv),'private_source_pin':pin(raw),'members':deriv,'failure_terminal':'Explicit field projection; private authentication/transport fields excluded','original_private_bytes_unchanged':physical(priv)==ph})
 for r in source_ledger:assert physical(Path(r['source']))==r['physical'],('selected input changed',r['source'])
 for r in checked_ancestor.values():assert physical(Path(r['source']))==r['physical']
 manifest={'schema':'heptatorch.axis-copy-mse.scientific-records.v1','source_root':str(F),'roots':{'fusion':str(F),'basis':str(basis)},
  'ancestor':{'namespace':'tools/current_runtime/nn_mse_loss_v1','tree':'184de26d862bb77100aa74f6753282579b2bbf21','manifest':dict(zip(('bytes','sha256'),MSE_MANIFEST)),'complete_files':6125,'complete_bytes':471284298},
  'files':selected,'excluded':excluded,'tool_private_sidecars':old['excluded'],'atoms':{'count':len(atoms),'bytes':sum(atoms.values()),'sha256':sorted(atoms)},
  'originals_unchanged':True,'all_scientific_members_complete':True,'private_SDK_containers_not_published':True,'native_Torch_compiler_executed':False}
 result=put(W/'manifest.json',manifest)
 put(W/'selection-report.json',{'status':'PASS_COMPLETE_SCIENTIFIC_SELECTION','files':len(selected),'bytes':sum(r['bytes'] for r in selected),'external_basis_files':basis_count,'ancestor_scientific_closure_files':extras,'excluded_private_files':len(excluded),'new_atoms':len(atoms),'new_atom_bytes':sum(atoms.values()),'manifest':result,'all_sources_unchanged':True,'native_Torch_compiler_executed':False})
 print(json.dumps({'status':'PASS_COMPLETE_SCIENTIFIC_SELECTION','files':len(selected),'bytes':sum(r['bytes'] for r in selected),'new_atoms':len(atoms),'new_atom_bytes':sum(atoms.values()),'manifest':result},sort_keys=True),flush=True)

if __name__=='__main__':main()
