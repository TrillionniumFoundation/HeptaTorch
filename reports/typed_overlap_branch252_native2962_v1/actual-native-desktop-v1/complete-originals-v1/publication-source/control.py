"""Small physical archive controls; no actual252 qualification is granted here."""
from pathlib import Path
import ast, copy, hashlib, io, json, lzma, stat, struct, traceback, warnings, zipfile

ROOT=Path(__file__).resolve().parent
raw=(ROOT/'publication.py').read_bytes()
assert len(raw)==20162 and hashlib.sha256(raw).hexdigest()=='6528ede0ecb166c985a47f497c2406a4b10def39ef6cce1b4dcca21d50ee03b7'
tree=ast.parse(raw)
names={'identity','safe_name','strict_xz_stream','verify_zip_members','complete_parts','git','parse_git_tree','verify_local_blobs'}
nodes=[node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name in names]
assert {node.name for node in nodes}==names
namespace={'hashlib':hashlib,'io':io,'json':json,'lzma':lzma,'stat':stat,'zipfile':zipfile,'CHUNK':1<<20}
exec(compile(ast.Module(body=nodes,type_ignores=[]),'<actual-publisher-helper-bodies>','exec'),namespace)
identity=namespace['identity'];verify=namespace['verify_zip_members'];decode=namespace['strict_xz_stream']
record={
 'run':dict(kind='directory',mode=0o750,**identity(b'')),
 'run/empty.bin':dict(kind='file',mode=0o400,**identity(b'')),
 'run/payload.bin':dict(kind='file',mode=0o640,**identity(b'original deterministic bytes\x00\xff'))}
content={'run/':b'', 'run/empty.bin':b'', 'run/payload.bin':b'original deterministic bytes\x00\xff'}
manifest={'files':record,'file_count':2,'directory_count':1,'regular_bytes':len(content['run/payload.bin'])}
manifest_raw=(json.dumps(manifest,sort_keys=True,indent=2)+'\n').encode()
counts=(2,1,manifest['regular_bytes'])
def make_zip(omit=(),add=None,modes=None,values=None,duplicate=None):
 data=io.BytesIO();modes=modes or {};values=values or {}
 with zipfile.ZipFile(data,'w',compression=zipfile.ZIP_STORED) as archive:
  for name,body in {**content,'complete-file-manifest.json':manifest_raw,**(add or {})}.items():
   if name in omit:continue
   if name=='complete-file-manifest.json':mode=stat.S_IFREG|0o644
   elif name.rstrip('/') in record:row=record[name.rstrip('/')];mode=(stat.S_IFDIR if row['kind']=='directory' else stat.S_IFREG)|row['mode']
   else:mode=stat.S_IFREG|0o644
   info=zipfile.ZipInfo(name);info.create_system=3;info.external_attr=modes.get(name,mode)<<16
   if name.endswith('/'):info.external_attr|=0x10
   archive.writestr(info,values.get(name,body))
   if duplicate==name:
    with warnings.catch_warnings():warnings.simplefilter('ignore');archive.writestr(info,values.get(name,body))
 return data.getvalue()
good=make_zip();good_xz=lzma.compress(good,format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=1)
result={'schema':'heptatorch.branch252-native2962.archive-transport-controls.v1','status':'FAIL','source':identity(raw),
        'scope':'Small deterministic ordinary Python file controls only. No native/Torch or original252 report execution.',
        'native_executed':False,'Torch_executed':False,'actual252_qualified_by_this_control':False,'positive':[],'rejected':[]}
def reject(label,fn):
 try:fn()
 except (AssertionError,zipfile.BadZipFile,lzma.LZMAError,EOFError,ValueError,KeyError) as e:
  result['rejected'].append({'name':label,'error_type':type(e).__name__,'message':str(e)});return
 raise AssertionError('accepted controlled corruption: '+label)
try:
 output=io.BytesIO();assert decode(good_xz,output,identity(good))==identity(good)
 checked=verify(output,manifest_raw,counts);assert checked['entries']==4 and checked['files']==2 and checked['directories']==1
 result['positive'].append({'name':'complete XZ/ZIP original binary, empty file, directory, manifest and modes','zip':identity(good),'xz':identity(good_xz),'observed':checked})
 partition_data=(b'bounded-part-control\x00'*70000)+b'end'
 parts,files=namespace['complete_parts'](partition_data,'synthetic/archive')
 assert len(parts)==2 and all(row['bytes']<=1<<20 for row in parts)
 assert b''.join(files[row['path']] for row in parts)==partition_data
 result['positive'].append({'name':'bounded parts retain exact order and final partial member','whole':identity(partition_data),'parts':parts})
 def v(data=good,raw_manifest=manifest_raw,expected=counts):return verify(io.BytesIO(data),raw_manifest,expected)
 reject('missing original file',lambda:v(make_zip(omit=('run/payload.bin',))))
 reject('missing original directory',lambda:v(make_zip(omit=('run/',))))
 reject('missing original manifest',lambda:v(make_zip(omit=('complete-file-manifest.json',))))
 reject('extra archive member',lambda:v(make_zip(add={'extra.bin':b'extra'})))
 reject('duplicate original member',lambda:v(make_zip(duplicate='run/payload.bin')))
 reject('original file permission changed',lambda:v(make_zip(modes={'run/payload.bin':stat.S_IFREG|0o600})))
 reject('symbolic link type replacing file',lambda:v(make_zip(modes={'run/payload.bin':stat.S_IFLNK|0o640})))
 reject('directory type replacing file',lambda:v(make_zip(modes={'run/payload.bin':stat.S_IFDIR|0o640})))
 reject('file type replacing directory',lambda:v(make_zip(modes={'run/':stat.S_IFREG|0o750})))
 reject('nonempty original directory',lambda:v(make_zip(values={'run/':b'X'})))
 reject('wrong complete manifest bytes',lambda:v(make_zip(values={'complete-file-manifest.json':manifest_raw+b' '})))
 reject('changed body with valid new CRC',lambda:v(make_zip(values={'run/payload.bin':b'changed deterministic bytes\x00\xff'})))
 reject('truncated physical ZIP EOF',lambda:v(good[:-1]))
 reject('appended physical ZIP bytes',lambda:v(good+b'extra'))
 with zipfile.ZipFile(io.BytesIO(good)) as archive:info=archive.getinfo('run/payload.bin')
 name_len,extra_len=struct.unpack_from('<HH',good,info.header_offset+26)
 position=info.header_offset+30+name_len+extra_len
 corrupt=good[:position]+bytes([good[position]^1])+good[position+1:]
 reject('corrupted stored member CRC',lambda:v(corrupt))
 reject('wrong complete population',lambda:v(expected=(3,1,counts[2])))
 reject('wrong complete original byte sum',lambda:v(expected=(2,1,counts[2]+1)))
 for label,mutate in [('invalid member kind',lambda m:m['files']['run/empty.bin'].update(kind='symlink')),
                      ('negative original length',lambda m:m['files']['run/empty.bin'].update(bytes=-1)),
                      ('unsafe original path',lambda m:m['files'].__setitem__('../escape',m['files'].pop('run/empty.bin')))]:
  m=copy.deepcopy(manifest);mutate(m)
  reject(label,lambda m=m:v(raw_manifest=json.dumps(m).encode()))
 reject('truncated XZ physical EOF',lambda:decode(good_xz[:-1],io.BytesIO(),identity(good)))
 reject('appended XZ data',lambda:decode(good_xz+b'X',io.BytesIO(),identity(good)))
 reject('concatenated extra XZ stream',lambda:decode(good_xz+good_xz,io.BytesIO(),identity(good)))
 badxz=bytearray(good_xz);badxz[-7]^=1
 reject('XZ integrity corruption',lambda:decode(bytes(badxz),io.BytesIO(),identity(good)))
 reject('bounded decompressed length mismatch',lambda:decode(good_xz,io.BytesIO(),dict(identity(good),bytes=len(good)-1)))
 reject('complete decompressed hash mismatch',lambda:decode(good_xz,io.BytesIO(),dict(identity(good),sha256='0'*64)))
 assert namespace['git'](b'')=='e69de29bb2d1d6434b8b29ae775ad8c2e48c5391'
 assert namespace['git'](b'hello\n')=='ce013625030ba8dba906f756967f9e9ca394464a'
 sha=namespace['git'](b'hello\n');listing=('100644 blob '+sha+'\towned/path').encode()+b'\x00'
 assert namespace['parse_git_tree'](listing)=={'owned/path':('100644','blob',sha)}
 reject('duplicate complete Git tree path',lambda:namespace['parse_git_tree'](listing+listing))
 entries=[{'path':'owned/path','sha':sha}];uploads={'owned/path':b'hello\n'}
 packet=(sha+' blob 6\n').encode()+b'hello\n\n'
 assert namespace['verify_local_blobs'](packet,entries,uploads)
 reject('Git blob trailing payload',lambda:namespace['verify_local_blobs'](packet+b'X',entries,uploads))
 reject('Git blob modified payload',lambda:namespace['verify_local_blobs'](packet.replace(b'hello',b'jello'),entries,uploads))
 result['positive'].append({'name':'fixed Git object known answers, NUL/tab tree and complete blob payload','empty_blob':'e69de29bb2d1d6434b8b29ae775ad8c2e48c5391','hello_blob':sha})
 result['status']='PASS_DETERMINISTIC_ARCHIVE_AND_GIT_TRANSPORT_CONTROLS'
except BaseException:result['error']=traceback.format_exc()
with (ROOT/'controls-report.json').open('x') as stream:json.dump(result,stream,sort_keys=True,indent=2);stream.write('\n')
print(json.dumps({'status':result['status'],'positive':len(result['positive']),'rejected':len(result['rejected']),'error':result.get('error')}))
raise SystemExit(0 if result['status'].startswith('PASS_') else 1)
