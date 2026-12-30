"""Derive an isolated original-budget source materialization, without H execution."""
from pathlib import Path
import ast,copy,hashlib,json,runpy
W=Path(__file__).resolve().parent
P=W.parent.parent/'precision-logical-not-v1'
U=W.parent/'unified-acceptance-next-v1/original'
N=W.parent/'materialization-v2-actual'
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
def need(ok,msg):
 if not ok:raise ValueError(msg)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():need(p.read_bytes()==b,'create-only local identity '+str(p))
 else:
  with p.open('xb')as f:f.write(b)
def recover():
 u=runpy.run_path(str(U/'UNIFIED_MATERIALIZE_SOURCE110.py'));packet=json.loads((U/'UNIFIED_MATERIALIZER_PACKET.json').read_bytes());cache={}
 def add(e,b):
  need(pin(b)=={k:e[k]for k in('bytes','sha256')},'exact recovered input '+e['path']);cache[e['path']]=b
 for key,p in [('source_index',N/'SOURCE_INDEX.json'),('origin_index',U/'NUMERIC_ORIGIN_SOURCE_INDEX.json'),('member_map',U/'NUMERIC_MEMBER_PATH_MAP.json'),('parent_materialization',N/'REPORT.json'),('parent_source_relation',U/'NUMERIC_COMPLETE110_SOURCE_RELATION.json')]:add(u['FROZEN'][key],p.read_bytes())
 old=json.loads(cache[u['FROZEN']['source_index']['path']]);cp=json.loads(packet['patch_inverse_utf8'])
 for g,d,count in u['GROUPS']:
  for n,e in old[g].items():
   b=cp['original_utf8'].encode()if(g,n)==('client14','heptatorch/_tensor.py')else(P/'inputs/current110'/d/n).read_bytes();add(e,b)
 def read(e):
  b=cache[e['path']];need(pin(b)=={k:e[k]for k in('bytes','sha256')},'entire recovered read');return b
 files,proof=u['derive'](read,packet)
 need({n:pin(b)for n,b in files.items()}==u['EXPECTED_OUTPUTS'],'all120 prior prepared outputs exact')
 root=u['FROZEN']['output']
 for n,b in files.items():add(dict(path=root+'/'+n,**pin(b)),b)
 report=(U/'UNIFIED_SOURCE_REPORT.actual.json').read_bytes();add(dict(path=root+'/REPORT.json',**pin(report)),report)
 return files,json.loads(report),cache,read
def main():
 original=(U/'NUMERIC_MATERIALIZE_SOURCE110.py').read_bytes();put(W/'original/ORIGINAL_MATERIALIZE_SOURCE110.py',original)
 old=runpy.run_path(str(U/'NUMERIC_MATERIALIZE_SOURCE110.py'))
 ufiles,parent,cache,read=recover()
 for n,b in ufiles.items():
  if not n.startswith('candidate/'):put(W/'original/unified-parent'/n,b)
 put(W/'original/UNIFIED_SOURCE_REPORT.actual.json',(U/'UNIFIED_SOURCE_REPORT.actual.json').read_bytes())
 patch_raw=(P/'prepared/PATCH_WITH_WHOLE_INVERSES.json').read_bytes();pr_raw=(P/'prepared/COMPLETE110_RELATION.json').read_bytes()
 need(pin(patch_raw)==dict(bytes=76100,sha256='d4a15248a2af7d9d7266cb4b4405c50440eace9c2f4f82fb08e5254debd89dcb'),'frozen exact logical-not patch')
 need(pin(pr_raw)==dict(bytes=131123,sha256='d2f715a2dad9da35d7cd0859c911aa373f73dac102b445cc99728cf8767dc757'),'frozen original complete110 proof')
 put(W/'original/PATCH_WITH_WHOLE_INVERSES.json',patch_raw);put(W/'original/ORIGINAL_PREPARED110_RELATION.json',pr_raw)
 oldidx=json.loads(ufiles['SOURCE_INDEX.prepared.json'])
 q=dict(schema='r54.logical-not.complete110-materialization-request.v1',parent=H,output=H+'/r54-logical-not-source110-v1',staging=H+'/r54-logical-not-source110-v1.staging',
  source_index=parent['source_index'],origin_index=parent['origin_index'],member_map=parent['member_path_map'],parent_materialization=dict(path=H+'/r54-unified-matching-copy-phase64-source110-v1/REPORT.json',**pin((U/'UNIFIED_SOURCE_REPORT.actual.json').read_bytes())),parent_source_relation=parent['derivation'],
  index_keys=sorted(oldidx),limits=oldidx['limits'],counts={k:oldidx[k]for k in('functions','blocks','instructions','unit_count','external_calls')},
  after_counts=dict(functions=4470,blocks=44363,instructions=211338),after_external_calls=26479,builder=old['FROZEN']['builder'],patch=pin(patch_raw),prepared_relation=pin(pr_raw))
 packet=dict(request=q,patch_utf8=patch_raw.decode(),prepared_relation_utf8=pr_raw.decode());packet_raw=enc(packet)
 need(len(packet_raw)<=1048576,'original one-MiB packet bound');put(W/'prepared/PACKET.json',packet_raw);put(W/'prepared/REQUEST.json',enc(q))
 source=original;steps=[]
 def edit(a,b):
  nonlocal source
  if isinstance(a,str):a=a.encode()
  if isinstance(b,str):b=b.encode()
  need(a!=b and source.count(a)==1,'one exact controller edit');at=source.index(a);before=source;source=source[:at]+b+source[at+len(a):]
  steps.append(dict(offset=at,before=a.decode(),after=b.decode(),whole_before=pin(before),whole_after=pin(source)))
 text=source.decode();a=text[text.index('def derive('):text.index('\nclass Reader:')];edit(a,(W/'LOGICAL_NOT_DERIVE.py').read_text().rstrip()+'\n')
 edit('all114 inputs contain exact110 original members','all115 inputs contain exact110 original members')
 edit('r54.copy-entry-phase64.complete110-materialization-handoff.v1','r54.logical-not.complete110-materialization-handoff.v1')
 edit('source_members=110,changed_members=6,full_SOURCE_admission=None','source_members=110,changed_members=3,full_SOURCE_admission=None')
 frozen=next(l for l in source.decode().splitlines(keepends=True)if l.startswith('FROZEN='));edit(frozen,'FROZEN=json.loads('+repr(json.dumps(q,separators=(',',':'),sort_keys=True))+')\n')
 pp=next(l for l in source.decode().splitlines(keepends=True)if l.startswith('PACKET_PIN='));edit(pp,'PACKET_PIN='+repr(pin(packet_raw))+'\n')
 ns={'__name__':'logical_not_source_materializer'};exec(compile(source,'MATERIALIZE_LOGICAL_NOT_SOURCE110.py','exec'),ns)
 files,proof=ns['derive'](read,packet)
 for n,b in files.items():
  if n.startswith('candidate/'):
   need((P/'candidate'/n[len('candidate/'):]).read_bytes()==b,'exact full candidate relation '+n)
  else:put(W/'prepared/expected'/n,b)
 output_pins={n:pin(b)for n,b in sorted(files.items())}
 eo=next(l for l in source.decode().splitlines(keepends=True)if l.startswith('EXPECTED_OUTPUTS='));edit(eo,'EXPECTED_OUTPUTS=json.loads('+repr(json.dumps(output_pins,separators=(',',':'),sort_keys=True))+')\n')
 ast.parse(source);compile(source,'MATERIALIZE_LOGICAL_NOT_SOURCE110.py','exec')
 put(W/'prepared/MATERIALIZE_LOGICAL_NOT_SOURCE110.py',source)
 inverse=dict(schema='r54.logical-not.materializer-whole-inverse.v1',before=dict(**pin(original),whole_utf8=original.decode()),after=dict(**pin(source),whole_utf8=source.decode()),edits=steps)
 need(ns['inverse'](inverse,source)['edits']==7,'all7 controller changes fully reversible');put(W/'prepared/MATERIALIZER_WHOLE_INVERSE.json',enc(inverse))
 helpers=['need','pin','unique','parse','ordinary','fsync_dir','ident','whole','inverse','encoded','row','relative','metadata_inverse','Reader','write','publish','closed_tree']
 def bodies(b):
  s=b.decode();t=ast.parse(s);return {n.name:ast.get_source_segment(s,n)for n in t.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 aa,bb=bodies(original),bodies(source);need(all(aa[n]==bb[n]for n in helpers),'all17 original helpers identical')
 put(W/'prepared/LOCAL_DERIVATION.json',enc(dict(status='PASS_LOCAL_COMPLETE110_ORIGINAL64_SOURCE_DERIVATION_ONLY',controller=pin(source),packet=pin(packet_raw),whole_inverse_edits=7,helpers_equal=helpers,complete_outputs=output_pins,proof=proof,H_processes=0,native_qualified=None,source_qualified=None)))
 print(json.dumps(dict(status='PASS_LOCAL_LOGICAL_NOT_MATERIALIZER',controller=pin(source),packet=pin(packet_raw),outputs=len(files),source_index=proof['source_index'],counts=proof['after_counts'],external_calls=proof['complete64_external_calls']),sort_keys=True))
if __name__=='__main__':main()
