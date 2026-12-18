"""Replay fixed source CLI bodies against every complete existing output.

Only the parsed output argument receives a strict comparison object. The
original helper bodies, source predicates and semantic controls remain intact.
"""
import ast
import contextlib
import io
import os
from pathlib import Path
import sys
import types

KINDS={
    'fe-producer':(b'    args = parser.parse_args()\n',b'    args = parser.parse_args();args.output=_FINAL3485_OUTPUT_VIEW\n'),
    'fe-relations':(b'    args = parser.parse_args()\n',b'    args = parser.parse_args();args.output=_FINAL3485_OUTPUT_VIEW\n'),
    'fe-domain':(b'    a = p.parse_args()\n',b'    a = p.parse_args();a.output=_FINAL3485_OUTPUT_VIEW\n'),
    'fe-controls':(b'    args = parser.parse_args()\n',b'    args = parser.parse_args();args.output=_FINAL3485_OUTPUT_VIEW\n'),
    'argument-source':(b'    args=p.parse_args()\n',b'    args=p.parse_args();args.output=_FINAL3485_OUTPUT_VIEW\n'),
    'argument-controls':(b'    run(p.parse_args())\n',b'    args=p.parse_args();args.output=_FINAL3485_OUTPUT_VIEW;run(args)\n'),
}

class BinaryWriter(io.BytesIO):
    def __init__(self,view,path):
        super().__init__();self.view,self.path=view,path
    def close(self):
        if not self.closed:self.view.accept(self.path,self.getvalue())
        super().close()

class TextWriter(io.StringIO):
    def __init__(self,view,path):
        super().__init__();self.view,self.path=view,path
    def close(self):
        if not self.closed:self.view.accept(self.path,self.getvalue().encode('utf-8'))
        super().close()

class Node:
    def __init__(self,view,path):
        self.view,self.path=view,Path(path)
        self.view.need(self.path in view.directories or self.path in view.files,'declared bounded output node')
    def __fspath__(self):return str(self.path)
    def __str__(self):return str(self.path)
    def __truediv__(self,name):
        name=os.fspath(name)
        self.view.need(type(name) is str and name and not Path(name).is_absolute() and '..' not in Path(name).parts,'bounded output child')
        return Node(self.view,self.path/name)
    @property
    def parent(self):return Node(self.view,self.path.parent)
    def exists(self):
        self.view.need(self.path==self.view.argument,'only original fresh-output predicate')
        return False
    def is_symlink(self):return self.path.is_symlink()
    def is_absolute(self):return self.path.is_absolute()
    def resolve(self,strict=False):
        self.view.need(self.path.resolve(strict=True)==self.path,'canonical existing output')
        return self
    def mkdir(self,mode=0o777,parents=False,exist_ok=False):
        self.view.need(self.path in self.view.directories and mode==0o777 and type(parents) is bool and type(exist_ok) is bool,'original directory creation API')
        self.view.need(self.path.is_dir() and not self.path.is_symlink(),'actual complete output directory')
        self.view.mkdirs.append(dict(path=str(self.path),mode=mode,parents=parents,exist_ok=exist_ok))
    def lstat(self):
        self.view.K.read(self.path,mode=0o644)
        return self.path.lstat()
    def stat(self):return self.lstat()
    def read_bytes(self):return self.view.K.read(self.path,mode=0o644)[0]
    def read_text(self,encoding=None,errors=None):
        self.view.need(encoding in (None,'utf-8') and errors in (None,'strict'),'original UTF8 output read')
        return self.read_bytes().decode('utf-8')
    def open(self,mode='r',*args,**kwargs):
        self.view.need(self.path in self.view.files and mode in ('x','xb') and not args and not kwargs,'only original exclusive output writers')
        return BinaryWriter(self.view,self.path) if mode=='xb' else TextWriter(self.view,self.path)
    def write_bytes(self,raw):
        self.view.accept(self.path,raw);return len(raw)
    def write_text(self,text,encoding=None,errors=None,newline=None):
        self.view.need(type(text) is str and encoding in (None,'utf-8') and errors in (None,'strict') and newline is None,'original exclusive UTF8 output')
        self.view.accept(self.path,text.encode('utf-8'));return len(text)
    def chmod(self,mode,*args,**kwargs):
        self.view.need(type(mode) is int and mode==0o644 and not args and not kwargs,'exact original output mode')
        self.view.K.read(self.path,mode=mode)
        self.view.mode_checks.add(str(self.path.relative_to(self.view.root)))

class Outputs:
    def __init__(self,K,argument,expected):
        self.K,self.need,self.argument=K,K.need,Path(argument)
        self.root=self.argument if self.argument.is_dir() else self.argument.parent
        self.need(self.root.is_absolute() and self.root.resolve(strict=True)==self.root,'canonical original complete output')
        self.expected=set(expected);self.before=K.census(self.root)
        self.need(set(self.before)==self.expected,'entire original output file population')
        self.files={self.root/n for n in self.expected};self.directories={self.root}
        for name in self.expected:
            self.need(name and not Path(name).is_absolute() and '..' not in Path(name).parts,'safe complete output name')
            path=(self.root/name).parent
            while path!=self.root:self.directories.add(path);path=path.parent
        self.need({self.root}|{p for p in self.root.rglob('*') if p.is_dir()}==self.directories,'complete original directory population')
        self.need(all(r['mode']==0o644 for r in self.before.values()),'actual source outputs mode644')
        self.consumed=set();self.mode_checks=set();self.mkdirs=[]
        self.output=Node(self,self.argument)
    def accept(self,path,raw):
        self.need(type(raw) is bytes,'complete original output bytes')
        name=str(path.relative_to(self.root))
        self.need(name in self.expected and name not in self.consumed,'each complete output reproduced exactly once')
        actual,row=self.K.read(path,self.before[name],0o644)
        self.need(actual==raw and self.K.same(row,self.before[name]),'entire output bytes and physical identity reproduced')
        self.consumed.add(name)
    def finish(self):
        self.need(self.consumed==self.expected and self.K.same(self.before,self.K.census(self.root)),'all complete original outputs unchanged after replay')
        return dict(complete_output_census=self.before,all_complete_outputs_compared=sorted(self.consumed),original_mode_requests_checked=sorted(self.mode_checks),original_mkdir_calls=self.mkdirs)

def adapt(K,raw,kind):
    K.need(kind in KINDS,'one fixed complete source CLI')
    old,new=KINDS[kind]
    K.need(raw.count(old)==1 and b'_FINAL3485_OUTPUT_VIEW' not in raw,'one parsed output substitution')
    position=raw.index(old);derived=raw[:position]+new+raw[position+len(old):]
    K.need(derived[:position]+old+derived[position+len(new):]==raw,'whole original CLI forward inverse')
    K.need(raw.count(b'\n')==derived.count(b'\n'),'original traceback line positions retained')
    def bodies(data):
        lines=data.splitlines(keepends=True)
        return {n.name:b''.join(lines[n.lineno-1:n.end_lineno]) for n in ast.parse(data).body if isinstance(n,ast.FunctionDef)}
    before,after=bodies(raw),bodies(derived)
    K.need(set(before)==set(after) and 'main' in before and [n for n in before if before[n]!=after[n]]==['main'],'only the original CLI argument assignment changes')
    return derived,dict(original=K.pin(raw),derived=K.pin(derived),kind=kind,edits=[dict(offset=position,old=old.decode(),new=new.decode())],whole_inverse=True,unchanged_complete_helpers=sorted(set(before)-{'main'}),original_traceback_line_positions_retained=True)

def execute(K,script,expected_source,argv,output,expected_outputs,expected_stdout,kind):
    script=Path(script);raw,source_row=K.read(script,expected_source,0o644)
    K.need(argv[:4]==[sys.executable,'-I','-S','-B'] and argv[4]==str(script),'actual original interpreter and source CLI')
    K.need(argv.count('--output')==1 and argv[argv.index('--output')+1]==str(output),'same complete original output path')
    view=Outputs(K,output,expected_outputs);derived,inverse=adapt(K,raw,kind)
    name='_final3485_readback_'+kind.replace('-','_');K.need(name not in sys.modules,'fresh source replay module')
    module=types.ModuleType(name);module.__file__=str(script);module.__dict__['_FINAL3485_OUTPUT_VIEW']=view.output
    original_argv=sys.argv;stdout=io.StringIO();stderr=io.StringIO();sys.modules[name]=module
    active={'value':True}
    def protect(event,args):
        if not active['value']:return
        if event=='subprocess.Popen' or event.startswith('socket.'):
            raise RuntimeError('source replay cannot start subprocesses or network operations')
        if event=='open' and isinstance(args[0],(str,bytes,os.PathLike)):
            path=Path(os.fsdecode(args[0])).absolute()
            mode=args[1];flags=args[2] if len(args)>2 else 0
            writing=(isinstance(mode,str) and any(c in mode for c in 'wax+')) or (type(flags) is int and bool(flags&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND)))
            if writing and path.is_relative_to(view.root):raise RuntimeError('original outputs are immutable during complete replay')
    sys.addaudithook(protect)
    try:
        sys.argv=argv[4:]
        with contextlib.redirect_stdout(stdout),contextlib.redirect_stderr(stderr):
            exec(compile(derived,str(script),'exec',dont_inherit=True,optimize=0),module.__dict__)
            value=module.main()
        K.need(value is None,'original CLI returned normally')
    finally:
        active['value']=False;sys.argv=original_argv;del sys.modules[name]
    K.need(stdout.getvalue().encode()==expected_stdout and stderr.getvalue()=='','all original stdout bytes and empty stderr reproduced')
    K.need(K.read(script,expected_source,0o644)[0]==raw and K.same(K.read(script)[1],source_row),'complete original CLI unchanged')
    return dict(status='PASS_COMPLETE_FINAL_SOURCE_CLI_OUTPUT_REPLAY_ONLY',source=source_row,source_readback_inverse=inverse,outputs=view.finish(),complete_original_stdout=stdout.getvalue(),native_or_Torch_or_subprocess_started=False)
