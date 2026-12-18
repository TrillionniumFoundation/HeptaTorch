"""Execute all fixed original CLI bodies against their complete existing outputs.

The only source edit assigns the original parsed output argument a bounded
readback object. No producer/checker/numerical body is replaced.
"""
import ast
import contextlib
import io
import os
from pathlib import Path
import sys
import types

class ComparedFile:
    def __init__(self,view,path):
        self.view,self.path=view,Path(path)
        self.view.need(self.path.relative_to(view.root).as_posix() in view.expected,"declared complete output file")
    def __fspath__(self):return str(self.path)
    def __str__(self):return str(self.path)
    @property
    def parent(self):return ComparedDirectory(self.view,self.path.parent)
    def open(self,mode="r",*args,**kwargs):
        self.view.need(mode=="xb" and not args and not kwargs,"only original exclusive binary writer")
        return ComparedWriter(self.view,self.path)
    def write_bytes(self,raw):
        self.view.accept(self.path,raw)
        return len(raw)
    def read_bytes(self):
        return self.view.K.read(self.path,mode=0o644)[0]
    def chmod(self,mode,*args,**kwargs):
        self.view.need(type(mode) is int and mode==0o644 and not args and not kwargs,"original output mode request")
        self.view.K.read(self.path,mode=mode)
        self.view.mode_checks.add(self.path.relative_to(self.view.root).as_posix())

class ComparedWriter(io.BytesIO):
    def __init__(self,view,path):
        super().__init__()
        self.view,self.path=view,path
    def close(self):
        if not self.closed:self.view.accept(self.path,self.getvalue())
        super().close()

class ComparedDirectory:
    def __init__(self,view,path):
        self.view,self.path=view,Path(path)
        self.view.need(self.path in view.directories,"declared original output directory")
    def __fspath__(self):return str(self.path)
    def __str__(self):return str(self.path)
    def __truediv__(self,name):
        self.view.need(type(name) is str and name and not Path(name).is_absolute() and ".." not in Path(name).parts,"bounded output child")
        target=self.path/name
        if target in self.view.directories:return ComparedDirectory(self.view,target)
        return ComparedFile(self.view,target)
    @property
    def parent(self):return ComparedDirectory(self.view,self.path.parent)
    def mkdir(self,mode=0o777,parents=False,exist_ok=False):
        self.view.need(type(mode) is int and mode==0o777 and type(parents) is bool and type(exist_ok) is bool,"exact original mkdir API")
        self.view.need(self.path.is_dir() and not self.path.is_symlink() and self.path.resolve(strict=True)==self.path,"existing canonical original output directory")
        self.view.mkdir_observations.append({"path":str(self.path),"mode":mode,"parents":parents,"exist_ok":exist_ok})

class Outputs:
    def __init__(self,K,root,expected):
        self.K,self.need,self.root,self.expected=K,K.need,Path(root),set(expected)
        self.need(self.root.is_absolute() and self.root.resolve(strict=True)==self.root and self.root.is_dir(),"canonical original output")
        self.before=K.census(self.root)
        self.need(set(self.before)==self.expected,"complete exact original output population")
        self.consumed=set();self.mode_checks=set();self.mkdir_observations=[]
        self.directories={self.root}
        for name in self.expected:
            self.need(name and not Path(name).is_absolute() and ".." not in Path(name).parts,"safe declared output")
            p=(self.root/name).parent
            while p!=self.root:
                self.directories.add(p);p=p.parent
        actual_directories={self.root}|{p for p in self.root.rglob("*") if p.is_dir()}
        self.need(actual_directories==self.directories,"no undisclosed output directories")
        for row in self.before.values():
            self.need(row["mode"]==0o644,"original output file creation mode")
        self.output=ComparedDirectory(self,self.root)
    def accept(self,path,raw):
        self.need(type(raw) is bytes,"complete original binary output")
        name=Path(path).relative_to(self.root).as_posix()
        self.need(name in self.expected and name not in self.consumed,"every output exactly once")
        actual,row=self.K.read(path,self.before[name],0o644)
        self.need(actual==raw and self.K.same(row,self.before[name]),"whole original output bytes and identity reproduced")
        self.consumed.add(name)
    def finish(self):
        self.need(self.consumed==self.expected and self.K.same(self.before,self.K.census(self.root)),"all original output bytes/modes/physical identities unchanged")
        return {"all_complete_outputs_compared":sorted(self.consumed),"complete_output_census":self.before,"original_mode_requests_checked":sorted(self.mode_checks),"original_mkdir_calls":self.mkdir_observations}

def adapt(K,raw,name):
    if name=="source.py":
        old=b"    args=parser.parse_args()\n"
        new=old+b"    args.output=_FACTORY3485_EXACT_OUTPUT_READBACK\n"
    else:
        K.need(name in ("fixture_routes.py","source_relations.py","fixture_controls.py","dispatch_domain.py"),"one fixed original CLI")
        old=b"a=p.parse_args();"
        new=old+b"a.output=_FACTORY3485_EXACT_OUTPUT_READBACK;"
    K.need(raw.count(old)==1 and b"_FACTORY3485_EXACT_OUTPUT_READBACK" not in raw,"one explicit parsed-output substitution")
    at=raw.index(old);derived=raw[:at]+new+raw[at+len(old):]
    K.need(derived[:at]+old+derived[at+len(new):]==raw,"whole original CLI source inverse")
    def bodies(data):
        lines=data.splitlines(keepends=True)
        return {n.name:b"".join(lines[n.lineno-1:n.end_lineno]) for n in ast.parse(data).body if isinstance(n,ast.FunctionDef)}
    before,after=bodies(raw),bodies(derived)
    K.need(set(before)==set(after) and "main" in before,"all original helper definitions")
    unchanged=sorted(set(before)-{"main"})
    K.need(all(before[n]==after[n] for n in unchanged),"every original producer/checker/control helper body unchanged")
    return derived,{"original":K.pin(raw),"derived":K.pin(derived),"edits":[{"offset":at,"old":old.decode(),"new":new.decode()}],"whole_source_inverse":True,"unchanged_complete_helpers":unchanged,"main_change":"only parsed output argument supplied with complete-byte readback object"}

def execute(K,script,expected_source,argv,output,expected_outputs,expected_stdout):
    script=Path(script);raw,source_row=K.read(script,expected_source,0o644)
    K.need(argv[:4]==[sys.executable,"-I","-S","-B"] and argv[4]==str(script),"exact original isolated CLI")
    K.need(argv.count("--output")==1 and argv[argv.index("--output")+1]==str(output),"same original complete output path")
    view=Outputs(K,output,expected_outputs)
    derived,inverse=adapt(K,raw,script.name)
    module=types.ModuleType("factory3485_readback_"+script.stem)
    module.__file__=str(script)
    module.__dict__["_FACTORY3485_EXACT_OUTPUT_READBACK"]=view.output
    name=module.__name__;K.need(name not in sys.modules,"fresh original module identity")
    original_argv=sys.argv;stdout=io.StringIO();stderr=io.StringIO()
    sys.modules[name]=module
    try:
        sys.argv=argv[4:]
        with contextlib.redirect_stdout(stdout),contextlib.redirect_stderr(stderr):
            exec(compile(derived,str(script)+":complete-output-readback","exec",dont_inherit=True,optimize=0),module.__dict__)
            value=module.main()
        K.need(value is None,"original CLI returns normally")
    finally:
        sys.argv=original_argv
        del sys.modules[name]
    text=stdout.getvalue().encode()
    K.need(text==expected_stdout and stderr.getvalue()=="","complete original stdout reproduced and stderr remains empty")
    K.need(K.read(script,expected_source,0o644)[0]==raw and K.same(K.read(script)[1],source_row),"whole original CLI source unchanged")
    return {"status":"PASS_COMPLETE_ORIGINAL_CLI_OUTPUT_REPLAY_ONLY","source":source_row,"source_readback_inverse":inverse,"outputs":view.finish(),"complete_original_stdout":stdout.getvalue(),"native_or_Torch_or_subprocess_started":False}
