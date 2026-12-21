"""Freeze public metadata and deterministic Git object plans after offline success."""
import hashlib,json,os,stat,sys
from pathlib import Path
P=Path('/var/tmp/HeptaTorch-joint-publication-v1');Q=P/'repository-v2/tools/current_runtime/axis_copy_mse_integration_v1';E=P/'public-entry-final-v1'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def raw(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,b):
    if not isinstance(b,bytes):b=raw(b)
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
    return pin(b)
def inspect(p):
    s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
    ph={k:str(getattr(s,k))for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')}
    b=p.read_bytes();t=p.lstat();assert ph=={k:str(getattr(t,k))for k in ph}
    mode='100755'if stat.S_IMODE(s.st_mode)&0o111 else '100644'
    return {'path':p.relative_to(Q).as_posix(),'source':str(p),**pin(b),'mode':mode,
      'git_oid':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),'physical':ph,
      'version':':'.join(ph[k]for k in ('st_dev','st_ino','st_size','st_mtime_ns','st_ctime_ns'))}
def main():
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    report=json.loads((E/'report.json').read_bytes());assert report['status']=='PASS_COMPLETE_PUBLIC_AXIS_COPY_MSE_INTEGRATION'
    assert (report['cases'],report['sessions'],report['frames'])==(471,472,54103)
    rr=report['published_entry_records'];assert rr['files']==7390 and rr['bytes']==383782892 and rr['all_logical_bytes_and_mode_metadata_verified']
    terminal=json.loads((P/'inputs/public-entry-final-v1-terminal-public.json').read_bytes())
    assert terminal['exit_code']==0 and terminal['stdout_EOF']and terminal['stderr_EOF']and terminal['stderr_bytes']==0
    save(Q/'records/final-public-entry-report.json',(E/'report.json').read_bytes())
    save(Q/'records/final-public-entry-terminal.json',terminal)
    save(Q/'records/final-packet-inputs-before-after.json',(E/'packet-inputs-before-after.json').read_bytes())
    client=Path('/var/tmp/HeptaTorch-root-env6-axis-copy-mse-fusion-v1/qualification-v1/client/heptatorch')
    tensor=(client/'_tensor.py').read_bytes();assert pin(tensor)=={'bytes':53911,'sha256':'f7aefc3f38d77a262c221a2b4c2ceba158d0046471f77d81025cd04b638d0868'}
    save(Q/'production/_tensor.py',tensor)
    profile={'schema':'heptatorch.joint.public-production-locators.v1','root':'public-entry/restore/restored',
      'image':{'path':'fusion/fusion-cold-v1/native/heptatorch','bytes':14381056,'sha256':'b411c04f153e2f2662ac1bd0ba35cbfc6e76ef6841b5df5be01c65ea9c92f385','mode':0o500},
      'runtime':{'path':'fusion/fusion-source/candidate/tools/current_runtime/source/runtime.hepta','bytes':12460427,'sha256':'dc379c65973cf7fde23fe33eca12188b421a162d879feea4b53bbe3349473aad'},
      'build':{'path':'fusion/fusion-cold-v1/native/build.json','bytes':49648,'sha256':'d046c48300ffc64ec940768bb73e1e48d16716537b7d98f0f8a451767076ff40'},
      'manifest':{'path':'fusion/fusion-source/candidate/tools/current_runtime/source/manifest.json','bytes':6457,'sha256':'d27d390a8827dad664245e127db1f5c8ed99f49891f29f601283589e3a37b800'},
      'current12_client':'fusion/qualification-v1/client/heptatorch','whole_source_delta':'fusion/fusion-source/delta',
      'production_Tensor':pin(tensor),'native_image_and_client_default_not_changed':True}
    save(Q/'production/image-profile-v1.json',profile)
    save(Q/'source/assembly/finalize_publication_v1.py',Path(__file__).read_bytes())
    files=[inspect(p)for p in sorted(Q.rglob('*'))if p.is_file()]
    publication={'schema':'heptatorch.axis-copy-mse.publication.v1','namespace':'tools/current_runtime/axis_copy_mse_integration_v1',
      'scope':'Complete scientific joint source/cold/raw-wire records and finite offline replay; no new native, Torch or cold process.',
      'files':[{k:r[k]for k in ('path','bytes','sha256','mode','git_oid')}for r in files],
      'file_count_excluding_this_index':len(files),'public_bytes_excluding_this_index':sum(x['bytes']for x in files),
      'scientific_records':{'files':4845,'bytes':239249786,'private_or_mixed_files_excluded':6},
      'saved_first_public_entry':{'files':7390,'bytes':383782892,'all_logical_bytes_read_by_entry':True},
      'actual_final_entry':{'report':pin((E/'report.json').read_bytes()),'cases':471,'sessions':472,'frames':54103,'stderr_bytes':0,'exit_code':0},
      'production':profile,'dependencies':{'MSE_namespace_tree':'184de26d862bb77100aa74f6753282579b2bbf21','MSE_commit':'25cd82b4f225c8c4ecc5e7fc5d8fb4de0356cd4d','axis_namespace_tree':'44cb60618a9f507e089211bec62034a0168ba2c9','axis_commit':'f7ec33ca6a32b4d89d4826691a6b4da219d8ee85'},
      'private_H_SDK_originals_retained_unmodified_and_not_public':True,'original_093_expectation_failure_preserved':True,
      'old_rng18_gap_recovered':False,'original35_source33_default_qualified':False}
    save(Q/'PUBLICATION.json',publication)
    rows=[inspect(p)for p in sorted(Q.rglob('*'))if p.is_file()]
    for i,r in enumerate(rows):r['index']=i
    prepared=save(P/'prepared-rows.json',rows);pages=[]
    for start in range(0,len(rows),20):
        p=P/'prepared-pages'/('%04d.json'%(start//20));info=save(p,rows[start:start+20]);pages.append({'path':str(p),'start':start,'end':min(start+20,len(rows)),**info})
    dirs={'':{}}
    for r in rows:
        seg=r['path'].split('/');d=''
        for name in seg[:-1]:
            nd=(d+'/'if d else '')+name;dirs.setdefault(nd,{});dirs[d][name]={'type':'tree','directory':nd};d=nd
        dirs[d][seg[-1]]={'type':'blob','sha':r['git_oid'],'mode':r['mode']}
    tree_plans=[];oids={}
    for d in sorted(dirs,key=lambda s:(-s.count('/'),-len(s))):
        entries=[]
        for name,v in dirs[d].items():entries.append({'path':name,'type':v['type'],'mode':'040000'if v['type']=='tree'else v['mode'],'sha':oids[v['directory']]if v['type']=='tree'else v['sha']})
        entries.sort(key=lambda x:(x['path']+('/'if x['type']=='tree'else '')).encode())
        b=b''.join((('40000'if x['type']=='tree'else x['mode'])+' '+x['path']).encode()+b'\0'+bytes.fromhex(x['sha'])for x in entries)
        oid=hashlib.sha1(b'tree '+str(len(b)).encode()+b'\0'+b).hexdigest();oids[d]=oid;tree_plans.append({'directory':d,'expected_oid':oid,'entries':entries})
    tp=save(P/'tree-plans.json',tree_plans)
    plan={'schema':'heptatorch.joint.immutable-upload-plan.v1','packet':str(Q),'repository':'TrillionniumFoundation/HeptaTorch','namespace':'tools/current_runtime/axis_copy_mse_integration_v1',
      'rows':prepared,'count':len(rows),'bytes':sum(r['bytes']for r in rows),'pages':pages,'tree_plans':tp,'expected_namespace_tree':oids[''],
      'main_ref_mutation_allowed':False,'public_entry_report':pin((E/'report.json').read_bytes())}
    save(P/'upload-plan.json',plan);print(json.dumps(plan,sort_keys=True))
if __name__=='__main__':main()
