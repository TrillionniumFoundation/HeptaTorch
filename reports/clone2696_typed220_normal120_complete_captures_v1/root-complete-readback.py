"""Recheck complete originals against exact immutable Git bytes, with explicit whole-byte cache custody."""
import ast,base64,hashlib,json,pathlib,stat,subprocess
REPO='TrillionniumFoundation/HeptaTorch'
def need(value,message):
    if not value:raise ValueError(message)
def ident(data):return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
def gitid(data):return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
def whole(path):
    path=pathlib.Path(path);a=path.lstat()
    need(stat.S_ISREG(a.st_mode) and not path.is_symlink(),'ordinary complete file')
    data=path.read_bytes();b=path.lstat()
    physical=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    need(physical(a)==physical(b) and len(data)==a.st_size,'complete stable bytes')
    return data,stat.S_IMODE(a.st_mode)
def save(path,data):
    path=pathlib.Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:f.write(data)
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def call(arguments,body=None):
    p=subprocess.run(['gh','api']+arguments,input=body,capture_output=True,timeout=180)
    need(p.returncode==0,'GitHub request: '+p.stderr.decode(errors='replace'))
    return json.loads(p.stdout)
def fetch(blob):
    value=call(['repos/'+REPO+'/git/blobs/'+blob])
    need(value['sha']==blob and value['encoding']=='base64','exact Git object')
    data=base64.b64decode(value['content'])
    need(value['size']==len(data) and gitid(data)==blob,'complete Git object hash and size')
    return data
def publish(data):
    blob=gitid(data)
    value=call(['--method','POST','repos/'+REPO+'/git/blobs','--input','-'],
               encoded(dict(encoding='base64',content=base64.b64encode(data).decode())))
    need(value['sha']==blob and fetch(blob)==data,'entire proof Git readback')
    return dict(blob=blob,**ident(data))
def main(config):
    output=pathlib.Path(config['output']);output.mkdir(parents=True,exist_ok=False)
    save(output/'request.json',encoded(config))
    prior={};cache_proofs=[]
    for frozen in config['cache_roots']:
        root=pathlib.Path(frozen['root']);data,_=whole(root/'root-readback.json')
        need(ident(data)==frozen['identity'],'complete pinned earlier root proof')
        proof=json.loads(data);need(all(r['complete_original_and_Git_equal'] for r in proof['files']),'earlier root full-byte proof')
        for row in proof['files']:
            rel=pathlib.PurePosixPath(row['path'])
            need(not rel.is_absolute() and '..' not in rel.parts,'bounded earlier Git path')
            prior.setdefault(row['blob'],(root/'repository'/rel,dict(bytes=row['bytes'],sha256=row['sha256'])))
        cache_proofs.append(dict(root=str(root),**ident(data),files=len(proof['files'])))
    partial={}
    for cached in config.get('partial_git_caches',[]):
        cache=pathlib.Path(cached['root'])
        admitted=[]
        for group in config['groups']:
            for row in group['files']:
                rel=pathlib.PurePosixPath(row['path'])
                need(not rel.is_absolute() and '..' not in rel.parts,'bounded failed-job Git cache path')
                path=cache/rel
                if not path.exists():continue
                raw,mode=whole(path);blob=row.get('blob') or row.get('blob_sha') or row.get('git_blob')
                pin=dict(bytes=row['bytes'],sha256=row['sha256'])
                need(ident(raw)==pin and gitid(raw)==blob,'every entire previously fetched partial Git body')
                partial.setdefault(blob,(path,pin))
                admitted.append(dict(path=row['path'],blob=blob,**pin,mode=mode))
        cache_proofs.append(dict(kind='complete_Git_bodies_from_failed_transport',root=str(cache),
            failed_job=cached['failed_job'],failed_controller_sha256=cached['controller_sha256'],
            failed_terminal=cached['terminal'],files=admitted,failed_transport_reclassified=False,
            fresh_Git_GET_claimed_here=False))
    session={};rows=[];groups={};counts=dict(fresh_Git_GET=0,earlier_root_complete_bytes=0,same_job_complete_bytes=0,partial_failed_job_Git_bytes=0)
    for group in config['groups']:
        group_rows=[]
        for row in group['files']:
            blob=row.get('blob') or row.get('blob_sha') or row.get('git_blob')
            need(isinstance(blob,str) and len(blob)==40,'Git object identity')
            if blob in session:
                data=session[blob];custody='same_job_complete_bytes'
            elif blob in partial:
                path,pin=partial[blob];data,_=whole(path)
                need(ident(data)==pin and gitid(data)==blob,'whole earlier failed-job Git body rehashed')
                custody='partial_failed_job_Git_bytes';session[blob]=data
            elif blob in prior:
                path,pin=prior[blob];data,_=whole(path)
                need(ident(data)==pin and gitid(data)==blob,'complete earlier Git bytes rehashed')
                custody='earlier_root_complete_bytes';session[blob]=data
            else:
                data=fetch(blob);custody='fresh_Git_GET';session[blob]=data
            need(ident(data)==dict(bytes=row['bytes'],sha256=row['sha256']) and gitid(data)==blob,'every complete target identity')
            original=pathlib.Path(row.get('local_path') or row.get('desktop_path') or row.get('local'))
            current,mode=whole(original)
            need(current==data,'every current complete original equals exact Git bytes')
            if 'mode' in row:need(mode==row['mode'],'exact original mode from map')
            rel=pathlib.PurePosixPath(row['path']);need(not rel.is_absolute() and '..' not in rel.parts,'bounded publication path')
            target=output/'repository'/rel
            save(target,data);target.chmod(mode)
            restored,restored_mode=whole(target)
            need(restored==data and restored_mode==mode,'every complete Git restoration and original mode')
            if target.suffix=='.py':ast.parse(data,filename=str(target))
            item=dict(path=row['path'],blob=blob,**ident(data),mode=mode,
                      complete_original_and_Git_equal=True,complete_restored_mode_equal=True,Git_byte_custody=custody)
            rows.append(item);group_rows.append(item);counts[custody]+=1
            if len(rows)%16==0:print(json.dumps(dict(stage='whole-root-Git-original-mode-readback',files=len(rows),counts=counts)),flush=True)
        groups[group['key']]=group_rows
    result=dict(status='PASS_ROOT_COMPLETE_GIT_AND_ORIGINAL_READBACK',files=rows,cache_proofs=cache_proofs,
                byte_custody_counts=counts,native_executed=False,Torch_executed=False,numerical_PASS_transferred=False)
    proof_data=encoded(result);save(output/'root-readback.json',proof_data)
    published={}
    for key,subset in groups.items():
        report=dict(status=result['status'],files=subset,parent_complete_readback=ident(proof_data),complete_parent_files=len(rows),
                    native_executed=False,Torch_executed=False,numerical_PASS_transferred=False,
                    cache_scope='Only full immutable Git bytes reused; each current original and original mode independently read and compared.')
        data=encoded(report);path=output/(key+'-root-readback.json');save(path,data)
        published[key]=dict(path=str(path),**publish(data))
    save(output/'root-proof-publication.json',encoded(published))
    print(json.dumps(dict(status=result['status'],files=len(rows),counts=counts,proofs=published)),flush=True)


main(json.loads("{\"output\":\"/data/heptatorch-26f138-root-typed220normal120-git19-v1\",\"cache_roots\":[{\"root\":\"/data/heptatorch-26f138-root-half47fail-direct720-git64-v1\",\"identity\":{\"bytes\":28394,\"sha256\":\"48b37972f05c6b46d6ba09a8064a9104a80200877171265164d3e7f505c8490a\"}}],\"groups\":[{\"key\":\"typed220normal120\",\"files\":[{\"blob\":\"eaf18b6170ac1b2fcd21ae36081017390e855379\",\"bytes\":18604,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-typed220normal120-complete-originals-archive-v1/complete-v1/archive-derivation.json\",\"path\":\"reports/clone2696_typed220_normal120_complete_captures_v1/archive-derivation.json\",\"sha256\":\"f4e9062302989ff4b9ff9bd8e83204b76b30f7e4c9b831f5061e10f5b819533c\"},{\"blob\":\"ab1a1c35780fc99403cab95aa1a7a02770ec78f6\",\"bytes\":850079,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-typed220normal120-complete-originals-archive-v1/complete-v1/archive-index.json\",\"path\":\"reports/clone2696_typed220_normal120_complete_captures_v1/archive-index.json\",\"sha256\":\"b8c94b8836031369f0961529f3575a0f86d40f063b14bc5c001c8de747f53fdf\"},{\"blob\":\"365acfc71f7e13d1e8f597c8b5028e328f60ba52\",\"bytes\":1072652,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-typed220normal120-complete-originals-archive-v1/complete-v1/archive-readback-original.json\",\"path\":\"reports/clone2696_typed220_normal120_complete_captures_v1/archive-readback-original.json\",\"sha256\":\"f8105e19c2b42bd6478913d9640793b4b79fa24311e4b6a66f33260fcf2de403\"},{\"blob\":\"fcd14085ae975dc86a29a43390636979a5c618b6\",\"bytes\":9189,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-typed220normal120-complete-originals-archive-v1/complete-v1/basis-pack.py\",\"path\":\"reports/clone2696_typed220_normal120_complete_captures_v1/basis-pack.py\",\"sha256\":\"0f275393a72be44131173f7b6af46bc322caf9371cc05fcd33ebfbb22112349b\"},{\"blob\":\"d152042983b579e2c4810489a5660f5633e7c595\",\"bytes\":9830,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-typed220normal120-complete-originals-archive-v1/complete-v1/basis-restore.py\",\"path\":\"reports/clone2696_typed220_normal120_complete_captures_v1/basis-restore.py\",\"sha256\":\"24f3f3173ee176bf785bb87c477282ac3d0fad4a4bf3b8db7f3f652f186f0a4f\"},{\"blob\":\"552fc774cdaf8c3315f6deea9e430a032e3bcbda\",\"bytes\":1240391,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-typed220normal120-complete-originals-archive-v1/complete-v1/collection-original.json\",\"path\":\"reports/clone2696_typed220_normal120_complete_captures_v1/collection-original.json\",\"sha256\":\"aec1826ac720e77549c9a684bbf1b9672592923e85dd033687ae75348d3adfe5\"},{\"blob\":\"64ee6bd98a3671312a8c9c8c7b94a5ae61d07315\",\"bytes\":786432,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-typed220normal120-complete-originals-archive-v1/complete-v1/complete-originals.tar.xz.base64-part000\",\"path\":\"reports/clone2696_typed220_normal120_complete_captures_v1/complete-originals.tar.xz.base64-part000\",\"sha256\":\"ee1dab20714cb3d24f20f44efa1c500d2b8804348380f258e3b56687ead8d15c\"},{\"blob\":\"eebf22be81ed5a7e2a584365dcc335ebcbf315f7\",\"bytes\":786432,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-typed220normal120-complete-originals-archive-v1/complete-v1/complete-originals.tar.xz.base64-part001\",\"path\":\"reports/clone2696_typed220_normal120_complete_captures_v1/complete-originals.tar.xz.base64-part001\",\"sha256\":\"b4d158072af88afeff3c1ed65b702c740405bbf3830471ed089ca9960ecfb4ca\"},{\"blob\":\"58100eef8d1edc452aad989550a4986a1f94d339\",\"bytes\":786432,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-typed220normal120-complete-originals-archive-v1/complete-v1/complete-originals.tar.xz.base64-part002\",\"path\":\"reports/clone2696_typed220_normal120_complete_captures_v1/complete-originals.tar.xz.base64-part002\",\"sha256\":\"e9f1673ef6caca9b74ed667ff0bfeebe38b7decaaf249976e1859dfa89d248ba\"},{\"blob\":\"7e5c126228dc2db7020df75f8ad004a4f3d98b58\",\"bytes\":786432,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-typed220normal120-complete-originals-archive-v1/complete-v1/complete-originals.tar.xz.base64-part003\",\"path\":\"reports/clone2696_typed220_normal120_complete_captures_v1/complete-originals.tar.xz.base64-part003\",\"sha256\":\"cd14cc33901cb211e86d29c2c249706e5019e87bfc624064658089170723317e\"},{\"blob\":\"97d14e021ba286d596aa9c08031a41208ea643f4\",\"bytes\":786432,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-typed220normal120-complete-originals-archive-v1/complete-v1/complete-originals.tar.xz.base64-part004\",\"path\":\"reports/clone2696_typed220_normal120_complete_captures_v1/complete-originals.tar.xz.base64-part004\",\"sha256\":\"ee994c89dccced96856bea6759715996765d566d3486247499bf20837fbaac7c\"},{\"blob\":\"193295bd80f54352ea3cedf6bd8930af3d6c02ff\",\"bytes\":786432,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-typed220normal120-complete-originals-archive-v1/complete-v1/complete-originals.tar.xz.base64-part005\",\"path\":\"reports/clone2696_typed220_normal120_complete_captures_v1/complete-originals.tar.xz.base64-part005\",\"sha256\":\"9f1a8ea00d7331b9cad577ede5be7b1165d687e9b7ace9fdbcb814fa52e324d1\"},{\"blob\":\"5d65d46f9a57b1f828105eb35c8c6643791991c2\",\"bytes\":376416,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-typed220normal120-complete-originals-archive-v1/complete-v1/complete-originals.tar.xz.base64-part006\",\"path\":\"reports/clone2696_typed220_normal120_complete_captures_v1/complete-originals.tar.xz.base64-part006\",\"sha256\":\"234ea3555762bc178db082ba335fb844d70812ef5d4a9952375f01581ac51a3a\"},{\"blob\":\"6dea913984237058737472b3a699569962b001a3\",\"bytes\":10188,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-typed220normal120-complete-originals-archive-v1/complete-v1/pack.py\",\"path\":\"reports/clone2696_typed220_normal120_complete_captures_v1/pack.py\",\"sha256\":\"018ccd510dd3103b24bafede1290be16a9a302965a163f5032f1d2b7f6ca5378\"},{\"blob\":\"a8a79cff19d5eb681a0b917d144937461a7c18f5\",\"bytes\":768,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-typed220normal120-complete-originals-archive-v1/complete-v1/reader-process.json\",\"path\":\"reports/clone2696_typed220_normal120_complete_captures_v1/reader-process.json\",\"sha256\":\"99a8ded07487f97d420aa6d3de8226f5ca8c48b3dafddb73e893d0935564c59c\"},{\"blob\":\"e69de29bb2d1d6434b8b29ae775ad8c2e48c5391\",\"bytes\":0,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-typed220normal120-complete-originals-archive-v1/complete-v1/reader-stderr.bin\",\"path\":\"reports/clone2696_typed220_normal120_complete_captures_v1/reader-stderr.bin\",\"sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\"},{\"blob\":\"4c4c2d2d51c698e53263e8f6793db47087e7b8f3\",\"bytes\":196,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-typed220normal120-complete-originals-archive-v1/complete-v1/reader-stdout.bin\",\"path\":\"reports/clone2696_typed220_normal120_complete_captures_v1/reader-stdout.bin\",\"sha256\":\"cedf0c19c1595f2e9b5f86ff7eeb87eab41868c751b478bc5bbcecefb19053ca\"},{\"blob\":\"21efb2fb8a615d159a094e6deb287840ee278652\",\"bytes\":13925,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-typed220normal120-complete-originals-archive-v1/complete-v1/restore.py\",\"path\":\"reports/clone2696_typed220_normal120_complete_captures_v1/restore.py\",\"sha256\":\"decc18cbb0536c3c094a1353e4c0281986da2aa3b0661a3094d0d27c217936ce\"},{\"blob\":\"97dfbf27ea7f165b4cbdb89040f81c7089c1fc7f\",\"bytes\":908,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-typed220normal120-complete-originals-archive-v1/complete-v1/typed220normal120-config.json\",\"path\":\"reports/clone2696_typed220_normal120_complete_captures_v1/typed220normal120-config.json\",\"sha256\":\"c8ae03a424d5782b05764c56f0623f47fd07a90a9952a5c31ab847d23d4dd76c\"}]}]}"))
