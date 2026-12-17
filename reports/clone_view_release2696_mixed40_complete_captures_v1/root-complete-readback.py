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


main(json.loads("{\"output\":\"/data/heptatorch-26f138-root-clone2696-mixed22-git-v1\",\"cache_roots\":[{\"root\":\"/data/heptatorch-26f138-root-clone2696-cold-half-sources81-git-v1\",\"identity\":{\"bytes\":35942,\"sha256\":\"13872a8a77028f8a8f8911d5aa78c2a148a983a14af19907f1cd9413640adadf\"}},{\"root\":\"/data/heptatorch-26f138-root-original76-half47-clone2696-git117-v1\",\"identity\":{\"bytes\":49901,\"sha256\":\"9f674ff1adb14cc8a1ad43913b3984a3ba9323b787b43ed3a8ef35993eee7f3f\"}}],\"groups\":[{\"key\":\"r15_clone2696_mixed22\",\"files\":[{\"blob\":\"8c09f00d848b942d849a152c9ba1fcb538dc5f7e\",\"bytes\":4261232,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-mixed40-complete-originals-archive-v1/complete-v1/archive-index.json\",\"path\":\"reports/clone_view_release2696_mixed40_complete_captures_v1/archive-index.json\",\"sha256\":\"5656343762cd1bdaf66e715c6d83c5e0da80a578239bcdf263451980dfcc0293\"},{\"blob\":\"c17947096dbc0be0b44fd71fa9130dee7607fd18\",\"bytes\":5218660,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-mixed40-complete-originals-archive-v1/complete-v1/archive-readback-original.json\",\"path\":\"reports/clone_view_release2696_mixed40_complete_captures_v1/archive-readback-original.json\",\"sha256\":\"e11b6e9361c5cc483d76b79ae60d1c6e59a0f4b30db49cbb50a4d2a735a96205\"},{\"blob\":\"147632864bf5d48b55c81f4a2db8842217dabc57\",\"bytes\":6294850,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-mixed40-complete-originals-archive-v1/complete-v1/collection-original.json\",\"path\":\"reports/clone_view_release2696_mixed40_complete_captures_v1/collection-original.json\",\"sha256\":\"08c7280d04b00aec5e23f00cec499b9adcf35d0208fc98d9d4b2fe2f69d8095a\"},{\"blob\":\"7cf11bb07009127c4d78bcc962dd424a7e0fafd9\",\"bytes\":786432,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-mixed40-complete-originals-archive-v1/complete-v1/complete-originals.tar.xz.base64-part000\",\"path\":\"reports/clone_view_release2696_mixed40_complete_captures_v1/complete-originals.tar.xz.base64-part000\",\"sha256\":\"fd54e57eeaa243334ce40ecaff727a8df988ad43093c241aa724d18532c412bb\"},{\"blob\":\"88927503314015e430584795123f0948322af46e\",\"bytes\":786432,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-mixed40-complete-originals-archive-v1/complete-v1/complete-originals.tar.xz.base64-part001\",\"path\":\"reports/clone_view_release2696_mixed40_complete_captures_v1/complete-originals.tar.xz.base64-part001\",\"sha256\":\"340ce85c2b0011f461bf5c661fb64e807cb399ec23e9f82380933a297799fb8a\"},{\"blob\":\"77951fd81e64bb08961e7e4b09e994a479270e67\",\"bytes\":786432,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-mixed40-complete-originals-archive-v1/complete-v1/complete-originals.tar.xz.base64-part002\",\"path\":\"reports/clone_view_release2696_mixed40_complete_captures_v1/complete-originals.tar.xz.base64-part002\",\"sha256\":\"70727cf20e3b307288a05974e5042e3392849565882990896f15e299dd852a9a\"},{\"blob\":\"ce6b4466642c0d3583bd79fcf7082b8c60465ddb\",\"bytes\":786432,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-mixed40-complete-originals-archive-v1/complete-v1/complete-originals.tar.xz.base64-part003\",\"path\":\"reports/clone_view_release2696_mixed40_complete_captures_v1/complete-originals.tar.xz.base64-part003\",\"sha256\":\"0f83f98754e40f08f07f37d7b05d3a131431c4b0fd7d16e94b1cf018500ee9ff\"},{\"blob\":\"0aa5a2ea433f1c088c0e9adfabac2c5da24321b2\",\"bytes\":786432,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-mixed40-complete-originals-archive-v1/complete-v1/complete-originals.tar.xz.base64-part004\",\"path\":\"reports/clone_view_release2696_mixed40_complete_captures_v1/complete-originals.tar.xz.base64-part004\",\"sha256\":\"16645f33d9bd3078a2c1fda903e1171719b4a0ee2d006da9323960c20a1e740b\"},{\"blob\":\"0be9be2b60bcb50e71f02b27359c237c1bc6e74c\",\"bytes\":786432,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-mixed40-complete-originals-archive-v1/complete-v1/complete-originals.tar.xz.base64-part005\",\"path\":\"reports/clone_view_release2696_mixed40_complete_captures_v1/complete-originals.tar.xz.base64-part005\",\"sha256\":\"46785b352341991443c1bee551b640ffba2eca769e0def3c2844d1c6c1adb02c\"},{\"blob\":\"335e25e41bde1cca0c591f719f0db839c076d55b\",\"bytes\":786432,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-mixed40-complete-originals-archive-v1/complete-v1/complete-originals.tar.xz.base64-part006\",\"path\":\"reports/clone_view_release2696_mixed40_complete_captures_v1/complete-originals.tar.xz.base64-part006\",\"sha256\":\"0b9ec3e4b3dccbccde9dad7cbed546d7448ad3c4edd1ddd2a4072c747c16ffce\"},{\"blob\":\"f2472df2a69fd6d17c6c58415cc38a90d975f412\",\"bytes\":786432,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-mixed40-complete-originals-archive-v1/complete-v1/complete-originals.tar.xz.base64-part007\",\"path\":\"reports/clone_view_release2696_mixed40_complete_captures_v1/complete-originals.tar.xz.base64-part007\",\"sha256\":\"3359c5df6f717ef1c525172973dc5a2392f1671e918afef2f39cfa749f5e4036\"},{\"blob\":\"c6a46bc31f2a939f06e3bebffb51990a4379b20e\",\"bytes\":786432,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-mixed40-complete-originals-archive-v1/complete-v1/complete-originals.tar.xz.base64-part008\",\"path\":\"reports/clone_view_release2696_mixed40_complete_captures_v1/complete-originals.tar.xz.base64-part008\",\"sha256\":\"5a526b1fb7c11b3935bf888233aae69c5e7842c014b9baaa33defb9fbab2e592\"},{\"blob\":\"bc6e56e54e4f28661bf8affc2810e6fab68148f9\",\"bytes\":786432,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-mixed40-complete-originals-archive-v1/complete-v1/complete-originals.tar.xz.base64-part009\",\"path\":\"reports/clone_view_release2696_mixed40_complete_captures_v1/complete-originals.tar.xz.base64-part009\",\"sha256\":\"1b48ef63a3273b7735206fbbbadbea1c6cc122bf62abe9eaa53a0471a718118f\"},{\"blob\":\"d280acd128c69839530cb52ff85ebb5bdf64dedd\",\"bytes\":786432,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-mixed40-complete-originals-archive-v1/complete-v1/complete-originals.tar.xz.base64-part010\",\"path\":\"reports/clone_view_release2696_mixed40_complete_captures_v1/complete-originals.tar.xz.base64-part010\",\"sha256\":\"49975d93d671e42a9e095a18c278bb96174c3c1a19e86cfedda996f46eac2199\"},{\"blob\":\"80c15268b2c80314e9d139647f36f0709ee137f3\",\"bytes\":786432,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-mixed40-complete-originals-archive-v1/complete-v1/complete-originals.tar.xz.base64-part011\",\"path\":\"reports/clone_view_release2696_mixed40_complete_captures_v1/complete-originals.tar.xz.base64-part011\",\"sha256\":\"158a18f82840daf25cba7d1d96f77026ef0597163139ce788efd24c7a0acff8e\"},{\"blob\":\"cb52ed1835cd9c2466a3278f3cea591412bc8419\",\"bytes\":786432,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-mixed40-complete-originals-archive-v1/complete-v1/complete-originals.tar.xz.base64-part012\",\"path\":\"reports/clone_view_release2696_mixed40_complete_captures_v1/complete-originals.tar.xz.base64-part012\",\"sha256\":\"fe6dd960e012a71ccf72e1c47356d329ce1d1ccd14495b9de2970355deb0618f\"},{\"blob\":\"bd78176fe47ce2f8651f757cfbdee4c73efc8932\",\"bytes\":350928,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-mixed40-complete-originals-archive-v1/complete-v1/complete-originals.tar.xz.base64-part013\",\"path\":\"reports/clone_view_release2696_mixed40_complete_captures_v1/complete-originals.tar.xz.base64-part013\",\"sha256\":\"ac97b195d8fcacc9019fef85750d601a26b51e49a695d3e338ca22850f500915\"},{\"blob\":\"c7b5f529f2ab65c013d65caad6253f4151a26d91\",\"bytes\":11378,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-mixed40-complete-originals-archive-v1/complete-v1/pack.py\",\"path\":\"reports/clone_view_release2696_mixed40_complete_captures_v1/pack.py\",\"sha256\":\"0ac072e50b698e8e8b0076cb39f78ae26f20a7ef4eade927312cfcb55e29c6f4\"},{\"blob\":\"52683ebbe0a18f0699cf3053760ceaa2c23ae5ed\",\"bytes\":738,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-mixed40-complete-originals-archive-v1/complete-v1/reader-process.json\",\"path\":\"reports/clone_view_release2696_mixed40_complete_captures_v1/reader-process.json\",\"sha256\":\"7f1a07662077684c33d074f328eaa74d1661513d51d626e32e7123a9ad183267\"},{\"blob\":\"e69de29bb2d1d6434b8b29ae775ad8c2e48c5391\",\"bytes\":0,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-mixed40-complete-originals-archive-v1/complete-v1/reader-stderr.bin\",\"path\":\"reports/clone_view_release2696_mixed40_complete_captures_v1/reader-stderr.bin\",\"sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\"},{\"blob\":\"3c531b0fddee558fe1408056077ee02116414eb8\",\"bytes\":210,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-mixed40-complete-originals-archive-v1/complete-v1/reader-stdout.bin\",\"path\":\"reports/clone_view_release2696_mixed40_complete_captures_v1/reader-stdout.bin\",\"sha256\":\"9a93368c3e8ccfb0abf039af418dd77c5382d7834e980a50e4eb14386a5e8504\"},{\"blob\":\"fe75fc0f1ba66c00eb05204520e57a34cf172ae5\",\"bytes\":9621,\"complete_git_readback_equal\":true,\"local_path\":\"/data/heptatorch-26f138-clone2696-mixed40-complete-originals-archive-v1/complete-v1/restore.py\",\"path\":\"reports/clone_view_release2696_mixed40_complete_captures_v1/restore.py\",\"sha256\":\"3293f2821b6aa587d960e8fd5c74a5f31aafeba3c9a4a7ef980ac7d028c4fee4\"}]}]}"))
