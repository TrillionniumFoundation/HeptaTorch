"""Build two missing CPython extension dependencies in this new private root."""
import hashlib, json, tarfile, urllib.parse, urllib.request
from pathlib import Path

SOURCES = (
    dict(name='bzip2', directory='bzip2-1.0.8', archive='bzip2-1.0.8.tar.gz',
         url='https://sourceware.org/pub/bzip2/bzip2-1.0.8.tar.gz',
         checksums=dict(sha256='ab5a03176ee106d3f0fa90e381da478ddae405918153cca248e682cd0c4a2269',
             sha512='083f5e675d73f3233c7930ebe20425a533feedeaaa9d8cc86831312a6581cefbe6ed0d08d2fa89be81082f2a5abdabca8b3c080bf97218a1bd59dc118a30b9f3'),
         official_checksum_source='https://sourceware.org/pub/bzip2/sha512.sum'),
    dict(name='sqlite', directory='sqlite-autoconf-3550000', archive='sqlite-autoconf-3550000.tar.gz',
         url='https://www.sqlite.org/2026/sqlite-autoconf-3550000.tar.gz',
         checksums=dict(sha3_256='21ba795069fe2197759d1622c281c299e1953c6640c327bc5604e2b0a8367a27'),
         official_checksum_source='https://www.sqlite.org/download.html'),
)

def verify_whole_previous_dependency_source(need, pin):
    here=Path(__file__).resolve().parent
    proof=json.loads((here/'dependency-inverse.json').read_bytes())
    previous=(here/'basis-v2/private_dependencies.py').read_bytes();current=(here/'private_dependencies.py').read_bytes()
    need(pin(previous)==proof['before'] and pin(current)==proof['after'],'complete private dependency source inverse endpoints')
    restored=current.decode()
    for row in reversed(proof['changes']):
        need(restored.count(row['after'])==1,'unique entire dependency inverse context')
        restored=restored.replace(row['after'],row['before'])
    need(restored.encode()==previous,'entire previous dependency controller restored')
    lock=json.loads((here/'basis-v2/source-lock.json').read_bytes())
    for row in lock['files']:
        need(pin((here/'basis-v2'/row['path']).read_bytes())=={k:row[k]for k in('bytes','sha256')},'all complete previous controller files retained')

def prepare(out, jobs, phase, need, enc, pin, write, whole):
    verify_whole_previous_dependency_source(need,pin)
    root=out/'private-dependencies';root.mkdir()
    records={}
    for source in SOURCES:
        archive=root/source['archive'];hashes={name:hashlib.new(name)for name in source['checksums']};size=0
        request=urllib.request.Request(source['url'],headers={'User-Agent':'HeptaTorch-private-CPython-dependencies/1'})
        with urllib.request.urlopen(request,timeout=120)as response,archive.open('xb')as target:
            need(response.status==200 and urllib.parse.urlparse(response.url).scheme=='https'
                 and urllib.parse.urlparse(response.url).hostname==urllib.parse.urlparse(source['url']).hostname,
                 'complete direct official dependency HTTPS response')
            headers=dict(response.headers.items())
            while block:=response.read(1048576):
                size+=len(block);need(size<=10000000,'bounded whole dependency archive')
                for h in hashes.values():h.update(block)
                target.write(block)
        archive.chmod(0o644)
        need({name:h.hexdigest()for name,h in hashes.items()}==source['checksums'],
             'entire official dependency source checksums')
        receipt=dict(source=source,http_status=200,headers=headers,archive=whole(archive),
                     checked_algorithms={name:h.hexdigest()for name,h in hashes.items()},automatic_retry=False)
        write(root/(source['name']+'-download.json'),enc(receipt))
        seen=set();members=[];expanded=0
        with tarfile.open(archive,'r:gz')as tar:
            for info in tar:
                q=Path(info.name)
                need(not q.is_absolute()and '..'not in q.parts and q.parts and q.parts[0]==source['directory']
                     and info.name not in seen,'whole dependency archive unique safe member')
                seen.add(info.name);need(len(seen)<=10000,'bounded upstream source member count')
                need(info.isdir()or info.isfile(),'dependency source excludes links and special files')
                target=root/q
                if info.isdir():
                    target.mkdir(parents=True,exist_ok=True);target.chmod(info.mode&0o777);continue
                stream=tar.extractfile(info);need(stream is not None,'complete dependency member stream')
                raw=stream.read();expanded+=len(raw)
                need(len(raw)==info.size and expanded<=100000000,'whole bounded dependency source member')
                write(target,raw);target.chmod(info.mode&0o777)
                members.append(dict(path=q.as_posix(),**pin(raw),mode=info.mode&0o777))
        need(members,'nonempty entire dependency source archive')
        write(root/(source['name']+'-source-members.json'),enc(members))
        for row in members:
            got=whole(root/row['path'])
            need({k:got[k]for k in('bytes','sha256','mode')}=={k:row[k]for k in('bytes','sha256','mode')},
                 'independent entire dependency source reread before compilation')
        records[source['name']]=dict(receipt=receipt,source_members=pin((root/(source['name']+'-source-members.json')).read_bytes()),
                                    source_member_count=len(members),expanded_bytes=expanded)
    bz=root/'bzip2-1.0.8';sql=root/'sqlite-autoconf-3550000'
    need((bz/'Makefile').is_file()and(sql/'sqlite3.c').is_file()and(sql/'sqlite3.h').is_file(),
         'complete original dependency compilation inputs')
    phase('bzip2-static-pic',['/usr/bin/make','-j'+str(jobs),
        'CFLAGS=-Wall -Winline -O2 -g -D_FILE_OFFSET_BITS=64 -fPIC','libbz2.a'],bz,1200)
    phase('sqlite-static-pic-compile',['/usr/bin/cc','-O2','-fPIC','-DSQLITE_THREADSAFE=1',
        '-c','sqlite3.c','-o','sqlite3.o'],sql,1200)
    phase('sqlite-static-pic-archive',['/usr/bin/ar','rcs','libsqlite3.a','sqlite3.o'],sql,1200)
    records['bzip2']['library']=whole(bz/'libbz2.a')
    records['sqlite']['object']=whole(sql/'sqlite3.o');records['sqlite']['library']=whole(sql/'libsqlite3.a')
    flags=['BZIP2_CFLAGS=-I'+str(bz),'BZIP2_LIBS='+str(bz/'libbz2.a'),
           'LIBSQLITE3_CFLAGS=-I'+str(sql),'LIBSQLITE3_LIBS='+str(sql/'libsqlite3.a')+' -lpthread -ldl -lm','LDFLAGS=-L'+str(sql)]
    result=dict(schema='heptatorch.original35.private-cpython-dependency-build.v1',sources=records,
                configure_arguments=flags,static_pic_libraries=True,system_install_performed=False,
                old_runtime_or_oracle_modified=False,numerical_qualification_granted=False)
    write(root/'report.json',enc(result))
    return flags,dict(report=pin((root/'report.json').read_bytes()),**result)
