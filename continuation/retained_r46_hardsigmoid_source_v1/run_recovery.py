"""Stop and retain the complete SOURCE recovery process before interpreting its result."""
import argparse,hashlib,json,pathlib,sys,types
P="continuation/retained_r46_hardsigmoid_source_v1/"
def load(raw,path,name):
 module=types.ModuleType(name);module.__file__=str(path)
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__);return module
ap=argparse.ArgumentParser(allow_abbrev=False)
for name in("repository","input","input-sha256","retained-root","scope"):ap.add_argument("--"+name,required=True)
a=ap.parse_args();R=pathlib.Path(a.repository);Ipath=pathlib.Path(a.input);O=pathlib.Path(a.scope);T=pathlib.Path(a.retained_root)
assert __debug__ and sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
assert Ipath==R/P/"recovery-input.json"and pathlib.Path.cwd()==R
ir=Ipath.read_bytes();assert hashlib.sha256(ir).hexdigest()==a.input_sha256;I=json.loads(ir)
p=I["programs"]["recover"];path=R/p["path"];raw=path.read_bytes()
assert len(raw)==p["bytes"]and hashlib.sha256(raw).hexdigest()==p["sha256"]and hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==p["blob_sha"]
K=load(raw,path,"_r46_recovery_readback")
K.fixed(Ipath,dict(bytes=len(ir),sha256=a.input_sha256))
p=I["programs"]["supervisor"];path=R/p["path"];S=load(K.fixed(path,p),path,"_r46_outer_original_supervisor")
assert O.is_absolute()and O.is_dir()and not any(x.is_symlink()for x in(O,*O.parents))
D=O/"driver";assert not D.exists();D.mkdir(mode=0o700)
command=[str(pathlib.Path(sys.executable).resolve()),"-I","-S","-B",str(R/I["programs"]["recover"]["path"]),"--repository",str(R),"--input",str(Ipath),"--input-sha256",a.input_sha256,"--retained-root",str(T),"--output",str(O/"recovered")]
receipt=S.execute(command,D,900,cwd=R,mirror_stderr=False)
complete=K.stopped(S,D,receipt,command,900)
report=K.decode(K.read(O/"recovered/report.json"))
assert report["status"]=="PASS_COMPLETE_RETAINED_CURRENT_SOURCE_ONLY"and report["actual_HIA_execution"]is False and report["selected_file_count"]==86
K.save(O/"driver-readback.json",dict(schema="heptatorch.retained-r46.actual-source-parent.v1",status="PASS_ACTUAL_SUPERVISED_SOURCE_RECOVERY_ONLY",complete_original_supervisor=complete,complete_recovery_report=K.fact(O/"recovered/report.json"),actual_HIA_execution=False))
