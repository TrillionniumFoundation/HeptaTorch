"""One physical iterator-line substitution per full fixed parser source."""
import ast
import hashlib
import importlib.util
import sys
from pathlib import Path

KINDS = {
    "factory": dict(bytes=15231,sha256="ac4447db267f64cb21a5469fc259089477e075413b696941d96a34bd35c04956",
        tag="factory.functions:ac4447db267f64cb21a5469fc259089477e075413b696941d96a34bd35c04956",
        before=b'    for match in re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\\([^\\n]*\\n.*?^end\\n",raw,re.M|re.S):\n',
        after=b'    for match in _explicit_span_match_cache.finditer("factory.functions:ac4447db267f64cb21a5469fc259089477e075413b696941d96a34bd35c04956",raw,lambda: re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\\([^\\n]*\\n.*?^end\\n",raw,re.M|re.S)):\n'),
    "entry": dict(bytes=18806,sha256="60ff2cee53811b0c9a6d38f0bf8be87ea38da32fb2d7b8d5fc9e4a69f8e8025d",
        tag="entry.functions:60ff2cee53811b0c9a6d38f0bf8be87ea38da32fb2d7b8d5fc9e4a69f8e8025d",
        before=b'    for match in re.finditer(rb"^fn (" + NAME + rb")\\([^\\n]*\\n.*?^end\\n", raw, re.M | re.S):\n',
        after=b'    for match in _explicit_span_match_cache.finditer("entry.functions:60ff2cee53811b0c9a6d38f0bf8be87ea38da32fb2d7b8d5fc9e4a69f8e8025d",raw,lambda: re.finditer(rb"^fn (" + NAME + rb")\\([^\\n]*\\n.*?^end\\n", raw, re.M | re.S)):\n'),
}

def need(ok, message):
    if not ok:
        raise ValueError("fixed span parser source: " + message)

def pin(raw):
    need(type(raw) is bytes,"complete immutable source bytes")
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def definitions(raw):
    lines=raw.splitlines(keepends=True)
    nodes=[n for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))]
    need(len(nodes)==len({n.name for n in nodes}),"unique complete source definitions")
    return [(n.name,n.lineno,n.end_lineno,b"".join(lines[n.lineno-1:n.end_lineno])) for n in nodes]

def derive(kind, original):
    need(type(kind) is str and kind in KINDS,"one fixed parser source")
    config=KINDS[kind]
    need(pin(original)=={k:config[k]for k in ("bytes","sha256")},"entire original parser module")
    before,after=config["before"],config["after"]
    need(before.count(b"\n")==after.count(b"\n")==1
         and original.count(before)==1 and b"_explicit_span_match_cache" not in original,
         "one original physical iterator line and new explicit capability")
    offset=original.index(before)
    candidate=original[:offset]+after+original[offset+len(before):]
    restored=candidate[:offset]+before+candidate[offset+len(after):]
    need(restored==original,"whole original module inverse")
    old,new=definitions(original),definitions(candidate)
    need([(n,l,e)for n,l,e,b in old]==[(n,l,e)for n,l,e,b in new]
         and original.count(b"\n")==candidate.count(b"\n"),"complete definition order and physical lines")
    need([a[0]for a,b in zip(old,new)if a[3]!=b[3]]==["functions"],"only original functions iterator differs")
    trees=[ast.parse(raw)for raw in (original,candidate)]
    functions=[next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=="functions")for tree in trees]
    loops=[next(n for n in f.body if isinstance(n,ast.For))for f in functions]
    need(isinstance(loops[1].iter,ast.Call) and isinstance(loops[1].iter.func,ast.Attribute)
         and loops[1].iter.func.attr=="finditer"
         and isinstance(loops[1].iter.func.value,ast.Name)
         and loops[1].iter.func.value.id=="_explicit_span_match_cache"
         and len(loops[1].iter.args)==3 and not loops[1].iter.keywords,
         "only explicit fixed cache call")
    tag,rawarg,scan=loops[1].iter.args
    need(ast.literal_eval(tag)==config["tag"] and isinstance(rawarg,ast.Name) and rawarg.id=="raw"
         and isinstance(scan,ast.Lambda) and not scan.args.args
         and ast.dump(scan.body)==ast.dump(loops[0].iter),
         "exact original scanner expression, full raw key and fixed tag")
    loops[1].iter=loops[0].iter
    need(ast.dump(trees[0],include_attributes=True)==ast.dump(trees[1],include_attributes=True),
         "all other original expressions, guards, order, signatures and source locations")
    compile(candidate,"span-source-syntax-only","exec",dont_inherit=True,optimize=0)
    needs=[n for n in ast.walk(functions[0])if isinstance(n,ast.Call)
           and isinstance(n.func,ast.Name)and n.func.id=="need"]
    return candidate,dict(schema="heptatorch.noalias3485.span-parser-whole-inverse.v1",
        status="PASS_ONE_FIXED_ITERATOR_LINE_ONLY",kind=kind,original=pin(original),candidate=pin(candidate),
        edit=dict(offset=offset,before=before.decode(),after=after.decode()),
        complete_original_inverse=pin(restored),changed_complete_definitions=["functions"],
        unchanged_complete_definitions={n:pin(b)for n,l,e,b in old if n!="functions"},
        all_definition_locations=[dict(name=n,first_line=l,last_line=e)for n,l,e,b in old],
        complete_AST_except_iterator_equal_including_locations=True,
        original_need_calls=len(needs),all_original_raw_gap_reconstruction_count_guards_retained=True,
        fresh_original_function_dictionary_each_call=True,
        original_single_threaded_regex_globals_required=True,match_object_identity_claimed=False,
        cache_retention_limits_are_not_parser_limits=True,
        original_physical_reads_or_source_admissions_skipped=False,
        full_reader_executed=False,HIA_executed=False,native_executed=False,Torch_executed=False,
        performance_qualified=False,runtime_qualified=False)

def inverse(kind, candidate, original):
    expected,proof=derive(kind,original)
    need(type(candidate)is bytes and candidate==expected,"entire exact derived source")
    row=proof["edit"];a=row["before"].encode();b=row["after"].encode();offset=row["offset"]
    need(candidate[offset:offset+len(b)]==b,"complete inverse iterator extent")
    restored=candidate[:offset]+a+candidate[offset+len(b):]
    need(restored==original,"whole original bytes restored")
    return restored,proof

def load_derived(kind, original, logical_path, cache, name):
    logical_path=Path(logical_path)
    need(logical_path.is_absolute(),"original absolute logical filename")
    need(type(name)is str and name and name!="__main__","explicit non-main module name")
    candidate,proof=derive(kind,original)
    spec=importlib.util.spec_from_file_location(name,logical_path)
    need(spec is not None and spec.loader is not None,"original logical module specification")
    module=importlib.util.module_from_spec(spec)
    module.__dict__["_explicit_span_match_cache"]=cache
    sys.modules[name]=module
    exec(compile(candidate,str(logical_path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module,proof
