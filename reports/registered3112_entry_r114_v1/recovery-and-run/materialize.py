from pathlib import Path
import json,hashlib,shutil,ast
IN=Path('/workspace/scratch/26f138161a0c/registered3112-r114-inputs');ROOT=Path('/tmp/heptatorch-root-registered3112-r114-v1');REPO=ROOT/'repository'
DONOR=Path('/workspace/library-files/HeptaTorch_work_6bd16b57/HeptaTorch')
ROOT.mkdir(exist_ok=False);shutil.copytree('/tmp/heptatorch-root-r113-unified3112-restored/repository',REPO)
p=json.loads((IN/'recovery-packet.json').read_bytes());rows=[]
for rel,sha in p['lock']['files'].items():
    q=REPO/rel
    if q.exists() and hashlib.sha256(q.read_bytes()).hexdigest()==sha:
        origin='complete-599-library-recovery';raw=q.read_bytes()
    elif rel in p['contents']:
        origin='whole-pinned-Git-read';raw=p['contents'][rel].encode()
    else:
        origin='read-only-verified-donor';raw=(DONOR/rel).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==sha,rel
    if q.exists():assert q.read_bytes()==raw,rel
    else:q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(raw)
    rows.append(dict(path=rel,sha256=sha,bytes=len(raw),origin=origin))
for name in ['typed_training2908_v1','clone_view2774_v1']:
    sub=Path('tools/current_runtime')/name;index=json.loads((REPO/sub/'source-index.json').read_bytes());parts=[]
    for item in index['parts']:
        rel=sub/item['path'];raw=(DONOR/rel).read_bytes();assert len(raw)==item['bytes'] and hashlib.sha256(raw).hexdigest()==item['sha256']
        q=REPO/rel;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(raw);parts.append(raw)
        rows.append(dict(path=rel.as_posix(),sha256=item['sha256'],bytes=len(raw),origin='whole-indexed-read-only-donor-part'))
    joined=b''.join(parts);assert {'bytes':len(joined),'sha256':hashlib.sha256(joined).hexdigest()}==index['source']
here=REPO/'tools/current_runtime/registered3112_v1';here.mkdir(exist_ok=False)
shutil.copy2(IN/'compose.py',here/'compose.py');shutil.copy2(IN/'basis-registry.py',ROOT/'basis-registry.py')
(ROOT/'recovery.json').write_text(json.dumps(dict(schema='heptatorch.registered3112.r114-exact-recovery.v1',files=rows,read_only_donor_not_modified=True,previous_r112_source_and_reports_lost_after_cloud_reset=True),sort_keys=True,indent=2)+'\n')
print(json.dumps({'status':'RECOVERED_COMPLETE_CHECKOUT_INPUTS','files':len(rows),'repository_files':sum(1 for q in REPO.rglob('*') if q.is_file())}),flush=True)
