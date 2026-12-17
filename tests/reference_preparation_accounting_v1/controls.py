#!/usr/bin/env python3
"""Exercise original subprocess receipts and preparation failure accounting only."""
from pathlib import Path
import argparse, ast, hashlib, json, sys, types

WRAPPER="06e8aa5b897b28288f6f9416b22bff5c0d9a05c3f67175e93ce776f836560bad"
SUPERVISOR="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
def need(value,message):
    if not value:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def save(path,value):path.write_text(json.dumps(value,indent=2,sort_keys=True)+"\n")
def module(path,expected,name):
    raw=path.read_bytes();need(sha(raw)==expected,"complete fixed source")
    value=types.ModuleType(name);value.__file__=str(path);sys.modules[name]=value
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
    return value,raw
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--wrapper",type=Path,required=True)
    p.add_argument("--supervisor",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated -I -S -B actual Python")
    out=a.output.absolute();need(not out.exists(),"fresh output");out.mkdir(parents=True)
    wrapper,wrapper_raw=module(a.wrapper,WRAPPER,"actual_preparation_count_wrapper")
    original,supervisor_raw=module(a.supervisor,SUPERVISOR,"actual_original_count_supervisor")
    tree=ast.parse(wrapper_raw)
    parent=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="main")
    stage_nodes=[n for n in parent.body if isinstance(n,ast.FunctionDef) and n.name=="stage"]
    need(len(stage_nodes)==1,"one complete original nested stage body")
    code=compile(ast.Module(body=stage_nodes,type_ignores=[]),str(a.wrapper),"exec",dont_inherit=True,optimize=0)
    results=[];native_children=0
    def context(name,supervisor=original):
        directory=out/name;directory.mkdir()
        stages=[];report=dict(status="ACCOUNTING_CONTROL_ONLY",stages=stages,**wrapper.preparation_observations(stages))
        scope=dict(output=directory,source=directory,stages=stages,report=report,supervisor=supervisor,
                   json=json,need=wrapper.need,save=wrapper.save,sha=wrapper.sha,
                   clean=wrapper.clean,preparation_observations=wrapper.preparation_observations)
        exec(code,scope)
        return scope
    def expected(scope,attempts,started,successful,unknown):
        actual=wrapper.preparation_observations(scope["stages"])
        wanted=dict(preparation_attempts=attempts,actual_preparation_processes=started,
                    successful_preparation_processes=successful,unresolved_preparation_attempts=unknown)
        need(actual==wanted,"complete failure-accounting result")
        persisted=json.loads((scope["output"]/"report.json").read_bytes())
        need(all(persisted[k]==v for k,v in wanted.items()),"same persisted accounting")
        return actual
    def reject(scope,name,argv,exception):
        try:scope["stage"](name,argv)
        except exception:return
        raise AssertionError("failure control unexpectedly returned")
    python=str(Path(sys.executable).absolute())
    success=[python,"-I","-S","-B","-c",'import json;print(json.dumps({"actual_control":True}))']
    scope=context("success-then-nonzero")
    need(scope["stage"]("first",success)=={"actual_control":True},"real successful child JSON")
    expected(scope,1,1,1,0)
    reject(scope,"second",[python,"-I","-S","-B","-c",'print("{}");raise SystemExit(9)'],ValueError)
    results.append(dict(name="success-then-nonzero",counts=expected(scope,2,2,1,0)))
    scope=context("original-spawn-exception")
    reject(scope,"missing",[str(out/"does-not-exist")],FileNotFoundError)
    need(scope["stages"][0]["receipt"]["execution_error"]["type"]=="FileNotFoundError","actual original exception receipt")
    results.append(dict(name="original-spawn-exception",counts=expected(scope,1,0,0,0)))
    scope=context("successful-process-invalid-json")
    reject(scope,"invalid-json",[python,"-I","-S","-B","-c",'print("invalid-json")'],json.JSONDecodeError)
    results.append(dict(name="successful-process-invalid-json",counts=expected(scope,1,1,1,0)))
    class RaiseAfterRealTerminal:
        @staticmethod
        def execute(*args,**kwargs):
            original.execute(*args,**kwargs)
            raise RuntimeError("INJECTED_AFTER_COMPLETE_REAL_ORIGINAL_RECEIPT")
    scope=context("injected-exception-after-real-terminal",RaiseAfterRealTerminal)
    reject(scope,"actual",success,RuntimeError)
    results.append(dict(name="injected-exception-after-real-terminal",counts=expected(scope,1,1,1,0)))
    class MissingReceipt:
        @staticmethod
        def execute(*args,**kwargs):raise RuntimeError("INJECTED_BEFORE_ANY_PROCESS_OR_RECEIPT")
    scope=context("injected-unobserved-attempt",MissingReceipt)
    reject(scope,"unknown",success,RuntimeError)
    results.append(dict(name="injected-unobserved-attempt",counts=expected(scope,1,None,0,1)))
    class MalformedReceipt:
        @staticmethod
        def execute(command,directory,*args,**kwargs):
            (directory/"runner.json").write_bytes(b"{")
            raise RuntimeError("INJECTED_MALFORMED_RECEIPT_WITHOUT_A_PROCESS")
    scope=context("injected-malformed-receipt",MalformedReceipt)
    reject(scope,"unknown",success,RuntimeError)
    results.append(dict(name="injected-malformed-receipt",counts=expected(scope,1,None,0,1)))
    for started in (0,1,None,"true"):
        row=wrapper.preparation_observations([{"receipt":{"started":started}}])
        need(row["actual_preparation_processes"] is None and row["unresolved_preparation_attempts"]==1,
             "nonboolean started cannot assert a launch count")
        results.append(dict(name="nonboolean-started",input=started,counts=row))
    receipts=[]
    for path in sorted(out.rglob("runner.json")):
        raw=path.read_bytes()
        if raw==b"{":continue
        row=json.loads(raw)
        if row.get("started") is True:native_children+=1
        receipts.append(dict(path=path.relative_to(out).as_posix(),bytes=len(raw),sha256=sha(raw),
                             started=row.get("started"),pid=row.get("pid"),exit_code=row.get("exit_code")))
    need(native_children==4,"exactly four actual Python protocol/control children")
    need(a.wrapper.read_bytes()==wrapper_raw and a.supervisor.read_bytes()==supervisor_raw,"original source bytes unchanged")
    need(not any(n=="torch" or n.startswith("torch.")for n in sys.modules),"no Torch imports")
    report=dict(status="PASS_ORIGINAL_PREPARATION_FAILURE_ACCOUNTING_CONTROLS",
                complete_wrapper_sha256=WRAPPER,complete_original_supervisor_sha256=SUPERVISOR,
                control_cases=len(results),actual_python_children=4,
                original_spawn_failures=1,injected_fault_cases=3,
                Torch_executed=False,HIA_native_executed=False,actual_F64_preparation_executed=False,
                results=results,original_receipts=receipts)
    save(out/"report.json",report)
    print(json.dumps(dict(status=report["status"],control_cases=len(results),actual_python_children=4,
                         report_sha256=sha((out/"report.json").read_bytes()))),flush=True)
if __name__=="__main__":main()
