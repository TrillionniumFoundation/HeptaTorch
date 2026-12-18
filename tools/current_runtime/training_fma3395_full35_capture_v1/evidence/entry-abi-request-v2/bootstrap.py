import hashlib,json,os,pathlib,sys,urllib.request
p=json.load(sys.stdin);t=p['prior_terminal'];assert t['job_id']=='1a28a0d00d7-774e-5e2e' and t['state']=='failed' and t['exit_code']==1 and t['output_complete'] is True and t['output_durable'] is True;root=pathlib.Path(p['source_root']);assert root.is_absolute() and not root.exists();root.mkdir()
for row in p['files']:
 url='https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/'+p['ref']+'/'+row['path']
 with urllib.request.urlopen(url,timeout=45) as r: raw=r.read(row['bytes']+1)
 assert len(raw)==row['bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256']
 dest=root/row['name'];assert not dest.exists()
 with dest.open('xb') as f:f.write(raw)
 os.chmod(dest,0o600);assert dest.read_bytes()==raw
(root/'bootstrap-input.json').write_text(json.dumps(p,sort_keys=True,indent=2)+'\n')
argv=[sys.executable,'-I','-S','-B',str(root/'build_actual_entry_abi.py'),'--basis',str(root/'basis-entry-abi-audit.py'),'--base-profile',str(root/'basis-profile.json'),'--cold',p['cold'],'--output',p['output']]
os.execv(sys.executable,argv)
