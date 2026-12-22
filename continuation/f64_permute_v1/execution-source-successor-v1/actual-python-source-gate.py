import ast, hashlib, json, os, stat, sys, traceback
from pathlib import Path
PINS = json.loads("[{\"path\":\"tests/public_tensor_permute_native_v1/diagnostic.py\",\"blob_sha\":\"ec4f1387d2146b428ff4e43f4f9fff87b0ed22b8\",\"bytes\":103276,\"sha256\":\"829cf1fd09376a921ec826fdc274ff50aab67e76d8383602eb21da0024682bcf\"},{\"path\":\"tests/public_tensor_permute_native_v1/reference_profile.py\",\"blob_sha\":\"178a9d03d5d36722298d5c54aae029a4ae51556e\",\"bytes\":5750,\"sha256\":\"3c384f090826a0f6b26d2485112f384bbd9387063a3b7183ff5ffe4c16332f51\"},{\"path\":\"tests/public_tensor_permute_native_v1/layout_window_binding.py\",\"blob_sha\":\"824b380c9c07e47bfb23a0fbd2c71f46b49aeb85\",\"bytes\":10433,\"sha256\":\"3989c2a4ad7c670dd0e2c0ee85506aba3104e321996f39cc1b06fe64e576767a\"},{\"path\":\"tests/public_tensor_permute_native_v1/permute_worker.py\",\"blob_sha\":\"c14943a9ee550ee9edc3f27c08778e9020527e28\",\"bytes\":28036,\"sha256\":\"3daf5ac3efd952a81a6bd7578d6ade95c75ab9e74a1bac519471dbfab9b85cfd\"},{\"path\":\"tests/public_tensor_permute_native_v1/permute_run.py\",\"blob_sha\":\"6f5e82d18f35ed3e7a512b827bd2bf9a17c2ea06\",\"bytes\":43814,\"sha256\":\"bda4ef04934f7953c176e94ef739e3a8c94f5b3a73360d750e3ee5b78fb0519c\"},{\"path\":\"tests/public_tensor_permute_native_v1/check_execution_source.py\",\"blob_sha\":\"2e8a7f418d42383eb91b536f805729ed30ba516b\",\"bytes\":9743,\"sha256\":\"7a896cd010d9bf792c24cd861e85a7ac2ec8a15ef06f117ae0f4637272a548a7\"}]")
PLAN = json.loads("{\"path\":\"tests/public_tensor_permute_native_v1/case-plan.json\",\"blob_sha\":\"0331ce37c9771e7ed0e8114c33f13d624578c44e\",\"bytes\":59730,\"sha256\":\"d0256297db5d9fa50a2f69850c53c2b50705c8077f0d3adee9fcbbd9731b3991\"}")
EXPECTED_COUNTS = dict(reference_cases=27,native_per_cold=27,comparisons=54,processes=3,
    permute_calls_per_cold=30,as_strided_calls_per_cold=4,clone_calls_per_cold=1,
    backward_calls_per_cold=19,retain_calls_per_cold=24,mutations_per_cold=1,
    expected_refusals_per_cold=5)
out = Path("build/permute27-python-source")
out.mkdir(parents=True, exist_ok=False)
report = dict(schema="heptatorch.permute.fixed27.actual-python-syntax-source.v1",
    status="ENTERED", actual_CPython=True, actual_native=False, actual_Torch=False,
    numeric_qualification=False, full_PyTorch_qualified=False,
    complete_sources=[], complete_failures=[], checks=[], backend_imported=False,
    diagnostic_declaration_executed=False)
def need(value, name):
    if not value:
        raise ValueError(name)
    report["checks"].append(dict(name=name, passed=True))
def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest())
def whole(pin):
    path=Path(pin["path"])
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"whole regular SOURCE "+pin["path"])
    with path.open("rb") as f:
        opened=os.fstat(f.fileno())
        raw=f.read()
        closed=os.fstat(f.fileno())
    after=path.lstat()
    fields=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
    need(all(tuple(getattr(x,k) for k in fields)==tuple(getattr(before,k) for k in fields)
             for x in (opened,closed,after)),"unchanged physical whole SOURCE "+pin["path"])
    need(identity(raw)=={k:pin[k] for k in ("bytes","sha256","blob_sha")},
         "complete exact three-identity SOURCE "+pin["path"])
    return raw
primary=None
try:
    need(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12)
         and sys.flags.isolated==1 and sys.flags.no_site==1 and sys.flags.optimize==0
         and sys.dont_write_bytecode and __debug__,"actual isolated CPython3.12 -I -S -B")
    need(len(PINS)==6 and len({p["path"] for p in PINS})==6,"six exact production Python files")
    trees={}
    for pin in PINS:
        row=dict(pin=pin,status="ENTERED")
        report["complete_sources"].append(row)
        try:
            raw=whole(pin)
            row["complete_source_utf8"]=raw.decode("utf-8","strict")
            tree=ast.parse(raw,filename=pin["path"],mode="exec")
            compile(tree,pin["path"],"exec",dont_inherit=True,optimize=0)
            trees[Path(pin["path"]).name]=tree
            row.update(status="PASS_CPYTHON_AST_AND_COMPILE_ONLY",
                complete_top_level_functions=[n.name for n in tree.body
                                               if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))])
        except BaseException as error:
            row.update(status="FAIL",error=dict(type=type(error).__qualname__,
                message=str(error),complete_traceback=traceback.format_exc()))
            report["complete_failures"].append(row["error"])
    need(not report["complete_failures"] and len(trees)==6,"all six actual SOURCE compilations pass")
    plan_raw=whole(PLAN)
    plan=json.loads(plan_raw.decode("utf-8","strict"))
    report["complete_plan"]=plan
    diagnostic=trees["diagnostic.py"]
    assignments={target.id:node.value for node in diagnostic.body if isinstance(node,ast.Assign)
                 for target in node.targets if isinstance(target,ast.Name)}
    counts_node=assignments["COUNTS"]
    need(isinstance(counts_node,ast.Call) and isinstance(counts_node.func,ast.Name)
         and counts_node.func.id=="dict" and not counts_node.args
         and all(kw.arg is not None for kw in counts_node.keywords),"literal diagnostic counts declaration")
    counts={kw.arg:ast.literal_eval(kw.value) for kw in counts_node.keywords}
    need(counts==EXPECTED_COUNTS and len(counts_node.keywords)==len(counts),"all exact fixed27 counters")
    population_node=assignments["POPULATION"]
    need(isinstance(population_node,ast.Call) and isinstance(population_node.func,ast.Attribute)
         and isinstance(population_node.func.value,ast.Name)
         and population_node.func.value.id=="json" and population_node.func.attr=="loads"
         and len(population_node.args)==1 and not population_node.keywords,
         "literal complete unchanged plan admission")
    embedded=json.loads(ast.literal_eval(population_node.args[0]))
    need(embedded==plan and len(plan["cases"])==27
         and [c["ordinal"] for c in plan["cases"]]==list(range(27))
         and all(c["expected_numerical_values"] is None for c in plan["cases"]),
         "entire frozen27 plan has no numeric-result oracle")
    need([c["native_refusal"]["status"] for c in plan["cases"][22:]]==[7,2,2,7,7],
         "five exact local refusal status declarations")
    funcs={node.name:node for node in diagnostic.body if isinstance(node,ast.FunctionDef)}
    need({"collect_native","collect_reference","read_native","compare"}<=set(funcs),
         "complete collector/readback/comparison entrypoints present")
    need([a.arg for a in funcs["read_native"].args.args]==
         ["prepared","C","inputs","J","W","owner_root","complete","binding"]
         and [a.arg for a in funcs["read_native"].args.kwonlyargs]==["layout_reader"],
         "exact native readback interface and explicit strict layout-reader dependency")
    w={n.name:n for n in trees["permute_worker.py"].body if isinstance(n,ast.FunctionDef)}
    s={n.name:n for n in trees["permute_run.py"].body if isinstance(n,ast.FunctionDef)}
    need(ast.dump(w["diagnostic_inputs"],include_attributes=False)==
         ast.dump(s["diagnostic_inputs"],include_attributes=False),
         "both actual production ASTs share the entire strict diagnostic binder")
    need(not any(n in ("torch","heptatorch","heptatorch_optimizer")
                 or n.startswith(("torch.","heptatorch.")) for n in sys.modules),
         "no numerical backend imported or executed")
    report.update(status="PASS_ACTUAL_CPYTHON_PERMUTE27_SYNTAX_AND_LITERAL_SOURCE_ONLY",
        compiled_files=6,fixed_cases=27,complete_source_owned_counts=counts)
except BaseException as error:
    primary=error
    report["status"]="FAIL_ACTUAL_CPYTHON_PERMUTE27_SOURCE"
    report["complete_primary"]=dict(type=type(error).__qualname__,message=str(error),
        complete_traceback=traceback.format_exc())
finally:
    raw=(json.dumps(report,sort_keys=True,indent=2,ensure_ascii=False)+"\n").encode("utf-8")
    path=out/"report.json"
    with path.open("xb") as f:
        if f.write(raw)!=len(raw):
            raise ValueError("complete original SOURCE report write")
        f.flush()
        os.fsync(f.fileno())
    if path.read_bytes()!=raw:
        raise ValueError("whole actual SOURCE report readback")
    print(json.dumps(dict(status=report["status"],compiled_files=sum(
        r["status"]=="PASS_CPYTHON_AST_AND_COMPILE_ONLY" for r in report["complete_sources"]),
        checks=len(report["checks"]),report_bytes=len(raw),report_sha256=hashlib.sha256(raw).hexdigest(),
        actual_native=False,actual_Torch=False,numeric_qualification=False),sort_keys=True),flush=True)
if primary is not None:
    raise primary.with_traceback(primary.__traceback__)
