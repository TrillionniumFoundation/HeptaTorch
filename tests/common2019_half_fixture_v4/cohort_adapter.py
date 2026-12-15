"""Bind unchanged successor constructors to the actual complete shared cohort."""
from contextlib import contextmanager
import importlib,json,os,sys,types
from pathlib import Path
CONTEXT_SHA="73b1d83b76232ce72d197fdab3c4d8b6dfa7f6d5504c567a09c201e4cb5b8136"
def need(ok,message):
    if not ok:raise ValueError(message)
def load(path,inputs,name,expected=None):
    raw=inputs.bind(path,expected);m=types.ModuleType(name);m.__file__=str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
@contextmanager
def original_readers(repository,inputs):
    repository=Path(repository).resolve(strict=True)
    context=load(repository/"tests/common2019_half_fixture_v4/reference_context.py",inputs,
                 "half47_actual_complete_cohort_context",CONTEXT_SHA)
    snapshot={name:m for name,m in sys.modules.items()if context.selected(name)}
    old_path=sys.path[:];replaced=[]
    try:
        for name in list(sys.modules):
            if context.selected(name):sys.modules.pop(name)
        sys.path.insert(0,str(repository/"tests"))
        for family in("half_mul","half_neg","half_addsub","half_div"):
            module=importlib.import_module(family+".run")
            path=Path(module.__file__).resolve(strict=True)
            need(path==repository/"tests"/family/"run.py","unchanged reader belongs to actual native source")
            inputs.bind(path)
            original=module.read_reference
            def dispatch(directory,execution,bound_inputs,family=family):
                return context.invoke(repository,bound_inputs,family,"read_reference",directory,execution)
            module.read_reference=dispatch;replaced.append((module,original,dispatch))
        yield
    finally:
        for module,original,dispatch in reversed(replaced):
            need(module.read_reference is dispatch,"only the explicit physical reference dispatcher was installed")
            module.read_reference=original
        for name in list(sys.modules):
            if context.selected(name):sys.modules.pop(name)
        sys.modules.update(snapshot);sys.path[:]=old_path
        need({name:m for name,m in sys.modules.items()if context.selected(name)}==snapshot and sys.path==old_path,
             "all caller module objects and search paths restored exactly")
def adapter_type(original_type,repository):
    repository=Path(repository).resolve(strict=True)
    class Adapter(original_type):
        def bind_package(self,inputs):
            inputs.bind(Path(__file__).resolve())
            with original_readers(repository,inputs):
                digest=super().bind_package(inputs)
            need(hasattr(self,"half_addsub_successor")and hasattr(self,"half_div_successor"),
                 "all four original successor constructors completed")
            fe=load(repository/"tests/common2019_half_fixture_v4/fe_source.py",inputs,
                    "half47_actual_FE_source_contract")
            proof=fe.prove(repository,inputs)
            owner,derivation=fe.current_owner(repository,inputs,self.half_addsub_successor.fe_owner)
            self.half_addsub_successor.fe_owner=owner
            self.half_addsub_successor.proof.update(
                actual2019_FE_application=proof,actual2019_FE_identity_derivation=derivation,
                historical800_FE_source_witness_is_not_current_executable=True)
            return digest
        def current_main(self):
            main=super().current_main()
            native=self.old["native"].Native
            original=native.__init__
            def admitted_child(obj,binary,source,owner_module,directory,image_sha):
                directory=Path(directory)
                fs=os.statvfs(directory.parent)
                available=fs.f_bavail*fs.f_frsize
                row=dict(directory=str(directory),available_bytes=available,reserve_bytes=10*(1<<30),
                         admitted=available>=10*(1<<30))
                with (directory.parent/"capacity-before-child.jsonl").open("a")as output:
                    output.write(json.dumps(row,sort_keys=True,allow_nan=False)+"\n")
                need(row["admitted"],"10GiB complete raw headroom before each original native child")
                return original(obj,binary,source,owner_module,directory,image_sha)
            def execute():
                need(native.__init__ is original,"the complete original native constructor is still installed")
                native.__init__=admitted_child
                try:return main()
                finally:
                    need(native.__init__ is admitted_child,"only the explicit resource guard was installed")
                    native.__init__=original
            return execute
    return Adapter
