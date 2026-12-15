import ast,base64,hashlib,io,json,lzma,os,stat,tarfile
from pathlib import Path,PurePosixPath
CONFIG=json.loads("{\"archives\":[{\"name\":\"saved_native_index\",\"index\":{\"name\":\"saved_native_index\",\"path\":\"/workspace/scratch/96be4b2d4f31/scope2303_v1/saved20-transport/index.json\",\"pin\":{\"bytes\":542959,\"sha256\":\"8ae636e4d60dc29104710027798e2acb480c15b001ff4832bb3a1b08ad180e1a\",\"git_blob_sha1\":\"0be055190432134e00a40850daf56481590fa117\"}},\"parts\":[{\"name\":\"archive.b64\",\"bytes\":603176,\"sha256\":\"f380f98213e448e6445a7bd64b7d99a8243808059e73acba356bf49a298b0030\",\"git_blob_sha1\":\"510bab8ad2b92210254308c766b8ecee5872d748\"}],\"archive_path\":\"/workspace/scratch/96be4b2d4f31/scope2303_v1/saved20-execution-v1/complete.tar.xz\",\"expected_success\":true,\"manifest\":null},{\"name\":\"saved_full_index\",\"index\":{\"name\":\"saved_full_index\",\"path\":\"/workspace/scratch/96be4b2d4f31/scope2303_v1/saved20-reading-transport-v1/compact-index.json\",\"pin\":{\"bytes\":12518,\"sha256\":\"25bb03f25020d8a84edc6a2fd8ba73f3f85485d4e68d4cfbba6ef852a848a093\",\"git_blob_sha1\":\"80de0a6c69485ee292d83ab0c47008c16c410417\"}},\"parts\":[{\"name\":\"archive-000.b64\",\"bytes\":133784,\"sha256\":\"96216d102cb217e64c59b6e4c5670c0260625fa32acfb1bcbe4a5233bcc83f3f\",\"git_blob_sha1\":\"277bf2131dd5f3cc4be86259aad46c0b1cf8e191\"}],\"archive_path\":\"/workspace/scratch/96be4b2d4f31/scope2303_v1/saved20-reading-transport-v1/complete.tar.xz\",\"expected_success\":true,\"manifest\":null},{\"name\":\"coexist_native_index\",\"index\":{\"name\":\"coexist_native_index\",\"path\":\"/workspace/scratch/96be4b2d4f31/scope2303_v1/coexist-transport-v4/index.json\",\"pin\":{\"bytes\":824670,\"sha256\":\"2118166a2cd6863315a325012f0d724c17d6749043ef24a48949b02a58bc6c65\",\"git_blob_sha1\":\"fbc8f5681e541db1e1561053791b025403c01ce3\"}},\"parts\":[{\"name\":\"archive-000.b64\",\"bytes\":400000,\"sha256\":\"bd383d418da6e3642d371aefc8712ab3d828d74ae49febe07013958a6614a8e6\",\"git_blob_sha1\":\"1bb0bfa8d14615edb1e29a71937fd2ed2df66e5c\"},{\"name\":\"archive-001.b64\",\"bytes\":400000,\"sha256\":\"a1d20b33c8007a51c47bf3c0c5a29a1c169dd2bbcd62d04bd32b50a0539c9a9e\",\"git_blob_sha1\":\"0b976832c63ab2897856f5c23eb77f5ca6d3be15\"},{\"name\":\"archive-002.b64\",\"bytes\":323904,\"sha256\":\"9a2c3861d5a3a773bd6cedf228ac9e0cb4bdf2ce19fb4c8348dd77b7dbc6fd2a\",\"git_blob_sha1\":\"2e5e18c66bac66e62bf3d7d070b59e7d9e651b68\"}],\"archive_path\":\"/workspace/scratch/96be4b2d4f31/scope2303_v1/coexist-execution-v4/complete.tar.xz\",\"expected_success\":true,\"manifest\":null},{\"name\":\"coexist_pure_index\",\"index\":{\"name\":\"coexist_pure_index\",\"path\":\"/workspace/scratch/96be4b2d4f31/scope2303_v1/coexist-pure-transport-v4/index.json\",\"pin\":{\"bytes\":438766,\"sha256\":\"306b2a2af9bb1a5634bc268c65e53cbd489c6ba8ac68d557de29dd8191f11e42\",\"git_blob_sha1\":\"e3d71097ffb86153249ac2cfbf104cd6e62bb1a3\"}},\"parts\":[{\"name\":\"archive-000.b64\",\"bytes\":400000,\"sha256\":\"39389c7873e416e1375304bf316a96ada575de6b75550dfa92239adc9a146714\",\"git_blob_sha1\":\"78e138ede2fbfea777f9d6cfda1718159f4335e8\"},{\"name\":\"archive-001.b64\",\"bytes\":400000,\"sha256\":\"30ce87515150a01d4e922182d3070ba9fc175e6448817b0bba0c764c302ee744\",\"git_blob_sha1\":\"688ef0345c8a2ea0b9dcea99fbca2b459dc0eff2\"},{\"name\":\"archive-002.b64\",\"bytes\":192808,\"sha256\":\"308a17998b3d73f3e2a8f4876bd2c30203f9cf4b56d98b14c5324eb0f2942145\",\"git_blob_sha1\":\"f2caa530231716c848eb9e00185a4700344ac8b7\"}],\"archive_path\":\"/workspace/scratch/96be4b2d4f31/scope2303_v1/coexist-replay-v4/complete.tar.xz\",\"expected_success\":true,\"manifest\":null},{\"name\":\"narrow_native_index.json\",\"index\":{\"name\":\"narrow_native_index.json\",\"path\":\"/workspace/scratch/96be4b2d4f31/scope2303_v1/narrow144-transport-v1/index.json\",\"pin\":{\"bytes\":116158,\"sha256\":\"023b337da434c783dce9eba9de818e2f7efb683478270b6704cf5d42e32b56b3\",\"git_blob_sha1\":\"d2f55eb37e45ae99dc99a20ff017f08fbcca231c\"}},\"parts\":[{\"name\":\"archive-000.b64\",\"bytes\":400000,\"sha256\":\"c9dc9ab2baf2fcfc527c6e9d7ccf39552fa817091172e01128c4e3a82d2e88d1\",\"git_blob_sha1\":\"86221ab1d8bb8ca5ea301711793f5f88c88af7a9\"},{\"name\":\"archive-001.b64\",\"bytes\":400000,\"sha256\":\"da7bc0cef3666fbcfd31a74b53d40b680ac5229965782cb862c34668369ba859\",\"git_blob_sha1\":\"eb58b1f4ef3f2a912fb62b6bbe3bcbb09a8ca53e\"},{\"name\":\"archive-002.b64\",\"bytes\":400000,\"sha256\":\"c3cbaca355cfd8c042acb5b44efcac70c262e120a212cea7aed15ef0d034a58f\",\"git_blob_sha1\":\"96da3c385114dbcbcbd04946e12b84a749425e7e\"},{\"name\":\"archive-003.b64\",\"bytes\":400000,\"sha256\":\"ffa5c80bcee23d6240faaed3dfa7997dc4f084cf201d28d95bf9a811b87ecd7e\",\"git_blob_sha1\":\"e1d272fa9cb4f2264b7c99926bb79780b7348480\"},{\"name\":\"archive-004.b64\",\"bytes\":8028,\"sha256\":\"340246f3b05b736cf9e719443687ef0df5c4c94422efcb94956f3b3a1ddbe5de\",\"git_blob_sha1\":\"f8fbdfbcb0034d0906a8a35e1dcb9f238a72f62f\"}],\"archive_path\":\"/workspace/scratch/96be4b2d4f31/scope2303_v1/narrow144-execution-v1/complete.tar.xz\",\"expected_success\":true,\"manifest\":{\"path\":\"/workspace/scratch/96be4b2d4f31/scope2303_v1/narrow144-transport-v1/manifest.json\",\"pin\":{\"bytes\":911890,\"sha256\":\"e9473493493a2652e594280670c756a85c49ddec61e2b25c762ba08078477dea\",\"git_blob_sha1\":\"76eae156600d08540a006af3007cdd247a5a7f91\"}}},{\"name\":\"narrow_pure_index.json\",\"index\":{\"name\":\"narrow_pure_index.json\",\"path\":\"/workspace/scratch/96be4b2d4f31/scope2303_v1/narrow144-pure-transport-v1/index.json\",\"pin\":{\"bytes\":917229,\"sha256\":\"a922e7d9e32ae9aa6ae684db9fbde415938ab7e0901a710b40882238ebfb838e\",\"git_blob_sha1\":\"4855d4e5c9215e598f3672834eeb41aa5d18d85d\"}},\"parts\":[{\"name\":\"archive-000.b64\",\"bytes\":400000,\"sha256\":\"c9dc9ab2baf2fcfc527c6e9d7ccf39552fa817091172e01128c4e3a82d2e88d1\",\"git_blob_sha1\":\"86221ab1d8bb8ca5ea301711793f5f88c88af7a9\"},{\"name\":\"archive-001.b64\",\"bytes\":400000,\"sha256\":\"da7bc0cef3666fbcfd31a74b53d40b680ac5229965782cb862c34668369ba859\",\"git_blob_sha1\":\"eb58b1f4ef3f2a912fb62b6bbe3bcbb09a8ca53e\"},{\"name\":\"archive-002.b64\",\"bytes\":400000,\"sha256\":\"e5702d3327afbd65b5aeeb37b474133089c6fe9b2c04d37029af9f7029cf4253\",\"git_blob_sha1\":\"49af38f18574b02ff743358a6a17f6105bd3d037\"},{\"name\":\"archive-003.b64\",\"bytes\":90492,\"sha256\":\"d0f779efe49aa853a33f1f496e6589549c6d080aebf01d5f05dc6c7e2e8e296a\",\"git_blob_sha1\":\"dbc86c119acfa2676ad9512fc31c099ad98cc960\"}],\"archive_path\":\"/workspace/scratch/96be4b2d4f31/scope2303_v1/narrow144-pure-v1/complete.tar.xz\",\"expected_success\":true,\"manifest\":{\"path\":\"/workspace/scratch/96be4b2d4f31/scope2303_v1/narrow144-pure-transport-v1/manifest.json\",\"pin\":{\"bytes\":21127,\"sha256\":\"7d2c982b0ee21a2ac3ed8a6df982aa31a5b7193ca5ff22996196a26116fb5a56\",\"git_blob_sha1\":\"879ec22db3d66de9cf765178a389ec9ade6bfbb0\"}}},{\"name\":\"coexist_failed_1_index\",\"index\":{\"name\":\"coexist_failed_1_index\",\"path\":\"/workspace/scratch/96be4b2d4f31/scope2303_v1/coexist-transport-v1/index.json\",\"pin\":{\"bytes\":578874,\"sha256\":\"6b7e8f5ec056af6dbbd3878554f0fdb34f63f880f7c3f117bd1641f99a31f208\",\"git_blob_sha1\":\"7b36d0b2fe9edb749a92666aca11f2df9c92cc71\"}},\"parts\":[{\"name\":\"archive-000.b64\",\"bytes\":400000,\"sha256\":\"f1c139adbcc619c2949bd46d3f531d6b34e303270595da54b833ae62de240502\",\"git_blob_sha1\":\"22d9af91da742a0243716a36c90b12a5e5a4667a\"},{\"name\":\"archive-001.b64\",\"bytes\":400000,\"sha256\":\"a7d98d5fb7e8d8d26608d78090cc3973f2a7be45132ddfd1989d3e64553966ca\",\"git_blob_sha1\":\"631d4f02ea4b76636fc34eac9fa4e8cb7854a920\"},{\"name\":\"archive-002.b64\",\"bytes\":78312,\"sha256\":\"f379d50f9b00aebc5d26b181a77e146349d6c8ea2851c446b0b02ea2e4c4f2db\",\"git_blob_sha1\":\"c4dfb1f1f172696d350317988813f3a123a231fe\"}],\"archive_path\":\"/workspace/scratch/96be4b2d4f31/scope2303_v1/coexist-execution-v1/complete.tar.xz\",\"expected_success\":false,\"manifest\":null},{\"name\":\"coexist_failed_2_index\",\"index\":{\"name\":\"coexist_failed_2_index\",\"path\":\"/workspace/scratch/96be4b2d4f31/scope2303_v1/coexist-transport-v2/index.json\",\"pin\":{\"bytes\":676702,\"sha256\":\"2b36d08ffba6d65870054b3b3fdc9f42e418fd17539fe7b58d1f86e72a5039ac\",\"git_blob_sha1\":\"60122e2514badb6e5632678db61e87da9210993e\"}},\"parts\":[{\"name\":\"archive-000.b64\",\"bytes\":400000,\"sha256\":\"e193abc28bfaf013652dbe815317c76884cf77cf51fcf5fc278234697ea86de4\",\"git_blob_sha1\":\"e446fe74475b090f8c58716a45b41444aed0f0f5\"},{\"name\":\"archive-001.b64\",\"bytes\":400000,\"sha256\":\"7125d88a81225176aa518bcbf921bcb3e52bb15a2b54bb514975bc47962b6e16\",\"git_blob_sha1\":\"067aa1485eb72eb649ab7a10c819013470763bb2\"},{\"name\":\"archive-002.b64\",\"bytes\":127824,\"sha256\":\"6218f1ea9ba1c3e7284abb619b06479e2dbbad8519d58ef73c9a5aeac0fde1c2\",\"git_blob_sha1\":\"a9e76c871b198e6531507b00c1be2ad1e6ddd812\"}],\"archive_path\":\"/workspace/scratch/96be4b2d4f31/scope2303_v1/coexist-execution-v2/complete.tar.xz\",\"expected_success\":false,\"manifest\":null},{\"name\":\"coexist_failed_3_index\",\"index\":{\"name\":\"coexist_failed_3_index\",\"path\":\"/workspace/scratch/96be4b2d4f31/scope2303_v1/coexist-transport-v3/index.json\",\"pin\":{\"bytes\":680089,\"sha256\":\"2339cee2135e5e1c1f8621be5945ff7d5f608ccc90d733a3d7ce336a13740e6d\",\"git_blob_sha1\":\"13f43e5918e97773bd21dd5408c033a40a1a1e5d\"}},\"parts\":[{\"name\":\"archive-000.b64\",\"bytes\":400000,\"sha256\":\"b82338bc5de6993723b35609e5a64d86fb5dce4b1de4f7ae4c6d116c84645a23\",\"git_blob_sha1\":\"5ddb7269f0d8b01fa16faf7af5ee6a97c0537d6a\"},{\"name\":\"archive-001.b64\",\"bytes\":400000,\"sha256\":\"6961cb3c6c111ca0485b264eaff8f7a46a2f1c81e9e87afe4e9d58d5ffca690c\",\"git_blob_sha1\":\"8c486e3442dbe9834076f192cf789cf145c43791\"},{\"name\":\"archive-002.b64\",\"bytes\":139948,\"sha256\":\"dd6edf04d4be2187b2e88a4d89b82c089f519204b02c9d52ddc57210e37b3751\",\"git_blob_sha1\":\"389363fa2078858624b6b1a1d9151c04936b5c40\"}],\"archive_path\":\"/workspace/scratch/96be4b2d4f31/scope2303_v1/coexist-execution-v3/complete.tar.xz\",\"expected_success\":false,\"manifest\":null}],\"source_reviews\":[{\"name\":\"saved-native-derivation.json\",\"path\":\"/workspace/scratch/96be4b2d4f31/root_common2303_review_v804/inputs/saved-native-derivation.json\",\"pin\":{\"bytes\":37698,\"sha256\":\"e3853d841d3b27f736f1b6e8d3c0fe28071cb49979289b4334c0c0bf521979c6\",\"git_blob_sha1\":\"0b730113f0f44a5e3a8049aba79927f5ffbead7d\"}},{\"name\":\"saved-full-derivation.json\",\"path\":\"/workspace/scratch/96be4b2d4f31/root_common2303_review_v804/inputs/saved-full-derivation.json\",\"pin\":{\"bytes\":84194,\"sha256\":\"7c598c6fa4928172fbb659af015cd558e90bb9c299c09057db6c5229ea4c1138\",\"git_blob_sha1\":\"58fce6f5f59610050b34a08054ccb953221750e8\"}},{\"name\":\"coexist-v1.json\",\"path\":\"/workspace/scratch/96be4b2d4f31/root_common2303_review_v804/inputs/coexist-v1.json\",\"pin\":{\"bytes\":259680,\"sha256\":\"bcd9202caeac16fe5dd85c933149899145d4bf7d364f99c857c11c1d5d1c8c10\",\"git_blob_sha1\":\"18f34d2244a78f0aa4b4fc1af92be93c8057b4c3\"}},{\"name\":\"coexist-v2.json\",\"path\":\"/workspace/scratch/96be4b2d4f31/root_common2303_review_v804/inputs/coexist-v2.json\",\"pin\":{\"bytes\":309240,\"sha256\":\"750eb77d5046af5a97735360d65533a0b082d30ab3dde18d0d9c8a23f4514f28\",\"git_blob_sha1\":\"60936ea364ca1f9dc00f14e5e0d9d420859226bd\"}},{\"name\":\"coexist-v3.json\",\"path\":\"/workspace/scratch/96be4b2d4f31/root_common2303_review_v804/inputs/coexist-v3.json\",\"pin\":{\"bytes\":405784,\"sha256\":\"89fb84c85dd994c3a05c37fed4e80deaa8d54554fb51daf93c08fe25380fb6bd\",\"git_blob_sha1\":\"0d6d09a84e97f6e2e7737fdd389581f2fded9d8e\"}},{\"name\":\"coexist-v4.json\",\"path\":\"/workspace/scratch/96be4b2d4f31/root_common2303_review_v804/inputs/coexist-v4.json\",\"pin\":{\"bytes\":362195,\"sha256\":\"b2c12409e90d3dfb0dd1c2130b94d928e25ed4c3ba563c2d4e3772a06058fdcd\",\"git_blob_sha1\":\"bc49ef925524270050eb9c6a23fa473a8e5b835b\"}},{\"name\":\"narrow-source.json\",\"path\":\"/workspace/scratch/96be4b2d4f31/root_common2303_review_v804/inputs/narrow-source.json\",\"pin\":{\"bytes\":1042967,\"sha256\":\"013953cfc8e66252dce0649add13e45dd31efe8bf78924bf6059a6468e2308a6\",\"git_blob_sha1\":\"52556a638e7a9a9cfdecc201a01df83d6456bf12\"}},{\"name\":\"narrow-full17.json\",\"path\":\"/workspace/scratch/96be4b2d4f31/root_common2303_review_v804/inputs/narrow-full17.json\",\"pin\":{\"bytes\":1307435,\"sha256\":\"9844f09b90b80fd4c6a3a8c090ccabadb36cca2d821041222ab23c5b984b9821\",\"git_blob_sha1\":\"206c2a185098d18922226c3417fc44cf70061ab4\"}},{\"name\":\"official-narrow.json\",\"path\":\"/workspace/scratch/96be4b2d4f31/root_common2303_review_v804/inputs/official-narrow.json\",\"pin\":{\"bytes\":1358088,\"sha256\":\"4384d25313a5d2739d1be1825770f40a01411d5aaf441810a2c6e1f1407ae01b\",\"git_blob_sha1\":\"d808fae035c2466075425a0f1da325d9a72234b9\"}}],\"candidate\":{\"git_blob_sha1\":\"bff511af98a3dbd7c86da4f2ef6aa1ac4bb878f8\",\"bytes\":7187397,\"sha256\":\"20dcabfcdd51ff619f20cce4f2eb3c7cbb53264b71904d0a3443a60c5e699c1f\"}}")
ROOT=Path('/tmp/heptatorch_root_common2303_records_v809')
ROOT.mkdir()
def need(ok,message):
 if not ok:raise AssertionError(message)
def pin(raw):
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def matches(raw,wanted):
 actual=pin(raw)
 for key in ('bytes','sha256','git_blob_sha1'):
  if key in wanted:need(actual[key]==wanted[key],('complete original identity',key,actual,wanted))
 return actual
def unique(pairs):
 result={}
 for key,value in pairs:need(key not in result,('duplicate JSON key',key));result[key]=value
 return result
def obj(raw):return json.loads(raw,object_pairs_hook=unique)
def sig(s):return [s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
inputs=[]
def read(path,wanted=None):
 p=Path(path);s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1,('regular fixed input',str(p)))
 with p.open('rb')as f:
  need(sig(os.fstat(f.fileno()))==sig(s),'same input fd');raw=f.read();need(sig(os.fstat(f.fileno()))==sig(s),'complete input fd')
 need(sig(p.lstat())==sig(s)and len(raw)==s.st_size,'stable original input through EOF')
 ident=matches(raw,wanted or {})
 inputs.append(dict(path=str(p),**ident,current_physical=sig(s)))
 return raw
def text(value):return value if isinstance(value,str)else value['text']
def functions(source):
 lines=source.splitlines(keepends=True)
 return {n.name:''.join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(source).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
def inverse(before,after,edits):
 edits=[dict(before=e[0],after=e[1]) if isinstance(e,(list,tuple)) and len(e)==2 else e for e in edits]
 current=before;counts=[]
 for row in edits:
  a,b=row['before'],row['after'];count=current.count(a);need(a and b and count>0,'nonempty declared edit')
  if 'count'in row:need(count==row['count'],'exact declared occurrence count')
  counts.append(count);current=current.replace(a,b)
 need(current==after,'complete forward body')
 for row,count in reversed(list(zip(edits,counts))):
  need(current.count(row['after'])==count,'exact complete reverse count')
  current=current.replace(row['after'],row['before'])
 need(current==before,'complete original body restored')
 return len(edits)
(ROOT/'input-contract.json').write_text(json.dumps(CONFIG,sort_keys=True,indent=2)+'\n')
summaries=[];member_sets={}
for spec in CONFIG['archives']:
 ip=Path(spec['index']['path']);iraw=read(ip,spec['index']['pin']);idx=obj(iraw)
 chunks=[]
 for row in spec['parts']:chunks.append(read(ip.parent/row['name'],row))
 encoded=b''.join(chunks);matches(encoded,idx['encoded'])
 if 'parts'in idx:
  need([x['name']for x in idx['parts']]==[x['name']for x in spec['parts']],'exact original carrier order')
 archive=base64.b64decode(encoded,validate=True);matches(archive,idx['archive'])
 need(read(spec['archive_path'],idx['archive'])==archive,'reassembled and original archive identical')
 small=idx.get('small_full_originals',idx.get('original_small_texts',idx.get('small_originals',{})))
 if 'manifest_text'in idx:manifest_raw=idx['manifest_text'].encode()
 elif spec['manifest']:
  manifest_raw=read(spec['manifest']['path'],spec['manifest']['pin']);matches(manifest_raw,idx['manifest'])
 else:manifest_raw=text(small['complete-manifest.json']).encode()
 manifest=obj(manifest_raw);members=manifest['members']
 need(len(members)==manifest['files'],'complete original manifest count')
 limit=manifest['bytes']+len(members)*16384+(10<<20)
 decoder=lzma.LZMADecompressor();tarraw=decoder.decompress(archive,max_length=limit)
 need(decoder.eof and not decoder.unused_data,'one complete bounded original XZ stream')
 actual={};reports={};retained={}
 with tarfile.open(fileobj=io.BytesIO(tarraw),mode='r:')as tf:
  for entry in tf.getmembers():
   name=entry.name;rel=PurePosixPath(name)
   need(entry.isfile()and not rel.is_absolute()and '..'not in rel.parts and str(rel)==name and name not in actual,'unique regular exact original member')
   need(name in members,('no unexpected original member',name))
   stream=tf.extractfile(entry);need(stream is not None,'complete member stream')
   body=stream.read();wanted=members[name]
   ident=matches(body,wanted)
   need(len(body)==entry.size and entry.mode==wanted['mode'],'complete original member mode/size')
   actual[name]=dict(**ident,mode=entry.mode)
   if name in small:
    original=text(small[name]).encode();need(body==original,('full original body in index',name));retained[name]=body
   if name in ('native/report.json','process/runner.json','process/runner.stdout','process/runner.stderr')or name.startswith('saved20-')and name.endswith(('/report.json','/differences.json')):
    retained[name]=body
    if name.endswith('.json'):reports[name]=obj(body)
  need(all(v==0 for v in tarraw[tf.offset:]),'complete original TAR ends in padding only')
 need(set(actual)==set(members)and sum(x['bytes']for x in actual.values())==manifest['bytes'],'every original complete body and no missing members')
 for name,value in small.items():
  b=text(value).encode()
  if isinstance(value,dict):matches(b,value)
  if name=='complete-manifest.json':need(b==manifest_raw,'same external full manifest')
  else:need(name in actual and retained.get(name)==b,('whole small record in archive',name))
 process=reports.get('process/runner.json');nr=reports.get('native/report.json')
 if process:
  need(process['stdout_EOF']is True and process['stderr_EOF']is True and process['forced_cleanup']is False,'original complete terminal streams without forced cleanup')
  need((process['exit_code']==0)==spec['expected_success'],'original success/failure identity preserved')
  for label in ('stdout','stderr'):
   b=retained['process/runner.'+label]
   need(len(b)==process[label+'_bytes']and hashlib.sha256(b).hexdigest()==process[label+'_sha256'],'all original terminal stream bytes')
 if nr:
  need(nr['status'].startswith('PASS')==spec['expected_success'],'failed original tests are not relabelled')
 if spec['name']=='saved_native_index':
  need([nr[k]for k in ('completed_cases','frames','owners','snapshots','snapshot_fields','alias_relations','controls')]==[20,1320,4220,2670,45390,5165,620],'entire original20 census')
 if spec['name']in ('coexist_native_index','coexist_pure_index'):
  need([nr[k]for k in ('completed_cases','frames','owner_reads')]==[16,1088,3314]and nr['errors']==[],'all same-image16 complete cases')
 if spec['name'].startswith('narrow_'):
  need([nr[k]for k in ('recipes','lifecycles','frames','owners','snapshots','fields')]==[72,144,2160,3168,1152,19584],'whole own2303 narrow population')
 if spec['name']=='saved_full_index':
  full=reports['saved20-full17-v1/report.json'];need(full['difference_count']==0 and reports['saved20-full17-v1/differences.json']==[],'original strict full17 no differences')
  need(full['native_elf_sha256']=='2a153c1cb2546d8a3a06f4df8e61e3a42b035824ed0394b2857688e518c08c49'and full['counts']['cases']==20 and full['counts']['timeline_fields']==45390,'same image original20 actual comparison')
 member_sets[spec['name']]=actual
 heads={name:{k:v for k,v in value.items()if v is None or isinstance(v,(str,int,float,bool))}for name,value in reports.items()if isinstance(value,dict)}
 summaries.append(dict(name=spec['name'],index=pin(iraw),archive=pin(archive),manifest=pin(manifest_raw),files=len(actual),bytes=sum(x['bytes']for x in actual.values()),all_original_modes_and_three_field_body_identities_checked=True,complete_member_table=pin((json.dumps(actual,sort_keys=True,separators=(',',':'))+'\n').encode()),original_process=process,original_report_scalars=heads,expected_success=spec['expected_success'],physical_history_not_rebound_to_current_inode=True))
 print(json.dumps(dict(archive=spec['name'],files=len(actual),bytes=sum(x['bytes']for x in actual.values()),status='PASS_COMPLETE_ORIGINAL_ARCHIVE_READ'),sort_keys=True),flush=True)
reviews={row['name']:obj(read(row['path'],row['pin']))for row in CONFIG['source_reviews']}
embedded=0;embedded_bytes=0
for name,review in reviews.items():
 for path,value in review.get('files',{}).items():
  if isinstance(value,dict)and'text'in value:
   body=value['text'].encode();matches(body,value);embedded+=1;embedded_bytes+=len(body)
d=reviews['saved-native-derivation.json'];inverse(d['qualify']['before'],d['qualify']['after'],d['qualify']['edits'])
oldf,newf=functions(d['qualify']['before']),functions(d['qualify']['after'])
need(set(oldf)==set(newf)and all(oldf[k]==newf[k]for k in oldf if k!='bind'),'all native Saved case/control function bodies unchanged')
for name,wanted in d['preserved25'].items():
 got=member_sets['saved_native_index']['execution-source/'+name]
 for k in ('bytes','sha256','git_blob_sha1'):
  if k in wanted:need(got[k]==wanted[k],('complete preserved native source',name,k))
s=reviews['saved-full-derivation.json']
for key in ('pure','comparison'):
 row=s[key];inverse(row['whole_before'],row['whole_after'],row['edits'])
 old_functions,new_functions=functions(row['whole_before']),functions(row['whole_after'])
 need(set(old_functions)==set(new_functions),'same full function population')
 for edit in row['edits']:
  need(len(edit['before'])==len(edit['after'])==64 and set(edit['before']+edit['after'])<=set('0123456789abcdef'),'only exact declared identity SHA literals change')
 for function_name,body in old_functions.items():
  rebound=body
  for edit in row['edits']:rebound=rebound.replace(edit['before'],edit['after'])
  need(rebound==new_functions[function_name],('all function statements preserved except the declared identity literals',key,function_name))
co=[reviews['coexist-v'+str(i)+'.json']for i in range(1,5)]
for i,current in enumerate(co):
 need(len(current['files'])==19,'complete19 coexistence sources')
 for name,value in current['files'].items():
  arc='coexist_native_index'if i==3 else'coexist_failed_'+str(i+1)+'_index'
  got=member_sets[arc]['execution-source/'+name]
  need(got['bytes']==value['bytes']and got['sha256']==value['sha256'],('actual original execution source',i,name))
 if i:
  previous=co[i-1];changed={k for k in current['files']if current['files'][k]['text']!=previous['files'][k]['text']}
  need(changed=={'coexist.py','source-manifest.json'},'only the new mixed test and its exact source census change')
  inverse_record=current.get('whole_inverse',current)
  inverse(previous['files']['coexist.py']['text'],current['files']['coexist.py']['text'],[e for e in inverse_record['edits']if e.get('path','coexist.py')=='coexist.py'])
hia=read('/workspace/scratch/96be4b2d4f31/scope2303_v1/aggregate.hepta',CONFIG['candidate']).decode()
causal=[]
for current in co:
 for group in ('causal_function_bodies','causal_whole_functions'):
  for name,row in current.get(group,{}).items():
   body=text(row);actual_name=body.split('(',1)[0].split()[1];marker='fn '+actual_name+'('
   need(hia.count('\n'+marker)==1 or hia.startswith(marker),'one exact whole causal HIA function')
   start=hia.index(marker);end=hia.index('\nend\n',start)+5
   need(hia[start:end]==body,('entire causal function from fixed product',name))
   matches(body.encode(),row if isinstance(row,dict)else{})
   causal.append(dict(name=actual_name,**pin(body.encode())))
narrow=reviews['narrow-source.json'];need(len(narrow['files'])==41,'complete41 narrow source population')
for name,row in narrow['files'].items():
 raw=read(Path('/workspace/scratch/96be4b2d4f31/scope2303_v1/narrow144-source-v1')/name,row)
 if'text'in row:need(raw==row['text'].encode(),'whole narrow source equality')
need(narrow['numeric_or_lifecycle_predicate_changes']is False,'no numerical predicate edits')
strict=reviews['narrow-full17.json'];sf=strict['files']
rd=obj(sf['narrow144-full17-reader-v1/reference-derivation.json']['text'])
inverse(rd['before'],rd['after'],rd['edits'])
need(rd['after']==sf['narrow144-full17-v1/retained-reference.py']['text'],'entire retained reference derivative')
original_comparer=sf['narrow144-full17-v1/original-compare-reference.py']['text']
official_comparer=read('/workspace/scratch/96be4b2d4f31/native_narrow60002_reference_actual_v1/recovered-v1/payload/reference-repository/tests/rankn_narrow_copy60002_v1/compare_reference.py',sf['narrow144-full17-v1/original-compare-reference.py'])
need(official_comparer==original_comparer.encode(),'whole original official comparer file bytes')
start=original_comparer.index('def reference(');end=original_comparer.index('\ndef main():',start)
need(original_comparer[start:end]==rd['before'],'entire original reference admission function')
derivation=obj(sf['narrow144-full17-v1/read-derivation.json']['text'])
need(functions(original_comparer)['main']==derivation['complete_unchanged_main'],'whole original numerical main byte identical')
old,new=functions(rd['before']),functions(rd['after'])
need(set(old)==set(new),'same reference function population')
changed_reference=[k for k in old if old[k]!=new[k]]
need(changed_reference==['reference']and len(rd['edits'])==2,'exactly two read statements in one original admission function change')
need(strict['actual_execution']['terminal']['exit_code']==0 and strict['original_main_unchanged']is True and strict['no_body_fabrication']is True,'actual finite strict comparison and explicit custody boundary')
result=dict(schema='heptatorch.root-common2303-complete-original-records-and-source-review.v809',status='PASS_NINE_COMPLETE_ORIGINAL_ARCHIVES_AND_SOURCE_INVERSES',candidate=CONFIG['candidate'],ELF_sha256='2a153c1cb2546d8a3a06f4df8e61e3a42b035824ed0394b2857688e518c08c49',archives=summaries,complete_regular_files=sum(x['files']for x in summaries),complete_regular_bytes=sum(x['bytes']for x in summaries),current_whole_input_records=inputs,all_nine_complete_XZ_and_TAR_streams_checked=True,embedded_whole_source_files=embedded,embedded_source_bytes=embedded_bytes,whole_saved_native_and_pure_comparison_inverses=True,all_three_failed_coexistence_originals_and_full_successor_edits_retained=True,full_causal_HIA_functions=causal,narrow_complete_source_inputs=41,original_narrow_comparer_file_byte_identical=True,original_narrow_comparer_main_byte_identical=True,exact_archive_admission_substitutions=2,changed_reference_admission_functions=changed_reference,source_reviews=CONFIG['source_reviews'],no_native_Torch_or_compiler_executed=True,original_reference_full_private_binary_bodies_not_claimed=True,no_full_contract_or_default_qualification_transferred=True)
raw=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode();(ROOT/'report.json').write_bytes(raw)
print(json.dumps(dict(status=result['status'],report=pin(raw),files=result['complete_regular_files'],bytes=result['complete_regular_bytes']),sort_keys=True))
