"""Three explicit single-line regex-result substitutions in the full fixed source."""
import ast
import hashlib
import importlib.util
import sys
from pathlib import Path

BASIS = dict(bytes=18770, sha256="46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71")
ORIGINAL_REF = "3a4cd0227153460c476315886d9a419b22060934"
ORIGINAL_PATH = "tools/current_runtime/f64_factory3485_argument_guard_v1/basis-dense-parser.py"
EDITS = [
    (b"        block_headers = re.findall(rb\"^block \" + NAME + rb\"\\(([^\\n]*)\\)$\", body, re.M)\n", b"        block_headers = _explicit_dense_regex_cache.findall(\"dense.block_headers:46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71\", body, lambda: re.findall(rb\"^block \" + NAME + rb\"\\(([^\\n]*)\\)$\", body, re.M))\n"),
    (b"        targets = CALL.findall(body)\n", b"        targets = _explicit_dense_regex_cache.findall(\"dense.call_targets:46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71\", body, lambda: CALL.findall(body))\n"),
    (b"              \"blocks\": len(re.findall(rb\"^block \", raw, re.M)), \"instructions\": raw.count(b\" = \")}\n", b"              \"blocks\": len(_explicit_dense_regex_cache.findall(\"dense.block_census:46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71\", raw, lambda: re.findall(rb\"^block \", raw, re.M))), \"instructions\": raw.count(b\" = \")}\n"),
]

def need(value, message):
    if not value:
        raise AssertionError("fixed dense regex derivation: " + message)

def pin(raw):
    need(type(raw) is bytes, "whole immutable source bytes")
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def functions(raw):
    lines=raw.splitlines(keepends=True)
    nodes=[node for node in ast.parse(raw).body if isinstance(node,ast.FunctionDef)]
    need(len(nodes)==len({node.name for node in nodes}),"unique complete original functions")
    return {node.name:b"".join(lines[node.lineno-1:node.end_lineno]) for node in nodes}

def derive(raw):
    need(pin(raw)==BASIS,"entire fixed original dense-parser source")
    need(b"_explicit_dense_regex_cache" not in raw,"new explicit capability")
    candidate=raw;edits=[]
    for before,after in EDITS:
        need(before.count(b"\n")==after.count(b"\n")==1,"one physical source line")
        need(candidate.count(before)==1,"unique complete original collection expression")
        n=candidate.index(before)
        edits.append(dict(offset=n,before=before.decode(),after=after.decode()))
        candidate=candidate[:n]+after+candidate[n+len(before):]
    restored=candidate
    for row in reversed(edits):
        n=row["offset"];before=row["before"].encode();after=row["after"].encode()
        need(restored[n:n+len(after)]==after,"whole current inverse span")
        restored=restored[:n]+before+restored[n+len(after):]
    need(restored==raw,"whole original source inverse")
    old,new=functions(raw),functions(candidate)
    need(list(old)==list(new),"complete function population and order")
    changed=[name for name in old if old[name]!=new[name]]
    need(changed==["parse_source"],"only three parser collection expressions differ")
    ta,tb=ast.parse(raw),ast.parse(candidate)
    locations=lambda tree:[(n.name,n.lineno,n.end_lineno) for n in tree.body if isinstance(n,ast.FunctionDef)]
    need(raw.count(b"\n")==candidate.count(b"\n") and locations(ta)==locations(tb),
         "whole source line count and all complete function locations")
    pa,pb=[next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="parse_source")
           for tree in (ta,tb)]
    calls=lambda node:[ast.dump(n) for n in ast.walk(node) if isinstance(n,ast.Call)
                       and isinstance(n.func,ast.Name) and n.func.id=="require"]
    need(ast.dump(pa.args)==ast.dump(pb.args) and calls(pa)==calls(pb),
         "original signature and every require expression and message")
    need([ast.dump(n) for n in ast.walk(pa) if isinstance(n,ast.Return)]
         ==[ast.dump(n) for n in ast.walk(pb) if isinstance(n,ast.Return)],
         "original return statements")
    compile(candidate,"explicit-dense-regex-source-only","exec",dont_inherit=True,optimize=0)
    return candidate,dict(schema="heptatorch.noalias3485.dense-regex-source-inverse.v1",
        status="PASS_THREE_SINGLE_LINE_REGEX_EXPRESSION_SOURCE_INVERSE_ONLY",
        basis=pin(raw),candidate=pin(candidate),edits=edits,complete_original_inverse=pin(restored),
        original_ref=ORIGINAL_REF,original_path=ORIGINAL_PATH,changed_complete_functions=changed,
        unchanged_complete_functions={name:pin(value) for name,value in old.items() if name!="parse_source"},
        all_function_locations=[dict(name=n,first_line=a,last_line=b) for n,a,b in locations(ta)],
        all_original_require_calls=len(calls(pa)),original_require_calls_unchanged=True,
        original_limits_and_globals_unchanged=True,whole_source_line_count_unchanged=True,
        whole_parse_result_cached=False,fresh_original_result_graph_each_call=True,
        external_capability="_explicit_dense_regex_cache",
        scope="fixed single-threaded parser, unchanged NAME/CALL/re globals, values/order and original guard decisions",
        physical_reads_skipped=False,full_reader_executed=False,compiler_executed=False,
        native_executed=False,Torch_executed=False,performance_qualified=False,runtime_qualified=False)

def inverse(candidate,original):
    expected,proof=derive(original)
    need(type(candidate) is bytes and candidate==expected,"entire exact derived dense parser")
    restored=candidate
    for row in reversed(proof["edits"]):
        n=row["offset"];a=row["before"].encode();b=row["after"].encode()
        need(restored[n:n+len(b)]==b,"complete inverse current expression")
        restored=restored[:n]+a+restored[n+len(b):]
    need(restored==original,"complete fixed original restored")
    return restored,proof

def load_derived(raw,logical_path,cache,name):
    logical_path=Path(logical_path)
    need(logical_path.is_absolute(),"original absolute logical source path")
    need(type(name) is str and name and name!="__main__","explicit non-main source-only module name")
    candidate,proof=derive(raw)
    spec=importlib.util.spec_from_file_location(name,logical_path)
    need(spec is not None and spec.loader is not None,"ordinary original module specification")
    module=importlib.util.module_from_spec(spec)
    module.__dict__["_explicit_dense_regex_cache"]=cache
    sys.modules[name]=module
    exec(compile(candidate,str(logical_path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module,proof
