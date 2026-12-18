"""Explicit fixed-path execution of reversible nested source-reader variants.

The context receives bytes after every original read. Only declared roles use
derived executable bytes; all other physical loaders keep their original code.
"""
import importlib.util,sys,types
from pathlib import Path

def need(ok,message):
    if not ok:raise AssertionError('declared nested loader: '+message)

def role_paths(top):
    names=('successor_consumer_package','original_factory_consumer_package',
           'e891_consumer_package','parent_consumer_package','source_package','prepared_source_root')
    roots={name:Path(top[name]) for name in names}
    for path in roots.values():
        need(path.is_absolute() and '..' not in path.parts,'canonical absolute declared root')
    final,factory,e891,parent,source,prepared=(roots[name] for name in names)
    producer=prepared/'source/repository/tools/current_runtime/typed_overlap_training3476_v1'
    result={
        'final-source':final/'source.py','final-common':final/'common.py',
        'factory-source':factory/'source.py','factory-common':factory/'common.py',
        'e891-source':e891/'source.py','e891-common':e891/'common.py',
        'parent-custody':parent/'custody.py','parent-source-binding':parent/'source_binding.py',
        'parent-common':source/'common.py','join3470':producer/'basis-join3470.py',
        'compose3476':prepared/'source/producers/compose3476.py','compose3478':producer/'compose.py'}
    need(len(result)==len(set(result.values())),'separate exact fixed loader paths')
    return result

class Context:
    def __init__(self,paths,rules,bases,deriver,graphs,parent_pin,parser,cache):
        need(set(paths)==set(rules)|{'join3470'},'complete declared loader path population')
        need(set(bases)==set(paths),'complete original executable source population')
        self.paths={role:Path(path) for role,path in paths.items()}
        self.roles={str(path):role for role,path in self.paths.items()}
        need(len(self.roles)==len(self.paths),'unique declared paths')
        self.bases=dict(bases);self.candidates={};self.proofs={};self.events=[]
        self.cache=cache;self.counts={role:0 for role in paths}
        for role in paths:
            raw=bases[role]
            if role=='join3470':
                candidate,proof=parser.derive(raw,role)
                need(candidate.count(b'\n')==raw.count(b'\n'),'parser physical line numbers retained')
            else:
                prior=graphs.source if role=='final-source' else parent_pin.derive if role=='parent-custody' else None
                candidate,proof=deriver.derive(raw,role,rules,prior)
            self.candidates[role]=candidate;self.proofs[role]=proof

    def role(self,path):
        return self.roles.get(str(Path(path)))

    def execute(self,raw,path,namespace,role=None,compile_defaults=False):
        path=Path(path);observed=self.role(path)
        if role is not None:need(role==observed,'fixed role and original declared path agree')
        if observed is None:
            need(role is None,'no derived executable at an undeclared path')
            code=compile(raw,str(path),'exec') if compile_defaults else compile(raw,str(path),'exec',dont_inherit=True,optimize=0)
            exec(code,namespace)
            return
        need(type(raw) is bytes and raw==self.bases[observed],'entire actual loaded source equals fixed original')
        need(namespace.get('__file__')==str(path),'original logical module filename retained')
        namespace['_explicit_nested_reader']=self
        if observed=='join3470':namespace['_explicit_full_bytes_parse_cache']=self.cache
        actual=self.candidates[observed]
        code=compile(actual,str(path),'exec') if compile_defaults else compile(actual,str(path),'exec',dont_inherit=True,optimize=0)
        self.counts[observed]+=1
        self.events.append(dict(role=observed,path=str(path),compile_filename=str(path),
                                original_compile_defaults=bool(compile_defaults)))
        exec(code,namespace)

    def load_join(self,path,raw,name):
        need(self.role(path)=='join3470','original composer's one fixed join input')
        module=types.ModuleType(name);module.__file__=str(path);sys.modules[name]=module
        self.execute(raw,path,module.__dict__,'join3470')
        return module

    def wrap_outputs(self,original):
        path=Path(original.common.__file__)
        need(self.role(path)=='parent-common','original 77-source common module path')
        raw,row=original.common.read(path)
        need(raw==self.bases['parent-common'],'complete original common module bytes')
        spec=importlib.util.spec_from_file_location('_explicit_three_source_loads_common',path)
        common=importlib.util.module_from_spec(spec)
        self.execute(raw,path,common.__dict__,'parent-common')
        self.events.append(dict(role='parent-common-read',path=str(path),physical_input=row))
        return OutputForwarder(original,common,self)

    def report(self,require_complete=False):
        if require_complete:
            need(all(self.counts[role]>0 for role in self.paths),'every declared source execution path observed')
            need(self.counts['join3470']>=3,'all three original join loading routes observed')
        return dict(schema='heptatorch.noalias3485.explicit-nested-loader-execution.v1',
            complete_derivations=dict(self.proofs),execution_counts=dict(self.counts),events=list(self.events),
            cache=self.cache.statistics(),all_original_disk_sources_retained=True,
            physical_reads_skipped=False,global_loaders_replaced=False,audit_hooks_removed=False,
            runtime_qualified=False,compiler_executed=False,native_executed=False,Torch_executed=False)

class OutputForwarder:
    """Only three exact module paths use the complete derived loader body."""
    def __init__(self,original,common,context):
        self._original=original;self._common=common;self._context=context
    def __getattr__(self,name):
        return getattr(self._original,name)
    def module(self,path,name):
        if self._context.role(path) in ('join3470','compose3476','compose3478'):
            return self._common.module(path,name)
        return self._original.module(path,name)
