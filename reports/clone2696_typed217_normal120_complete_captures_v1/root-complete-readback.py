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


main(json.loads("{\"output\":\"/data/heptatorch-26f138-root-typed217normal120-git19-v1\",\"cache_roots\":[{\"root\":\"/data/heptatorch-26f138-root-typed220normal120-git19-v1\",\"identity\":{\"bytes\":8790,\"sha256\":\"f80441e70630c98eb7a6b901e830149aec3f7a3ffb44b18a277c60825b0e737f\"}}],\"groups\":[{\"key\":\"typed217normal120\",\"files\":[{\"blob\":\"a083d5d4504b278d626b83801144239779704dd5\",\"bytes\":19143,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-typed217normal120-complete-originals-archive-v1/complete-v1/archive-derivation.json\",\"path\":\"reports/clone2696_typed217_normal120_complete_captures_v1/archive-derivation.json\",\"sha256\":\"a62a1adbde76363d3827cb4c0df17e8e93d6525eea2dbb399169d9afc5d7dfec\"},{\"blob\":\"8b5c8386e20ad582d819f300b699215ce12d328b\",\"bytes\":933458,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-typed217normal120-complete-originals-archive-v1/complete-v1/archive-index.json\",\"path\":\"reports/clone2696_typed217_normal120_complete_captures_v1/archive-index.json\",\"sha256\":\"616319df2bfd4880ddd9994c68a3db74b11c9d1a50ddceab87254c05f9fcb11d\"},{\"blob\":\"5649657f1511371114f795fdd42a42828458bf9f\",\"bytes\":1176930,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-typed217normal120-complete-originals-archive-v1/complete-v1/archive-readback-original.json\",\"path\":\"reports/clone2696_typed217_normal120_complete_captures_v1/archive-readback-original.json\",\"sha256\":\"bd4e86db00a0edaaddf0f30e75cf27ec17cb583753ad83a1c7192ac45312562d\"},{\"blob\":\"fcd14085ae975dc86a29a43390636979a5c618b6\",\"bytes\":9189,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-typed217normal120-complete-originals-archive-v1/complete-v1/basis-pack.py\",\"path\":\"reports/clone2696_typed217_normal120_complete_captures_v1/basis-pack.py\",\"sha256\":\"0f275393a72be44131173f7b6af46bc322caf9371cc05fcd33ebfbb22112349b\"},{\"blob\":\"d152042983b579e2c4810489a5660f5633e7c595\",\"bytes\":9830,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-typed217normal120-complete-originals-archive-v1/complete-v1/basis-restore.py\",\"path\":\"reports/clone2696_typed217_normal120_complete_captures_v1/basis-restore.py\",\"sha256\":\"24f3f3173ee176bf785bb87c477282ac3d0fad4a4bf3b8db7f3f652f186f0a4f\"},{\"blob\":\"52de8d88c32cf06e18a1958155e59aa8820ce39a\",\"bytes\":1364623,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-typed217normal120-complete-originals-archive-v1/complete-v1/collection-original.json\",\"path\":\"reports/clone2696_typed217_normal120_complete_captures_v1/collection-original.json\",\"sha256\":\"db05e9c8862e72c4cf8ba1bf6dd7d2606a1e2828ecf22a4cc058570a65bde982\"},{\"blob\":\"2cd7dcda86f1f3bdbb6ce1932defdcae5a342f16\",\"bytes\":786432,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-typed217normal120-complete-originals-archive-v1/complete-v1/complete-originals.tar.xz.base64-part000\",\"path\":\"reports/clone2696_typed217_normal120_complete_captures_v1/complete-originals.tar.xz.base64-part000\",\"sha256\":\"11a22c61cc6aee20c2a7a1121e8facfac46b71757d8d0f7595b83e26f6413490\"},{\"blob\":\"38c082b01a09f084e13304ce7ca49d0fcdbff784\",\"bytes\":786432,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-typed217normal120-complete-originals-archive-v1/complete-v1/complete-originals.tar.xz.base64-part001\",\"path\":\"reports/clone2696_typed217_normal120_complete_captures_v1/complete-originals.tar.xz.base64-part001\",\"sha256\":\"150ab39403999084c33e95c9510b7cb6feeacf23416c0b5c518314f70dffdc7b\"},{\"blob\":\"7870894e47bbaaa2cf2a3ad194bbabf81ed938ba\",\"bytes\":786432,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-typed217normal120-complete-originals-archive-v1/complete-v1/complete-originals.tar.xz.base64-part002\",\"path\":\"reports/clone2696_typed217_normal120_complete_captures_v1/complete-originals.tar.xz.base64-part002\",\"sha256\":\"4783a0b3851ce436dd887e9825c18479915f1a274ffd3b2a06bf9ccf095ae435\"},{\"blob\":\"829b84d8679c0e43eb6d121e07c4d161eefa63ef\",\"bytes\":786432,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-typed217normal120-complete-originals-archive-v1/complete-v1/complete-originals.tar.xz.base64-part003\",\"path\":\"reports/clone2696_typed217_normal120_complete_captures_v1/complete-originals.tar.xz.base64-part003\",\"sha256\":\"399d5d5f35055db8f93ecf841104d242a67d781b38713434490a3b9884bc2266\"},{\"blob\":\"8a6195bba104044c6d869f2013639ac009c644ad\",\"bytes\":786432,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-typed217normal120-complete-originals-archive-v1/complete-v1/complete-originals.tar.xz.base64-part004\",\"path\":\"reports/clone2696_typed217_normal120_complete_captures_v1/complete-originals.tar.xz.base64-part004\",\"sha256\":\"3af32eb4fd9f8f8eae4f6191557218fc8bd751a0e325a6ac9ce13450e7f8b63f\"},{\"blob\":\"b34e3bef97c3b4b23ed03b4c6dc81ed4564189e2\",\"bytes\":786432,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-typed217normal120-complete-originals-archive-v1/complete-v1/complete-originals.tar.xz.base64-part005\",\"path\":\"reports/clone2696_typed217_normal120_complete_captures_v1/complete-originals.tar.xz.base64-part005\",\"sha256\":\"4077723956c5014bff55cb1976ba4d5b9440cd510942774a85464d6039113a19\"},{\"blob\":\"aa177a5176cfcabaa33d97f4e53e3e6a42d4c831\",\"bytes\":722412,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-typed217normal120-complete-originals-archive-v1/complete-v1/complete-originals.tar.xz.base64-part006\",\"path\":\"reports/clone2696_typed217_normal120_complete_captures_v1/complete-originals.tar.xz.base64-part006\",\"sha256\":\"9181a1a3203d0b18af2f50b778da5be7f43f32b7f5acced3686ecff4686cdacc\"},{\"blob\":\"416236cf7835a33a6b14b1d09fed58a87d8e53cf\",\"bytes\":10188,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-typed217normal120-complete-originals-archive-v1/complete-v1/pack.py\",\"path\":\"reports/clone2696_typed217_normal120_complete_captures_v1/pack.py\",\"sha256\":\"051fc2aa5489878f47d47b798f2a36dac51a6730e7e5a13e82b8dced7d891394\"},{\"blob\":\"3537c4ceb73fbd71d1986f031b60c1f8354a540f\",\"bytes\":768,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-typed217normal120-complete-originals-archive-v1/complete-v1/reader-process.json\",\"path\":\"reports/clone2696_typed217_normal120_complete_captures_v1/reader-process.json\",\"sha256\":\"dee77a1772be6d6257a55d77ff5c0625ff46d874c283eef5b67a4597e71fcad0\"},{\"blob\":\"e69de29bb2d1d6434b8b29ae775ad8c2e48c5391\",\"bytes\":0,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-typed217normal120-complete-originals-archive-v1/complete-v1/reader-stderr.bin\",\"path\":\"reports/clone2696_typed217_normal120_complete_captures_v1/reader-stderr.bin\",\"sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\"},{\"blob\":\"e3faae2b5e4b8e78884824a3eefcde851f7505fa\",\"bytes\":197,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-typed217normal120-complete-originals-archive-v1/complete-v1/reader-stdout.bin\",\"path\":\"reports/clone2696_typed217_normal120_complete_captures_v1/reader-stdout.bin\",\"sha256\":\"9fee83417f9160e5da140871c0b829264c015d0e27e595d2a3f384b5f59013a3\"},{\"blob\":\"68d7a1cfda7f3ec03deeaa118d5ad364f49d64a9\",\"bytes\":14459,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-typed217normal120-complete-originals-archive-v1/complete-v1/restore.py\",\"path\":\"reports/clone2696_typed217_normal120_complete_captures_v1/restore.py\",\"sha256\":\"60acc2dc52779093bb7136ea79ea460a776a50963921a4e3736fce51cc926e90\"},{\"blob\":\"da66e35258eed628c9de898803cb1bb84f2720b6\",\"bytes\":908,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-typed217normal120-complete-originals-archive-v1/complete-v1/typed217normal120-config.json\",\"path\":\"reports/clone2696_typed217_normal120_complete_captures_v1/typed217normal120-config.json\",\"sha256\":\"16f5009bcea2d8434f0dd7100017e3d3ac71f8ae30053b6c33b97a17e35e693c\"}]}]}"))
