"""Strict file binding and whole original source helpers for saved public-frame playback."""
import ast,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
AUDIT=dict(process_attempts=0,Torch_import_attempts=0)
def hook(event,args):
    if event in("subprocess.Popen","os.system","os.posix_spawn","os.exec","os.spawn"):
        AUDIT["process_attempts"]+=1;raise AssertionError("no process in pure replay")
    if event=="import"and str(args[0]).split(".")[0]=="torch":
        AUDIT["Torch_import_attempts"]+=1;raise AssertionError("no Torch in pure replay")
sys.addaudithook(hook)
def need(ok,message):
    if not ok:raise AssertionError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def js(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def save(p,value):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);raw=value if isinstance(value,bytes)else js(value)
    with p.open("xb")as stream:stream.write(raw)
    p.chmod(0o644)
def identity(s):return[s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
class Ledger:
    def __init__(self):self.rows={}
    def inspect(self,p,expected=None,retain=False):
        p=Path(p).absolute();s=p.lstat()
        need(p.resolve(strict=True)==p and stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink(),"ordinary unmapped complete input")
        h=hashlib.sha256();size=0;pieces=[]
        with p.open("rb")as stream:
            need(identity(os.fstat(stream.fileno()))==identity(s),"opened same whole input")
            while True:
                b=stream.read(1<<20)
                if not b:break
                size+=len(b);h.update(b)
                if retain:pieces.append(b)
            need(identity(os.fstat(stream.fileno()))==identity(s),"stable open whole input")
        need(identity(p.lstat())==identity(s)and size==s.st_size,"stable full path input")
        row=dict(bytes=size,sha256=h.hexdigest(),mode=stat.S_IMODE(s.st_mode),physical=identity(s))
        if expected is not None:
            for k,v in expected.items():need(k in row and row[k]==v,"whole input bound field "+str(p)+"/"+k)
        if str(p)in self.rows:need(row==self.rows[str(p)],"same current input identity")
        else:self.rows[str(p)]=row
        return b"".join(pieces)if retain else row
    def read(self,p,expected=None):return self.inspect(p,expected,True)
    def recheck(self):
        for p,row in list(self.rows.items()):self.inspect(p,row)
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec)
    sys.modules[name]=module;spec.loader.exec_module(module);return module
def whole_definitions(raw,names,namespace,filename):
    tree=ast.parse(raw);nodes=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names]
    need({n.name for n in nodes}==set(names)and len(nodes)==len(names),"all complete original definitions")
    exec(compile(ast.Module(body=nodes,type_ignores=[]),filename,"exec",dont_inherit=True,optimize=0),namespace)
    return {n.name:pin(ast.get_source_segment(raw,n).encode())for n in nodes}
def source_check(ledger,expected_sha):
    raw=ledger.read(HERE/"source-index.json",dict(sha256=expected_sha,mode=0o644));index=json.loads(raw)
    need(index["schema"]=="heptatorch.storagegrowth3845.fixed21422.pure-source.v1","exact pure source schema")
    actual={p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file()}
    need(actual==set(index["files"])|{"source-index.json"},"entire pure source population")
    for name,row in index["files"].items():ledger.inspect(HERE/name,{**row,"mode":0o644})
    S=load(HERE/"basis3845/support.py","fixed21422_whole_original3845_support")
    old=S.source_check()
    need(pin(ledger.read(HERE/"saved_session.py"))==dict(bytes=7527,sha256="f10d392c781ba29182447e67358b8aef4f80c9c60f55aaa8be7a8f85816bbb7d"),"entire actually probed saved-session reader")
    original=ledger.read(HERE/"basis3845/basis1437/admit.py")
    need(pin(original)==dict(bytes=23305,sha256="7b68ab3bd817cf6daa079e919da669cd3dac9522eda316077be71dfc4702c2d1"),"entire frozen original reference admission source")
    return S,dict(source_index=pin(raw),original63_source_gate=old,source_files=len(index["files"])+1)
OLD_ORACLE="independent_exact_integer_modulo_2pow64"
OLD_MESSAGE="Independent signed-axis domain predicate; not an observed Torch exception."
def verify_recorded_result(actual,recorded,reference):
    need(actual["index"]==reference["spec"]["index"]==recorded["index"],"exact original case index")
    need(actual["reference_status"]==reference["status"],"actual fixed reference status")
    expected=dict(actual,oracle_kind=OLD_ORACLE,historical_fixed_Torch_observation_used=False)
    edits=[]
    if reference["status"]=="REJECTED":
        need(actual["reference_message"]==reference["message"]and actual["reference_error_type"]==reference["error_type"]=="IndexError","complete actual fixed exception observation")
        need(recorded.get("reference_message")==OLD_MESSAGE,"explicit prior independent-oracle provenance text")
        expected["reference_message"]=OLD_MESSAGE
        edits.append(dict(field="reference_message",original=OLD_MESSAGE,current=reference["message"]))
    need(expected==recorded,"all recorded native result fields exactly match whole fixed-reference replay")
    restored=dict(recorded)
    need(restored.pop("oracle_kind")==OLD_ORACLE and restored.pop("historical_fixed_Torch_observation_used")is False,"exact two prior independent-oracle provenance fields")
    if reference["status"]=="REJECTED":restored["reference_message"]=reference["message"]
    need(restored==actual,"complete result row forward and inverse with only explicit reference-origin metadata")
    return dict(index=actual["index"],recorded=pin((json.dumps(recorded,sort_keys=True,allow_nan=False)+"\n").encode()),
        fixed_replay=pin((json.dumps(actual,sort_keys=True,allow_nan=False)+"\n").encode()),
        removed_original_provenance=dict(oracle_kind=OLD_ORACLE,historical_fixed_Torch_observation_used=False),
        exception_message_origin_edit=edits,all_native_mathematical_and_physical_fields_equal=True)
