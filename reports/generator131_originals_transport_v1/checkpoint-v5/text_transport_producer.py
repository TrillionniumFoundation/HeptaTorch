import ast,base64,gzip,hashlib,io,json,lzma,os,pathlib,shutil,stat,sys,tarfile,time
def need(value,message):
    if not value: raise RuntimeError(message)
def digest(raw): return hashlib.sha256(raw).hexdigest()
def version(s): return ':'.join(map(str,(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)))
def save(path,raw,mode=0o644):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:
        f.write(raw); f.flush(); os.fsync(f.fileno())
    path.chmod(mode)
    need(path.read_bytes()==raw and stat.S_IMODE(path.stat().st_mode)==mode,'complete written file readback')
def jbytes(obj): return (json.dumps(obj,sort_keys=True,indent=2)+'\n').encode()
def scan_archive(kind,raw,expected,root):
    need(len(raw)==expected['bytes'] and digest(raw)==expected['sha256'],'complete fixed source archive')
    dec=lzma.LZMADecompressor(); data=dec.decompress(raw)
    need(dec.eof and not dec.unused_data,'single complete source XZ')
    members={}; sources={}; launches=[]; relations=[]
    with tarfile.open(fileobj=io.BytesIO(data),mode='r:') as tar:
        for m in tar:
            p=pathlib.PurePosixPath(m.name)
            need(m.isfile() and p.parts and not p.is_absolute() and '..' not in p.parts and str(p)==m.name and m.name not in members,'ordinary unique source member')
            b=tar.extractfile(m).read(); need(len(b)==m.size,'full source member')
            members[m.name]=dict(bytes=len(b),sha256=digest(b),mode=m.mode)
            if not m.name.endswith('.py'): continue
            text=b.decode('utf-8'); tree=ast.parse(text); lines=text.splitlines()
            found=[]; related=[]
            for n in ast.walk(tree):
                if isinstance(n,ast.Call) and ((isinstance(n.func,ast.Attribute) and n.func.attr in ('Popen','fork','execve','execv','posix_spawn')) or (isinstance(n.func,ast.Name) and n.func.id in ('Popen','fork'))):
                    scopes=[z for z in ast.walk(tree) if isinstance(z,(ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef)) and z.lineno<=n.lineno<=z.end_lineno]
                    scopes.sort(key=lambda z:z.end_lineno-z.lineno)
                    found.append(dict(line=n.lineno,call=ast.unparse(n.func),scope=scopes[0].name if scopes else None,classes=[z.name for z in scopes if isinstance(z,ast.ClassDef)]))
                if isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n.name in ('Driver','run_child','original_modules','make_wire','make_protocol'):
                    definition='\n'.join(lines[n.lineno-1:n.end_lineno])+'\n'
                    related.append(dict(name=n.name,line=n.lineno,end_line=n.end_lineno,sha256=digest(definition.encode()),text=definition))
            if found or related or m.name.endswith('/protocol.py') or m.name=='bridge.py':
                save(root/kind/'sources'/p,b,m.mode)
                sources[m.name]=dict(**members[m.name],launches=found,relations=related)
                if found: launches.append(dict(path=m.name,**members[m.name],launches=found))
                if related: relations.append(dict(path=m.name,**members[m.name],definitions=related))
    need(len(members)==expected['members'] and sum(x['bytes'] for x in members.values())==expected['payload_bytes'],'complete original source member population')
    result=dict(schema='heptatorch.prior.full35.launch-source-census.v2',kind=kind,status='PASS_FIXED_ARCHIVE_AND_SOURCE_AST_CENSUS_ONLY',archive=expected,members=members,sources=sources,relations=relations,native_executed=False,Torch_executed=False)
    raw_report=jbytes(result); save(root/kind/'census.json',raw_report)
    zipped=gzip.compress(raw_report,compresslevel=9,mtime=0); save(root/kind/'census.json.gz',zipped)
    return dict(kind=kind,report_bytes=len(raw_report),report_sha256=digest(raw_report),gzip_bytes=len(zipped),gzip_sha256=digest(zipped),file_count=len(members),launches=launches)
request=json.load(sys.stdin)
root=pathlib.Path('/tmp/heptatorch-original131-xz-text-transport-c10d-v1')
need(not root.exists() and not root.is_symlink(),'fresh transport directory')
floor=20*1024**3
text_upper=sum(((r['bytes']-r['prefix_bytes']+2)//3)*4+1000000 for r in request['archives'])
need(shutil.disk_usage(root.parent).free>=floor+text_upper+20000000,'20 GiB floor plus full new transport extent')
root.mkdir(mode=0o700)
save(root/'producer.py',request['producer'].encode())
sources=[]; shards=[]
for inp in request['archives']:
    path=pathlib.Path(inp['path'])
    need(path.resolve(strict=True)==path and not path.is_symlink(),'canonical fixed source XZ')
    st=path.stat(); need(stat.S_ISREG(st.st_mode) and version(st)==inp['version'] and st.st_size==inp['bytes'],'fixed original physical XZ')
    src_hash=hashlib.sha256(); prefix_hash=hashlib.sha256(); source_rows=[]
    with path.open('rb') as f:
        need(version(os.fstat(f.fileno()))==inp['version'],'same opened XZ')
        offset=0
        for old in inp['prefix_chunks']:
            b=f.read(old['bytes'])
            need(offset==old['offset'] and len(b)==old['bytes'] and digest(b)==old['sha256'],'all existing prefix chunk bytes')
            src_hash.update(b); prefix_hash.update(b); offset+=len(b)
        need(offset==inp['prefix_bytes'] and prefix_hash.hexdigest()==inp['prefix_sha256'],'exact already transferred prefix')
        index=0
        while offset<inp['bytes']:
            b=f.read(min(48000,inp['bytes']-offset)); need(b,'no premature original XZ EOF')
            text=base64.b64encode(b)
            need(len(text)<=64000 and base64.b64decode(text,validate=True)==b,'lossless bounded UTF-8 encoding')
            dst=root/inp['tag']/('shard-%06d.b64'%index)
            save(dst,text)
            s=dst.stat()
            row=dict(tag=inp['tag'],index=index,path=str(dst),offset=offset,raw_bytes=len(b),raw_sha256=digest(b),text_bytes=len(text),text_sha256=digest(text),text_version=version(s),mode=stat.S_IMODE(s.st_mode))
            shards.append(row);source_rows.append(row)
            src_hash.update(b); offset+=len(b); index+=1
        need(f.read(1)==b'' and version(os.fstat(f.fileno()))==inp['version'],'unchanged whole first source read')
    need(offset==inp['bytes'] and src_hash.hexdigest()==inp['sha256'],'original whole XZ commitment')
    second=hashlib.sha256()
    with path.open('rb') as f:
        need(version(os.fstat(f.fileno()))==inp['version'],'same source before final reread')
        for b in iter(lambda:f.read(1024*1024),b''): second.update(b)
        need(version(os.fstat(f.fileno()))==inp['version'],'same source after final reread')
    need(second.hexdigest()==inp['sha256'] and version(path.stat())==inp['version'],'complete final XZ reread unchanged')
    sources.append(dict(**inp,shards=len(source_rows),encoded_raw_bytes=sum(r['raw_bytes'] for r in source_rows),text_bytes=sum(r['text_bytes'] for r in source_rows),before_version=inp['version'],after_version=version(path.stat()),whole_before_sha256=src_hash.hexdigest(),whole_after_sha256=second.hexdigest()))
    print(json.dumps(dict(stage='encoded',tag=inp['tag'],whole_sha256=inp['sha256'],shards=len(source_rows),raw_encoded_bytes=sum(r['raw_bytes'] for r in source_rows)),sort_keys=True),flush=True)
census=[]
for item in request['source_census']:
    if 'archive_base64' in item:
        raw=base64.b64decode(item['archive_base64'],validate=True)
    else:
        raw=pathlib.Path(item['archive_path']).read_bytes()
    census.append(scan_archive(item['kind'],raw,item['expected'],root/'source-census'))
need(shutil.disk_usage(root).free>=floor,'20 GiB final floor')
manifest=dict(schema='heptatorch.prior.original131.lossless-text-transport.v1',status='PASS_ENCODING_AND_WHOLE_ORIGINAL_REREAD_ONLY',root=str(root),chunk_raw_bytes=48000,max_text_bytes=64000,batch_files=4,max_response_bytes=262144,original_XZs_unchanged=True,new_archive_created=False,native_executed=False,Torch_executed=False,complete_original_archives_downloaded=False,Library_saved=False,archives=sources,shards=shards,source_census=census)
raw=jbytes(manifest);save(root/'manifest.json',raw);packed=gzip.compress(raw,compresslevel=9,mtime=0);save(root/'manifest.json.gz',packed)
receipt=dict(schema='heptatorch.prior.original131.lossless-text-transport.receipt.v1',status=manifest['status'],root=str(root),manifest_bytes=len(raw),manifest_sha256=digest(raw),manifest_gzip_bytes=len(packed),manifest_gzip_sha256=digest(packed),shards=len(shards),archives=[dict(tag=x['tag'],bytes=x['bytes'],sha256=x['sha256'],version=x['version'],prefix_bytes=x['prefix_bytes'],shards=x['shards'],encoded_raw_bytes=x['encoded_raw_bytes'],text_bytes=x['text_bytes']) for x in sources],source_census=census,free_bytes_after=shutil.disk_usage(root).free,original_XZs_unchanged=True,new_archive_created=False,Library_saved=False,native_executed=False,Torch_executed=False)
save(root/'receipt.json',jbytes(receipt));print(json.dumps(receipt,sort_keys=True),flush=True)
