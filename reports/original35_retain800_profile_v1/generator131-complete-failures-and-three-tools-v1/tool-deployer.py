import base64,hashlib,io,json,os,pathlib,stat,sys,tarfile
packet=json.load(sys.stdin);root=pathlib.Path(packet['root'])
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
assert sys.version_info[:3]==(3,12,16) and root.is_absolute()and root.resolve()==root and not root.exists()
raw=base64.b64decode(packet['data_base64'],validate=True)
assert len(raw)==packet['archive']['bytes']and hashlib.sha256(raw).hexdigest()==packet['archive']['sha256']
root.mkdir();repo=root/'repository';repo.mkdir()
records={r['path']:r for r in packet['files']};assert len(records)==14
with tarfile.open(fileobj=io.BytesIO(raw),mode='r:xz')as archive:
    entries=archive.getmembers();assert len(entries)==14 and {m.name for m in entries}==set(records)
    for member in entries:
        name=pathlib.PurePosixPath(member.name);row=records[member.name]
        assert str(name)==member.name and not name.is_absolute()and '..'not in name.parts and member.isfile()and member.mode==row['mode']==0o644
        value=archive.extractfile(member).read();assert len(value)==row['bytes']and hashlib.sha256(value).hexdigest()==row['sha256']
        assert hashlib.sha1(b'blob '+str(len(value)).encode()+b'\0'+value).hexdigest()==row['git_blob']
        path=repo/name;path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('xb')as out:out.write(value)
        path.chmod(row['mode']);assert path.read_bytes()==value and stat.S_IMODE(path.stat().st_mode)==row['mode']
(root/'transport.tar.xz').write_bytes(raw)
(root/'transport-manifest.json').write_text(json.dumps({k:v for k,v in packet.items()if k!='data_base64'},sort_keys=True,indent=2)+'\n')
entry=repo/'tools/current_runtime/generator131_full35_tools_v1/build.py'
argv=[sys.executable,'-I','-S','-B',str(entry),'--repository',str(repo),'--output',str(root/'build-v1')]
print(json.dumps(dict(state='STARTING_FIXED_THREE_NATIVE_TOOL_BUILD',source_commit=packet['source_commit'],argv=argv,complete_source_files=14,current_application_read_or_modified=False)),flush=True)
os.execve(sys.executable,argv,dict(os.environ))
