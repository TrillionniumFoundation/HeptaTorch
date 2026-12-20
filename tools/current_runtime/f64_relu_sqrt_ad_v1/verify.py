"""Read all publication bytes, restore control originals and check exact HIA inverses."""
import argparse,base64,hashlib,io,json,math,re,stat,struct,tarfile,zlib
from pathlib import Path
BASIS='108770d918418be66e5fc09314c664cba33ea80ee02ccd41b54c55c60e17ff3e'
SOURCE='049e3e2570bd6379335be80c2a37f70291e920fe01f5afe9b643c829707b05d1'
IMAGE='ffb9a927c99e05d05262207268f19c41eeb57d051682e67749184c58e1958be3'
REMOTE='/var/tmp/HeptaTorch-f64-unary-seven-compat-v1'
NAMES=['halfgraph2914_previous_unary','f64ad_compute','f64mmad2806_previous_f64ad_node_valid','f64mmad2806_previous_f64ad_vjp_word','typedclone2711_previous_tensor_row_release']
LIMITS={'source_bytes':1048576,'object_bytes':1048576,'functions':256,'blocks':2560,'blocks_per_function':256,'instructions':8192,'parameters':16,'results':3,'objects':64,'link_bytes':33554432,'image_bytes':16777216,'stack_path_bytes':8384512,'stack_bytes':8388608,'stack_reserve_bytes':4096}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def identity(path):
 assert not path.is_symlink();s=path.stat();assert stat.S_ISREG(s.st_mode)
 return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--package',type=Path,default=Path(__file__).resolve().parent);p.add_argument('--basis-source',type=Path);p.add_argument('--restore',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args();assert not a.output.exists();root=a.package.resolve();before={}
 def read(name):
  rel=Path(name);assert not rel.is_absolute() and '..' not in rel.parts
  path=root/rel;physical=identity(path);raw=path.read_bytes();assert identity(path)==physical;before[str(path)]=physical;return raw
 manifest=json.loads(read('publication-manifest.json'));paths=[r['path'] for r in manifest['files']];assert len(paths)==len(set(paths))
 for row in manifest['files']:
  raw=read(row['path']);assert len(raw)==row['bytes'] and sha(raw)==row['sha256'];assert hashlib.sha1(('blob '+str(len(raw))+'\0').encode()+raw).hexdigest()==row['git_blob']
 index=json.loads(read('evidence/control-records/index.json'));encoded=b''
 for row in index['parts']:
  raw=read('evidence/control-records/'+row['path']);assert len(raw)==row['bytes'] and sha(raw)==row['sha256'];assert raw.endswith(b'\n') and not raw.endswith(b'\n\n');encoded+=raw[:-1]
 compressed=base64.b64decode(encoded,validate=True);assert len(compressed)==index['gzip']['bytes'] and sha(compressed)==index['gzip']['sha256']
 dec=zlib.decompressobj(31);archive=dec.decompress(compressed)+dec.flush();assert dec.eof and not dec.unused_data and not dec.unconsumed_tail
 assert len(archive)==index['tar']['bytes'] and sha(archive)==index['tar']['sha256'];rows=index['members'];assert len(rows)==index['member_count']==174
 assert sum(r['bytes'] for r in rows)==index['member_bytes']==3231159;assert len({r['path'] for r in rows})==len(rows);records={};restored=[]
 if a.restore is not None:a.restore.mkdir(parents=True,exist_ok=False)
 with tarfile.open(fileobj=io.BytesIO(archive),mode='r:') as tf:
  members=tf.getmembers();assert [m.name for m in members]==[r['member'] for r in rows]
  for m,row in zip(members,rows):
   assert m.isfile() and not m.linkname and m.size==row['bytes'] and m.mode==row['mode'];raw=tf.extractfile(m).read();assert len(raw)==row['bytes'] and sha(raw)==row['sha256'];records[row['path']]=raw
   if a.restore is not None:
    rel=Path(row['member']);assert not rel.is_absolute() and '..' not in rel.parts;path=a.restore/rel;path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:f.write(raw)
    path.chmod(row['mode']);assert path.read_bytes()==raw and stat.S_IMODE(path.stat().st_mode)==row['mode'];restored.append(dict(member=row['member'],original_path=row['path'],bytes=len(raw),sha256=sha(raw),fresh_physical=identity(path)))
 def report(relative):return json.loads(records[REMOTE+'/'+relative])
 spec=json.loads(read('delta-v3/source-change.json'));assert spec['basis_source_sha256']==BASIS and spec['result_source_sha256']==SOURCE
 assert [r['function'] for r in spec['changes']]==NAMES and spec['added_functions']==0 and spec['additions']==[] and spec['projected_functions']==3757;pairs=[]
 for row in spec['changes']:
  old=read('delta-v3/'+row['before']['path']);new=read('delta-v3/'+row['after']['path'])
  for raw,key in [(old,'before'),(new,'after')]:assert len(raw)==row[key]['bytes'] and sha(raw)==row[key]['sha256']
  value=old.decode();edits=[e for e in spec['text_edits'] if e['function']==row['function']]
  for e in edits:assert value.count(e['old'])==1;value=value.replace(e['old'],e['new'])
  assert value.encode()==new
  for e in reversed(edits):assert value.count(e['new'])==1;value=value.replace(e['new'],e['old'])
  assert value.encode()==old;pairs.append((old,new))
 inverse_recomputed=False
 if a.basis_source is not None:
  physical=identity(a.basis_source);basis=a.basis_source.read_bytes();assert sha(basis)==BASIS;candidate=basis
  for old,new in pairs:assert candidate.count(old)==1;candidate=candidate.replace(old,new)
  assert sha(candidate)==SOURCE and len(candidate)==spec['result_source_bytes'];assert len(re.findall(rb'^fn ',candidate,re.M))==3757;inverse=candidate
  for old,new in reversed(pairs):assert inverse.count(new)==1;inverse=inverse.replace(new,old)
  assert inverse==basis and identity(a.basis_source)==physical;inverse_recomputed=True
 material=report('successor-v3/actual-v1/candidate/tools/current_runtime/source/materialization.json')
 assert material['status']=='PASS_COMPLETE_SOURCE_CHECK_ONLY' and material['complete_source_inverse'] and material['complete_unit_inverses'] and material['complete_module_relocation_inverses'] and material['all_inputs_unchanged']
 assert material['external_calls']==32553 and material['baseline_external_calls']==32547 and material['external_call_limit']==32768 and material['limits']==LIMITS
 assert material['changed_functions']==NAMES and material['added_functions']==0
 assert material['module_moves']==[['f64ad_compute','scan3920v1_05','scan3920v1_07'],['native_f64_sqrt_word','scan3920v1_07','scan3920v1_05']]
 build=report('successor-v3/actual-v1/native-first/build.json');source_manifest=report('successor-v3/actual-v1/candidate/tools/current_runtime/source/manifest.json')
 assert build['status']=='PASS_NATIVE_BUILD_ONLY' and build['source_sha256']==SOURCE and build['native_sha256']==IMAGE and build['native_bytes']==13869056
 assert build['limits']==LIMITS and not build['objects_reused'] and build['all_inputs_unchanged'];assert len(build['units'])==31 and len(build['processes'])==32
 assert all(p['exit_code']==0 and p['stdout_EOF'] and p['stderr_EOF'] and p['stderr_bytes']==0 for p in build['processes'])
 assert {u['name']:u['source_sha256'] for u in build['units']}=={u['name']:u['sha256'] for u in source_manifest['units']};tests={}
 for name,n in [('unary7',7),('layout4',4),('mean41',41),('extra6',6),('regressions168',168)]:
  r=report('successor-v3/actual-v1/'+name+'/report.json');assert r['status']=='PASS' and r['passed']==r['total']==n;tests[name]=r
 baseline=report('native/report.json');oracle=report('torch/report.json');assert baseline['status']=='FAIL' and baseline['passed']==5 and baseline['total']==7
 assert oracle['status']=='PASS' and oracle['passed']==oracle['total']==7 and oracle['torch_version']=='2.15.0+cpu' and oracle['torch_git_version']=='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e'
 comparisons=[]
 for expected,actual in zip(oracle['cases'],tests['unary7']['cases']):
  assert expected['name']==actual['name'] and len(expected['observations'])==len(actual['observations'])
  for eo,ao in zip(expected['observations'],actual['observations']):
   assert {k:v for k,v in eo.items() if k!='data_hex'}=={k:v for k,v in ao.items() if k!='data_hex'}
   eb=bytes.fromhex(eo['data_hex']);ab=bytes.fromhex(ao['data_hex']);assert len(eb)==len(ab) and len(eb)%8==0;exact=eb==ab
   for i in range(0,len(eb),8):
    e=struct.unpack('<d',eb[i:i+8])[0];v=struct.unpack('<d',ab[i:i+8])[0];assert math.isfinite(e) and math.isfinite(v) and math.isclose(e,v,rel_tol=2e-14,abs_tol=2e-15)
    if e==v==0.0:assert eb[i:i+8]==ab[i:i+8]
   if eo['label']=='retained-output-gradient':assert exact
   comparisons.append(dict(case=actual['name'],observation=ao['label'],bytes=len(ab),exact_bytes=exact))
 assert len(comparisons)==28
 controller=report('successor-v3/report.json');assert controller['status']=='PASS_FINITE_COLD_AND_226_TESTS' and controller['all_inputs_physically_unchanged'] and controller['all_parent_inputs_physically_unchanged'] and controller['input_count']==93
 assert report('successor-v2/actual-v1/native-first/build.json')['status']=='FAIL'
 assert b'cyclic module imports' in records[REMOTE+'/successor-v1/actual-v1/processes/materialize/stderr.bin']
 assert all(identity(Path(path))==physical for path,physical in before.items())
 result=dict(status='PASS_COMPLETE_SOURCE_AND_FINITE_OBSERVATIONS',public_files=len(manifest['files'])+1,control_members=174,control_bytes=3231159,five_complete_body_inverses=True,whole_source_inverse_recomputed=inverse_recomputed,whole_unit_and_module_inverses_recorded=True,external_calls=32553,original_limits_unchanged=True,actual_cold_tools=32,actual_native_tests=226,actual_torch_cases=7,torch_native_observation_comparison=comparisons,all_public_inputs_physically_unchanged=True,restored=restored,complete_native_products_and_session_originals_transfer_pending=True,independent_ieee_lifecycle_matrix_pending=True,source33_qualified=False,original35_qualified=False,default_qualified=False,global_ownership_qualified=False,full_pytorch_rewrite_complete=False)
 with a.output.open('x') as f:f.write(json.dumps(result,indent=2,sort_keys=True)+'\n')
 print(json.dumps({k:v for k,v in result.items() if k not in ['restored','torch_native_observation_comparison']},sort_keys=True))
if __name__=='__main__':main()
