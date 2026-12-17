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


main(json.loads("{\"output\":\"/data/heptatorch-26f138-root-public192-git17-v1\",\"cache_roots\":[{\"root\":\"/data/heptatorch-26f138-root-clone2696-mixed22-git-v1\",\"identity\":{\"bytes\":10488,\"sha256\":\"8dd61fa4335e771288ef04a56cccd7df042811d1fe776e4aa732d105015e5b89\"}}],\"groups\":[{\"key\":\"r18_public192_map\",\"files\":[{\"blob_sha\":\"5b54529ba103a5f42d7d11a336de6a883dfbb3c1\",\"bytes\":1723,\"complete_git_readback_equal\":true,\"desktop_path\":\"/data/heptatorch-26f138-public192-v3-complete-publication-v1/package/README.md\",\"encoding\":\"utf-8\",\"git_sha\":\"5b54529ba103a5f42d7d11a336de6a883dfbb3c1\",\"mode\":420,\"path\":\"reports/public192_common2662_complete_execution_v1/README.md\",\"sha256\":\"f17d132ec4a7cceeae2fc81f1d985db3533556801ed87fe79c4ebc0562cbabe6\"},{\"blob_sha\":\"b5f4c1d58e6cf6ab90d5dadf7d0fba075cca6775\",\"bytes\":2377,\"complete_git_readback_equal\":true,\"desktop_path\":\"/data/heptatorch-26f138-public192-v3-complete-publication-v1/package/actual-suite-terminals.json\",\"encoding\":\"utf-8\",\"git_sha\":\"b5f4c1d58e6cf6ab90d5dadf7d0fba075cca6775\",\"mode\":420,\"path\":\"reports/public192_common2662_complete_execution_v1/actual-suite-terminals.json\",\"sha256\":\"a95e66ece5611659c1aeacc9427faf90dff97e2a6b41f3edf83101565e986a66\"},{\"blob_sha\":\"a12ee522e415fc343904f1a915b3ce66df8fb937\",\"bytes\":7340032,\"complete_git_readback_equal\":true,\"desktop_path\":\"/data/heptatorch-26f138-public192-v3-complete-publication-v1/package/complete.tar.xz.part-000.bin\",\"encoding\":\"base64\",\"git_sha\":\"a12ee522e415fc343904f1a915b3ce66df8fb937\",\"mode\":420,\"path\":\"reports/public192_common2662_complete_execution_v1/complete.tar.xz.part-000.bin\",\"sha256\":\"57a2752cb028861afb6171332e130e327ce9625d14003658971fe83b0b0775d4\"},{\"blob_sha\":\"45fc9cc0db3fc8546a57a8ee586f99d39c102553\",\"bytes\":7340032,\"complete_git_readback_equal\":true,\"desktop_path\":\"/data/heptatorch-26f138-public192-v3-complete-publication-v1/package/complete.tar.xz.part-001.bin\",\"encoding\":\"base64\",\"git_sha\":\"45fc9cc0db3fc8546a57a8ee586f99d39c102553\",\"mode\":420,\"path\":\"reports/public192_common2662_complete_execution_v1/complete.tar.xz.part-001.bin\",\"sha256\":\"6f0b992981d2f06a418469b9c0dda13ec5b1f222c230faa6e3cae6e5ff75a5e5\"},{\"blob_sha\":\"6a220ea125793e6e12f64ef1f8c514daea7d6b1e\",\"bytes\":2709460,\"complete_git_readback_equal\":true,\"desktop_path\":\"/data/heptatorch-26f138-public192-v3-complete-publication-v1/package/complete.tar.xz.part-002.bin\",\"encoding\":\"base64\",\"git_sha\":\"6a220ea125793e6e12f64ef1f8c514daea7d6b1e\",\"mode\":420,\"path\":\"reports/public192_common2662_complete_execution_v1/complete.tar.xz.part-002.bin\",\"sha256\":\"99bcd26f688671e6ea0b3b4cfd5702c9c079744a561053bd484fa643641f9017\"},{\"blob_sha\":\"de79af2e64e8e833e102ca1a5d3b88aefd8acb9b\",\"bytes\":2543,\"complete_git_readback_equal\":true,\"desktop_path\":\"/data/heptatorch-26f138-public192-v3-complete-publication-v1/package/full-original-census-and-controller.json\",\"encoding\":\"utf-8\",\"git_sha\":\"de79af2e64e8e833e102ca1a5d3b88aefd8acb9b\",\"mode\":420,\"path\":\"reports/public192_common2662_complete_execution_v1/full-original-census-and-controller.json\",\"sha256\":\"e8337cf7b9c32442834c28ffd5ec4aec2b6a75d5d48a72f784483c87f9c3e6fd\"},{\"blob_sha\":\"825295c66a5fa3cf0705e26641518d1dfbf70745\",\"bytes\":726569,\"complete_git_readback_equal\":true,\"desktop_path\":\"/data/heptatorch-26f138-public192-v3-complete-publication-v1/package/manifest.json\",\"encoding\":\"utf-8\",\"git_sha\":\"825295c66a5fa3cf0705e26641518d1dfbf70745\",\"mode\":420,\"path\":\"reports/public192_common2662_complete_execution_v1/manifest.json\",\"sha256\":\"a2d854bdf2dd27af75ffd5b5ae3cbc41f55f023a0a371deacb2fa5dea10ede47\"},{\"blob_sha\":\"6b8e85f9310c516954972169bd4d84399c02f824\",\"bytes\":11643,\"complete_git_readback_equal\":true,\"desktop_path\":\"/data/heptatorch-26f138-public192-v3-complete-publication-v1/package/original-produce-three-failed.py\",\"encoding\":\"utf-8\",\"git_sha\":\"6b8e85f9310c516954972169bd4d84399c02f824\",\"mode\":420,\"path\":\"reports/public192_common2662_complete_execution_v1/original-produce-three-failed.py\",\"sha256\":\"c32018e222d1487018e3cb97bd549111cc3fd1b59d1cd43144cbbacd39df8101\"},{\"blob_sha\":\"ee9c7206a56959300c192c32ffb4e5d48eb66af0\",\"bytes\":4512,\"complete_git_readback_equal\":true,\"desktop_path\":\"/data/heptatorch-26f138-public192-v3-complete-publication-v1/package/original-restore.py.template\",\"encoding\":\"utf-8\",\"git_sha\":\"ee9c7206a56959300c192c32ffb4e5d48eb66af0\",\"mode\":420,\"path\":\"reports/public192_common2662_complete_execution_v1/original-restore.py.template\",\"sha256\":\"51d151c4aeb5079e519b3c62d28885f8fc085fc099b93255f7de96975f94d9be\"},{\"blob_sha\":\"51f62e030ab923da5b7cbd88e844a750e1d365c8\",\"bytes\":10007,\"complete_git_readback_equal\":true,\"desktop_path\":\"/data/heptatorch-26f138-public192-v3-complete-publication-v1/package/produce-source-inverse.json\",\"encoding\":\"utf-8\",\"git_sha\":\"51f62e030ab923da5b7cbd88e844a750e1d365c8\",\"mode\":420,\"path\":\"reports/public192_common2662_complete_execution_v1/produce-source-inverse.json\",\"sha256\":\"82125ae9c589490eb799b983dbc13e096087cc9f35eb6aae5e81805bab8163f6\"},{\"blob_sha\":\"59f7b242ed8dfa639312b5dd9a2dc2d43cb8bb29\",\"bytes\":13622,\"complete_git_readback_equal\":true,\"desktop_path\":\"/data/heptatorch-26f138-public192-v3-complete-publication-v1/package/produce.py\",\"encoding\":\"utf-8\",\"git_sha\":\"59f7b242ed8dfa639312b5dd9a2dc2d43cb8bb29\",\"mode\":420,\"path\":\"reports/public192_common2662_complete_execution_v1/produce.py\",\"sha256\":\"2989a152a42dc859c6c4d2fd9126d3af3d2fca0b7731ec76f952fc87b4c77a60\"},{\"blob_sha\":\"798cbf744caa5ae3bb13121f2402a721f1365713\",\"bytes\":808,\"complete_git_readback_equal\":true,\"desktop_path\":\"/data/heptatorch-26f138-public192-v3-complete-publication-v1/package/restore-source-inverse.json\",\"encoding\":\"utf-8\",\"git_sha\":\"798cbf744caa5ae3bb13121f2402a721f1365713\",\"mode\":420,\"path\":\"reports/public192_common2662_complete_execution_v1/restore-source-inverse.json\",\"sha256\":\"af0cfcdb1bbebe2fad5fc61e362237c6754bff591856058e7da9858ce6be9950\"},{\"blob_sha\":\"166a5a6cd955d15d6eaac450ecd9bdab4040d6f7\",\"bytes\":4552,\"complete_git_readback_equal\":true,\"desktop_path\":\"/data/heptatorch-26f138-public192-v3-complete-publication-v1/package/restore.py\",\"encoding\":\"utf-8\",\"git_sha\":\"166a5a6cd955d15d6eaac450ecd9bdab4040d6f7\",\"mode\":420,\"path\":\"reports/public192_common2662_complete_execution_v1/restore.py\",\"sha256\":\"9713c1886d6f922b7950ebdaa14a66af7d8373b07dd39c5d1d51863b02373ff5\"},{\"blob_sha\":\"296ac7a881ad2a2e4d0863a2444373b7948747d2\",\"bytes\":123466,\"complete_git_readback_equal\":true,\"desktop_path\":\"/data/heptatorch-26f138-public192-v3-complete-publication-v1/package/restore.stdout\",\"encoding\":\"utf-8\",\"git_sha\":\"296ac7a881ad2a2e4d0863a2444373b7948747d2\",\"mode\":420,\"path\":\"reports/public192_common2662_complete_execution_v1/restore.stdout\",\"sha256\":\"bb0ebd8b577cd36d7b47a12c1da8c52ea75b6182a1f78aceca8fdb40c2aa8c40\"},{\"blob_sha\":\"e69de29bb2d1d6434b8b29ae775ad8c2e48c5391\",\"bytes\":0,\"complete_git_readback_equal\":true,\"desktop_path\":\"/data/heptatorch-26f138-public192-v3-complete-publication-v1/package/restore.stderr\",\"encoding\":\"utf-8\",\"git_sha\":\"e69de29bb2d1d6434b8b29ae775ad8c2e48c5391\",\"mode\":420,\"path\":\"reports/public192_common2662_complete_execution_v1/restore.stderr\",\"sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\"},{\"blob_sha\":\"d2def06358f4ca38c490d7133a4c221092cc360d\",\"bytes\":179630,\"complete_git_readback_equal\":true,\"desktop_path\":\"/data/heptatorch-26f138-public192-v3-complete-publication-v1/package/restore-observed.json\",\"encoding\":\"utf-8\",\"git_sha\":\"d2def06358f4ca38c490d7133a4c221092cc360d\",\"mode\":420,\"path\":\"reports/public192_common2662_complete_execution_v1/restore-observed.json\",\"sha256\":\"dc640f095cbc22cc25183b7d285bd80506e1b601fcbcb096d71bf8e613ad847f\"},{\"blob_sha\":\"4ace1aea1f27e51960bfc275cb6e4771d5864081\",\"bytes\":180260,\"complete_git_readback_equal\":true,\"desktop_path\":\"/data/heptatorch-26f138-public192-v3-complete-publication-v1/package/verification.json\",\"encoding\":\"utf-8\",\"git_sha\":\"4ace1aea1f27e51960bfc275cb6e4771d5864081\",\"mode\":420,\"path\":\"reports/public192_common2662_complete_execution_v1/verification.json\",\"sha256\":\"c84202ad51c353277b23c8c2eaf488502caf816f47303408a36cf0fce73409d6\"}]}]}"))
