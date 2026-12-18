#!/usr/bin/env python3
"""Freeze a separate Half gate on an actually identified native image."""
import argparse,ast,hashlib,json,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OLD=Path('/dev/shm/heptatorch-empty2934-regression-c10d-v2')
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 p.add_argument('--output',type=Path,required=True)
 for n in ('native-sha256','binder-sha256','binder-status'):p.add_argument('--'+n,required=True)
 for n in ('native-bytes','binder-bytes'):p.add_argument('--'+n,type=int,required=True)
 a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False);proof={}
 def derive(original,edits,name):
  source=original.decode();rows=[]
  for before,after,count in edits:
   assert source.count(before)==count,(name,before,source.count(before),count)
   source=source.replace(before,after);rows.append(dict(before=before,after=after,count=count))
  restored=source
  for row in reversed(rows):
   assert restored.count(row['after'])==row['count'],(name,row['after'])
   restored=restored.replace(row['after'],row['before'])
  assert restored.encode()==original
  ast.parse(source);compile(source,name,'exec',dont_inherit=True,optimize=0)
  proof[name]=dict(original=dict(bytes=len(original),sha256=sha(original)),candidate=dict(bytes=len(source.encode()),sha256=sha(source.encode())),edits=rows,whole_original_inverse=True)
  return source
 assert all(len(x)==64 and set(x)<=set('0123456789abcdef')for x in (a.native_sha256,a.binder_sha256))
 assert a.native_bytes>0 and a.binder_bytes>0 and a.binder_status.startswith('PASS_COMPLETE_')
 original=(OLD/'fixture/empty_views.py').read_bytes()
 refs=" 'references/reference228.json':(1376346,'021f97ed26243a0af2bf11f58c80c6934ea265df2bdcfe7f19f61ff0c22cdf4f'),\n 'references/reference120.json':(2720361,'a3f65a62a1c13db1ab55b349e93128d5a2c523a3c020f81bb0ee08ac8eda3a97')"
 edits=[
 ('Complete 348-case empty-view gate','Complete Half 348-case empty-view gate',1),
 ('The two immutable reference reports\nare inputs','The complete immutable actual Half reference report\nis an input',1),
 ("NATIVE_SHA256='1e477a19ae7a4b183081e97b2325af12518c7392430403117820226b9f8ceda7'",'NATIVE_SHA256='+repr(a.native_sha256),1),
 (refs," 'references/reference348.json.gz':(77635,'42ca46a890c8c72d6144117db5115b31dae5d80e81eb0999ec4d3942b5dc7ee8')",1),
 ("  report=json.loads((HERE/'references'/('reference%d.json'%population)).read_bytes())", "  raw=gzip.decompress((HERE/'references/reference348.json.gz').read_bytes())\n  need(pin(raw)==dict(bytes=6561321,sha256='c23663e17d15e0e2574e184c1ab132412f8d657f345956dc6bba7fe70cab5972'),'entire actual Half report and gzip CRC/EOF')\n  report=json.loads(raw)",1),
 ("expected_status='PASS_FIXED_TORCH_BF16_EMPTY_'+('VIEW'if population==228 else'NOD')+'_BOUNDARY_DIAGNOSTICS_ONLY'","expected_status='PASS_FIXED_TORCH_F16_EMPTY348_OBSERVATIONS_ONLY'",1),
 ("report['cases_count']==len(report['cases'])==population","report['cases_count']==len(report['cases'])==348",1),
 ("for index,row in enumerate(report['cases']):","for index,row in enumerate(report['cases'][:228] if population==228 else report['cases'][228:]):",1),
 ("id='reference%d-row%03d'","id='f16-reference%d-row%03d'",1),
 ("case=dict(id=planned['id'],dtype=6)","case=dict(id=planned['id'],dtype=5)",1),
 ("g=raw_geometry(6,empty['shape']","g=raw_geometry(5,empty['shape']",1),
 ('bytes=11116544,sha256=NATIVE_SHA256','bytes='+str(a.native_bytes)+',sha256=NATIVE_SHA256',1),
 ('independently bound native2934 image','independently bound native2939 image',1),
 ('heptatorch.empty-view2934.fixed-reference-native.v1','heptatorch.f16-empty-view2939.fixed-reference-native.v1',1),
 ("    physical_words(row[key],shape,geometry['stride'],0,row['size'])","    actual_physical=row['first_grad_physical_words' if key=='first_backward_words' else 'second_grad_physical_words']\n    need(physical_words(row[key],shape,geometry['stride'],0,row['size'])==actual_physical,'all actual Half physical gradient words')",1)]
 fixture=a.output/'fixture';fixture.mkdir()
 (fixture/'empty_views.py').write_text(derive(original,edits,'fixture/empty_views.py'))
 for name in ('special4_original.py','source/owner_client.py','source/protocol.py','source/owner_memory.py'):
  target=fixture/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(OLD/'fixture'/name,target)
 (fixture/'references').mkdir();shutil.copyfile(ROOT/'report.json.gz',fixture/'references/reference348.json.gz')
 wrapper=(OLD/'run_bound.py').read_bytes()
 edits=[('Bind the whole original2934 cold build','Bind the whole actual2939 cold build',1),
 ('be3b4ba70890775daaf2fb523401b572fb66cf3f8145e66642b92b3fe5f452ac',a.binder_sha256,1),
 ('1e477a19ae7a4b183081e97b2325af12518c7392430403117820226b9f8ceda7',a.native_sha256,1),
 ('bytes=8957,sha256=BINDER_SHA','bytes='+str(a.binder_bytes)+',sha256=BINDER_SHA',2),
 ('bytes=11116544,sha256=NATIVE_SHA','bytes='+str(a.native_bytes)+',sha256=NATIVE_SHA',2),
 ('PASS_COMPLETE_BF16_ACCUM_LAYOUT2934_BUILD_BINDING',a.binder_status,1)]
 (a.output/'run_bound.py').write_text(derive(wrapper,edits,'run_bound.py'))
 (a.output/'basis').mkdir();(a.output/'basis/empty_views.py').write_bytes(original);(a.output/'basis/run_bound.py').write_bytes(wrapper)
 for path in a.output.rglob('*'):
  if path.is_file():path.chmod(0o644)
 report=dict(schema='heptatorch.f16-empty348.native-fixture-source.v1',source_inverses=proof,
  native=dict(bytes=a.native_bytes,sha256=a.native_sha256),binder=dict(bytes=a.binder_bytes,sha256=a.binder_sha256,status=a.binder_status),
  unchanged_original_deadlines=dict(debug24=1200,full348=3600),unchanged_disk_floor_bytes=20*(1<<30),
  full_cases=348,debug_cases=24,full_backward_calls=696,Torch_executed=False,native_executed=False,
  files={p.relative_to(a.output).as_posix():dict(bytes=p.stat().st_size,sha256=sha(p.read_bytes()),mode=p.stat().st_mode&0o777)for p in sorted(a.output.rglob('*'))if p.is_file()})
 (a.output/'source-inverse.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
 print(json.dumps(dict(status='PREPARED_SEPARATE_HALF348_NATIVE_FIXTURE_AND_WHOLE_INVERSES',files=len(report['files']),native=report['native'])))

if __name__=='__main__':main()
