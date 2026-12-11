def require(ok,message):
    if not ok:raise ValueError(message)

class Inputs:
    def __init__(self):self.files={};self.records=self.files
    def bind(self,path,expected=None):
        path=Path(path).absolute();before=path.lstat()
        require(stat.S_ISREG(before.st_mode) and not path.is_symlink(),'regular physical input: '+str(path))
        raw=path.read_bytes();after=path.stat()
        fields=lambda value:(value.st_dev,value.st_ino,value.st_mode,value.st_size,value.st_mtime_ns,value.st_ctime_ns)
        require(fields(before)==fields(after),'input changed during read: '+str(path))
        row=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(after.st_mode))
        require(expected is None or row['sha256']==expected,'exact input hash: '+str(path))
        require(str(path) not in self.files or self.files[str(path)]==row,'input changed: '+str(path))
        self.files[str(path)]=row
        return raw
    def finish(self):
        for path,row in list(self.files.items()):self.bind(path,row['sha256'])
    recheck=finish
