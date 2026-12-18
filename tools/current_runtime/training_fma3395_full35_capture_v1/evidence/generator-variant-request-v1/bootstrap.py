import hashlib,json,os,pathlib,sys,urllib.request
p=json.load(sys.stdin);t=p['actual_abi_terminal'];assert t['job_id']=='1a28a11f3f6-774e-5e58' and t['state']=='succeeded' and t['exit_code']==0 and t['output_complete'] is True and t['output_durable'] is True
root=pathlib.Path(p['source_root']);assert root.is_absolute() and not root.exists();root.mkdir()
for row in p['files']:
 url='https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/'+p['ref']+'/'+row['path']
 with urllib.request.urlopen(url,timeout=45) as r:raw=r.read(row['bytes']+1)
 assert len(raw)==row['bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'];compile(raw,row['name'],'exec')
 dest=root/row['name'];assert not dest.exists()
 with dest.open('xb') as f:f.write(raw)
 os.chmod(dest,0o600);assert dest.read_bytes()==raw
(root/'bootstrap-input.json').write_text(json.dumps(p,sort_keys=True,indent=2)+'\n')
argv=[p['python'],'-I','-S','-B',str(root/'prepare_generator_variants.py'),'--basis',str(root/'basis-generator-variant-build.py'),'--common',str(root/'basis-generator-tools-common.py'),'--runtime-admission',str(root/'generator-runtime-admission.py'),'--candidate',p['candidate'],'--six-root',p['six_root'],'--cold',p['cold'],'--abi-root',p['abi_root'],'--output',p['output']]
os.execv(p['python'],argv)
