def read_execution_entry():
 need(len(sys.argv)==3 and sys.orig_argv==[CFG["executable"],"-I","-S","-B",*sys.argv],"exact real file entry argv")
 path=Path(sys.argv[0]);digest=sys.argv[1];size_text=sys.argv[2]
 need(path==Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/root-current192d6-missing179-restoration-file-entry-v3.py") and path.resolve(strict=True)==path,"one exact independent execution source path")
 need(len(digest)==64 and all(c in "0123456789abcdef"for c in digest)and size_text.isascii()and size_text.isdecimal()and str(int(size_text))==size_text,"canonical independent execution source pin")
 size=int(size_text);need(0<size<=131072,"bounded complete execution source")
 fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC)
 try:
  before=os.fstat(fd)
  need(stat.S_ISREG(before.st_mode)and before.st_nlink==1 and stat.S_IMODE(before.st_mode)==0o600 and before.st_uid==before.st_gid==1000,"private single-link execution source")
  with os.fdopen(os.dup(fd),"rb")as stream:body=stream.read(size+1)
  after=os.fstat(fd);named=path.lstat()
  need(signature(before)==signature(after)==signature(named)and before.st_uid==after.st_uid==named.st_uid and before.st_gid==after.st_gid==named.st_gid,"same unchanged execution source descriptor and pathname")
  need(len(body)==size and hashlib.sha256(body).hexdigest()==digest,"complete execution source bytes")
  return body,dict(path=str(path),bytes=size,sha256=digest,mode=0o600,uid=before.st_uid,gid=before.st_gid,signature=[str(x)for x in signature(before)])
 finally:os.close(fd)
