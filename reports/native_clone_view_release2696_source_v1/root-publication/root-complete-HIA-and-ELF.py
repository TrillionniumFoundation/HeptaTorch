import base64,hashlib,json,lzma,re,stat
from pathlib import Path
config=json.loads("{\"root\":\"/data/heptatorch-26f138-root-clone2696-complete-source-elf-v1\",\"package\":\"/data/heptatorch-26f138-root-original76-half47-clone2696-git117-v1/repository/reports/native_clone_view_release2696_source_v1\",\"artifacts\":{\"aggregate-source\":{\"base64\":{\"bytes\":937944,\"sha256\":\"3b8d9259048f5330f4ef421260fd7a4d3f6c22c0960340e8d06da0049462cf15\"},\"complete_original_bytes_restored\":true,\"file\":\"aggregate-source.xz.base64\",\"original\":{\"bytes\":8951677,\"sha256\":\"2d4c1bc3e5625eceef39f07e37349c5d2cb8ecc1934be05de29ba33e0e32377a\"},\"original_path\":\"/data/heptatorch-26f138-clone-view-release2696-candidate01/paired-v1/native-first/runtime.hepta\",\"xz\":{\"bytes\":703456,\"sha256\":\"b45ded4a11e44a7aa751a4b4045152b0baa8928af1c5ebd671815514ed0b9918\"}},\"native-elf\":{\"base64\":{\"bytes\":1173688,\"sha256\":\"3cabff079e0781c4d26424ec892d39347de4ac77c755a83f28b9cd017f526d28\"},\"complete_original_bytes_restored\":true,\"file\":\"native-elf.xz.base64\",\"original\":{\"bytes\":10362880,\"sha256\":\"3091037b375bf81ec65bf96112b720bcac6f6fae0ee52a612e7621ccad86afd0\"},\"original_path\":\"/data/heptatorch-26f138-clone-view-release2696-candidate01/paired-v1/native-first/heptatorch\",\"xz\":{\"bytes\":880264,\"sha256\":\"d5d17a8c015aa059af402c38feec76237066f66410a9cae37ecdba4fc7159f37\"}}}}")
def need(v,m):
 if not v:raise ValueError(m)
def ident(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def whole(path):
 a=path.lstat();need(stat.S_ISREG(a.st_mode) and not path.is_symlink(),'ordinary whole source or ELF')
 raw=path.read_bytes();b=path.lstat()
 need((a.st_size,a.st_mtime_ns,a.st_ctime_ns,a.st_mode)==(b.st_size,b.st_mtime_ns,b.st_ctime_ns,b.st_mode) and len(raw)==a.st_size,'stable whole original')
 return raw,stat.S_IMODE(a.st_mode)
root=Path(config['root']);root.mkdir(parents=True,exist_ok=False);package=Path(config['package']);rows={}
for label,item in config['artifacts'].items():
 raw,_=whole(package/item['file']);need(ident(raw)==item['base64'],'complete actual Git encoded bytes')
 zipped=base64.b64decode(raw.strip(),validate=True);need(ident(zipped)==item['xz'],'complete actual compressed bytes')
 decoder=lzma.LZMADecompressor();content=decoder.decompress(zipped)
 need(decoder.eof and not decoder.unused_data and ident(content)==item['original'],'all source or ELF bytes decoded to exact identity')
 original,mode=whole(Path(item['original_path']));need(content==original,'whole decoded exact2696 original byte equality')
 target=root/('runtime.hepta' if label=='aggregate-source' else 'heptatorch')
 target.write_bytes(content);target.chmod(mode)
 restored,restored_mode=whole(target);need(restored==content and restored_mode==mode,'all complete bytes and original mode restored')
 if label=='aggregate-source':need(len(re.findall(rb'^fn ',content,re.M))==2696,'whole2696 source census')
 else:need(content[:4]==b'\x7fELF','native ELF image')
 rows[label]=dict(**ident(content),mode=mode,complete_Git_and_current_original_equal=True,path=str(target))
report=dict(status='PASS_COMPLETE_GIT_2696_HIA_AND_ELF_BYTES_AND_MODES',files=rows,native_executed=False,Torch_executed=False,numerical_PASS_transferred=False,full_pytorch_rewrite_complete=False)
path=root/'root-complete-source-elf.json';path.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(status=report['status'],proof=dict(path=str(path),**ident(whole(path)[0])))),flush=True)
