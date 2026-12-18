"""Explicit fixed-path dense loader capability; no module or parse-result cache."""
import importlib.machinery
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys
import types
import weakref
import hashlib

FIELDS=("st_dev","st_ino","st_mode","st_size","st_nlink","st_mtime_ns","st_ctime_ns")

def need(ok,message):
    if not ok:raise AssertionError("explicit dense loader: "+message)

def pin(raw):
    need(type(raw) is bytes,"entire immutable bytes")
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def canonical(value):
    return (json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()

def role_paths(top):
    names=("consumer_package","parent_consumer_package","source_package",
           "prepared_source_root","e891_source_root","successor_source_root")
    roots={}
    for name in names:
        value=top[name];path=Path(value)
        need(type(value) is str and path.is_absolute() and str(path)==value
             and ".." not in path.parts,"canonical declared root "+name)
        roots[name]=path
    prepared=roots["prepared_source_root"];successor=roots["successor_source_root"]
    producer=prepared/"source/repository/tools/current_runtime/typed_overlap_training3476_v1"
    dense=prepared/"source/dense-support/tools/current_runtime/integrated_is_set_to1317_v1"
    result={
        "cold-custody":roots["consumer_package"]/"custody.py",
        "parent-custody":roots["parent_consumer_package"]/"custody.py",
        "parent-common":roots["source_package"]/"common.py",
        "support-original":producer/"support-admission.py",
        "support-e891":roots["e891_source_root"]/"support-producer/support-admission.py",
        "support-factory":successor/"factory-original/support-producer/support-admission.py",
        "support-noalias":successor/"support-producer/support-admission.py",
        "dense-partition":dense/"partition_portable.py","dense-parser":dense/"build_portable.py"}
    need(len(result)==len(set(result.values()))==9,"nine separate exact source roles")
    return result

def read_fixed(path,expected):
    path=Path(path)
    need(path.is_absolute() and path.resolve(strict=True)==path,"canonical original source")
    before=path.lstat();identity={k:getattr(before,k) for k in FIELDS}
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1
         and stat.S_IMODE(before.st_mode)==0o644 and before.st_size==expected["bytes"],
         "whole fixed regular independent parser input")
    with path.open("rb") as stream:
        need({k:getattr(os.fstat(stream.fileno()),k) for k in FIELDS}==identity,"opened source identity")
        raw=stream.read()
        need({k:getattr(os.fstat(stream.fileno()),k) for k in FIELDS}==identity,"opened source unchanged")
    need({k:getattr(path.lstat(),k) for k in FIELDS}==identity
         and pin(raw)==expected,"entire fixed parser bytes and identity")
    return raw,dict(path=str(path),**pin(raw),mode=0o644,physical_identity=identity)

def code_constant(value):
    if isinstance(value,types.CodeType):return dict(type="code",value=code_tree(value))
    if value is None:return dict(type="None")
    if value is Ellipsis:return dict(type="Ellipsis")
    if type(value) is bool:return dict(type="bool",value=value)
    if type(value) is int:return dict(type="int",value=str(value))
    if type(value) is float:return dict(type="float",value=value.hex())
    if type(value) is complex:return dict(type="complex",real=value.real.hex(),imag=value.imag.hex())
    if type(value) is str:return dict(type="str",value=value)
    if type(value) is bytes:return dict(type="bytes",hex=value.hex())
    if type(value) is tuple:return dict(type="tuple",items=[code_constant(v) for v in value])
    if type(value) is frozenset:
        return dict(type="frozenset",items=sorted((code_constant(v) for v in value),key=canonical))
    raise AssertionError("unadmitted fixed code constant type")

def code_tree(code):
    need(type(code) is types.CodeType,"ordinary complete CPython code object")
    scalar=("co_argcount","co_posonlyargcount","co_kwonlyargcount","co_nlocals","co_stacksize",
            "co_flags","co_filename","co_name","co_qualname","co_firstlineno")
    result={name:getattr(code,name) for name in scalar}
    result.update({name:list(getattr(code,name)) for name in
                   ("co_names","co_varnames","co_freevars","co_cellvars")})
    result.update({name:getattr(code,name).hex() for name in
                   ("co_code","co_linetable","co_lnotab","co_exceptiontable")})
    result["co_consts"]=[code_constant(v) for v in code.co_consts]
    return result

def function_codes(raw,path,functions):
    code=compile(raw,str(path),"exec",dont_inherit=True,optimize=0)
    result={value.co_name:value for value in code.co_consts if type(value) is types.CodeType}
    need(list(result)==list(functions),"complete top-level fixed function-code population")
    return result

class Capability:
    def __init__(self,paths,bases,deriver,dense_deriver,cache,fallback_execute=None):
        need(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12)
             and sys.flags.optimize==0 and sys.dont_write_bytecode,
             "declared CPython 3.12 -B unoptimized source-only loading domain")
        need(set(paths)==set(deriver.RULES)|{"dense-parser"}==set(bases),"complete nine-role population")
        self.paths={role:Path(path) for role,path in paths.items()}
        need(all(path.is_absolute() and ".." not in path.parts for path in self.paths.values()),
             "all exact absolute role paths")
        self.roles={str(path):role for role,path in self.paths.items()}
        need(len(self.roles)==len(self.paths),"unique original logical paths")
        need(self.paths["dense-partition"].parent==self.paths["dense-parser"].parent
             and self.paths["dense-parser"].name=="build_portable.py","original sibling parser")
        self.bases=dict(bases);self.cache=cache;self.fallback_execute=fallback_execute
        self.deriver=deriver;self.dense_deriver=dense_deriver
        self.candidates={};self.proofs={};self.events=[];self.installations=[]
        self.counts={role:0 for role in paths};self._installed=weakref.WeakSet()
        for role,raw in self.bases.items():
            candidate,proof=(dense_deriver.derive(raw) if role=="dense-parser" else deriver.derive(raw,role))
            self.candidates[role]=candidate;self.proofs[role]=proof
        path=self.paths["dense-parser"];raw=self.bases["dense-parser"]
        self._original_codes=function_codes(raw,path,dense_deriver.functions(raw))
        changed=self.candidates["dense-parser"]
        self._derived_codes=function_codes(changed,path,dense_deriver.functions(changed))
        self._original_trees={n:code_tree(c) for n,c in self._original_codes.items()}
        self._derived_trees={n:code_tree(c) for n,c in self._derived_codes.items()}
        need([n for n in self._original_trees if self._original_trees[n]!=self._derived_trees[n]]
             ==["parse_source"],"one full function code differs in the derived whole source")

    def role(self,path):
        return self.roles.get(str(Path(path)))

    def execute(self,raw,path,namespace,role=None,compile_defaults=False):
        path=Path(path);observed=self.role(path)
        if role is not None:need(role==observed,"explicit fixed role and path agree")
        if observed is None:
            need(role is None,"no derived executable at an undeclared path")
            if self.fallback_execute is not None:
                return self.fallback_execute(raw,path,namespace,compile_defaults=compile_defaults)
            code=(compile(raw,str(path),"exec") if compile_defaults else
                  compile(raw,str(path),"exec",dont_inherit=True,optimize=0))
            exec(code,namespace)
            return
        need(type(raw) is bytes and raw==self.bases[observed],"complete fixed original executable bytes")
        need(namespace.get("__file__")==str(path),"original logical module filename")
        need(namespace.get("__name__") not in (None,"__main__"),"fresh non-main source module")
        need("_explicit_dense_loader" not in namespace,"unique explicit dense capability binding")
        namespace["_explicit_dense_loader"]=self
        if observed=="dense-parser":
            need("_explicit_dense_regex_cache" not in namespace,"unique bounded regex-cache binding")
            namespace["_explicit_dense_regex_cache"]=self.cache
        candidate=self.candidates[observed]
        code=(compile(candidate,str(path),"exec") if compile_defaults else
              compile(candidate,str(path),"exec",dont_inherit=True,optimize=0))
        self.counts[observed]+=1
        event=dict(role=observed,path=str(path),original_source=pin(raw),
                   executed_source=pin(candidate),compile_filename=str(path),
                   original_compile_defaults=bool(compile_defaults),execution_attempted=True,
                   execution_returned_normally=False)
        self.events.append(event)
        exec(code,namespace)
        event["execution_returned_normally"]=True


    def install_after_original_import(self,spec,module):
        """Called after the unchanged SourceFileLoader.exec_module on a new module."""
        path=self.paths["dense-parser"]
        need(type(module) is types.ModuleType and module not in self._installed,
             "new independently created module, never reused by this capability")
        need(type(spec.loader) is importlib.machinery.SourceFileLoader
             and spec.origin==str(path) and spec.name=="current_runtime_build",
             "exact original dense parser SourceFileLoader and logical origin")
        namespace=module.__dict__
        need(module.__spec__ is spec and module.__loader__ is spec.loader
             and namespace.get("__file__")==str(path) and namespace.get("__name__")==spec.name,
             "original module specification and filename remain intact")
        need("_explicit_dense_regex_cache" not in namespace
             and "_explicit_dense_parser_installation" not in namespace
             and "_explicit_dense_loader" not in namespace,"new private module bindings only")
        raw,before=read_fixed(path,pin(self.bases["dense-parser"]))
        need(raw==self.bases["dense-parser"],"whole physical original parser after its original import")
        original_functions={};original_code={};attributes={}
        keys=("__defaults__","__kwdefaults__","__annotations__","__dict__","__closure__",
              "__qualname__","__name__","__module__","__doc__")
        for name,want in self._original_trees.items():
            function=namespace.get(name)
            need(type(function) is types.FunctionType and function.__globals__ is namespace,
                 "all complete original functions use this private module's globals")
            observed=code_tree(function.__code__)
            need(observed==want,"complete original function code, constants, flags, filename and lines: "+name)
            original_functions[name]=function;original_code[name]=observed
            attributes[name]={key:getattr(function,key) for key in keys}
        function=original_functions["parse_source"]
        need(function.__closure__ is None and function.__defaults__==(False,)
             and function.__kwdefaults__ is None,"original parser closure and default unit argument")
        old_globals=dict(namespace)
        event=dict(path=str(path),source=pin(raw),derived_whole_source=pin(self.candidates["dense-parser"]),
                   post_import_input_before_install=before,install_attempted=True,install_returned_normally=False,
                   original_SourceFileLoader_call_retained_in_fixed_partition=True,
                   original_module_initializer_precedes_explicit_function_derivation=True,
                   original_code={n:pin(canonical(v)) for n,v in original_code.items()},
                   derived_parse_code=pin(canonical(self._derived_trees["parse_source"])),
                   explicit_audit_observations=["object.__getattr__:__code__","object.__setattr__:__code__"])
        self.installations.append(event)
        namespace["_explicit_dense_regex_cache"]=self.cache
        function.__code__=self._derived_codes["parse_source"]
        namespace["_explicit_dense_parser_installation"]="three-single-line-regex-expressions-v1"
        need(set(namespace)==set(old_globals)|{"_explicit_dense_regex_cache","_explicit_dense_parser_installation"}
             and all(namespace[key] is value for key,value in old_globals.items()),
             "all original module bindings and function objects retained")
        for name,original in original_functions.items():
            need(namespace[name] is original and original.__globals__ is namespace,
                 "every original function object and globals retained")
            need(all(getattr(original,key) is value for key,value in attributes[name].items()),
                 "all original function defaults, annotations and other attributes retained")
            need(code_tree(original.__code__)==self._derived_trees[name],
                 "exact complete derived code for one function; other ten whole codes unchanged")
        after_raw,after=read_fixed(path,pin(raw))
        need(after_raw==raw and after==before,"whole original physical parser unchanged after explicit install")
        self._installed.add(module)
        self.counts["dense-parser"]+=1
        event.update(post_import_input_after_install=after,install_returned_normally=True,
                     original_function_objects_retained=True,original_defaults_and_globals_retained=True,
                     one_complete_function_code_changed=True,other_complete_functions_unchanged=10,
                     original_source_file_modified=False,fresh_module_not_shared=True)
        return None

    def wrap_outputs(self,original):
        path=Path(original.common.__file__)
        need(self.role(path)=="parent-common","original 77-source common physical path")
        raw,row=original.common.read(path)
        need(raw==self.bases["parent-common"],"complete original common source bytes")
        spec=importlib.util.spec_from_file_location("_explicit_dense_outputs_common",path)
        common=importlib.util.module_from_spec(spec)
        self.execute(raw,path,common.__dict__,"parent-common")
        self.events.append(dict(role="parent-common-physical-read",input=row))
        return OutputsProxy(original,common,self)

    def report(self,required_roles=()):
        need(set(required_roles)<=set(self.counts),"explicit observation population")
        need(all(self.counts[role]>0 for role in required_roles),"requested actual source loading routes observed")
        return dict(schema="heptatorch.noalias3485.dense-loader-observations.v1",
            status="DENSE_LOADER_OBSERVATIONS_NOT_FULL_READER_QUALIFICATION",
            source_derivations=self.proofs,execution_counts=dict(self.counts),
            events=list(self.events),installations=list(self.installations),
            complete_original_function_code=self._original_trees,
            complete_derived_parse_source_code=self._derived_trees["parse_source"],
            regex_cache=self.cache.statistics(),original_disk_files_modified=False,
            original_loader_reads_and_censuses_removed=False,parse_result_graph_cached=False,
            modules_shared_across_imports=False,global_import_loaders_replaced=False,
            fresh_module_function_code_explicitly_derived=True,
            full_reader_qualification_claimed=False,performance_qualified=False,runtime_qualified=False,
            scope="Fixed single-threaded normal CPython module loading; standard unchanged regex globals. "
                  "Additional __code__ audit observations are explicit; arbitrary audit handlers, "
                  "resource failures, and arbitrary loader/IO exception contexts are outside the equivalence claim.")

class OutputsProxy:
    """Two additional fixed paths; every other original output method is forwarded."""
    def __init__(self,original,common,capability):
        self._original=original;self._common=common;self._capability=capability
    def __getattr__(self,name):
        return getattr(self._original,name)
    def module(self,path,name):
        if self._capability.role(path) in ("support-original","dense-partition"):
            return self._common.module(path,name)
        return self._original.module(path,name)
