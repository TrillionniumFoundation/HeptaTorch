#!/usr/bin/env python3
"""Execute the exact final original AST blocks with injected observation-only fixtures."""
import ast,hashlib,json,types
from pathlib import Path
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175/owner/native-sgd28-49ca-local-v2")
def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def blocks(raw):
    tree=ast.parse(raw);f=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=="episode")
    t=next(n for n in f.body if isinstance(n,ast.Try))
    start=next(i for i,n in enumerate(t.body)if isinstance(n,ast.Expr)and isinstance(n.value,ast.Call)and isinstance(n.value.func,ast.Attribute)and n.value.func.attr=="finish")
    normal=ast.Module(body=t.body[start:],type_ignores=[])
    cleanup=next(n for n in t.finalbody if isinstance(n,ast.If)and ast.unparse(n.test)=="not finish_ok")
    return compile(ast.fix_missing_locations(normal),"<exact-original-normal-tail>","exec"),compile(ast.fix_missing_locations(ast.Module(body=[cleanup],type_ignores=[])),"<exact-original-cleanup-guard>","exec"),dict(normal_source=[ast.get_source_segment(raw,n)for n in t.body[start:]],cleanup_source=ast.get_source_segment(raw,cleanup))
def fixture(normal,cleanup,kind):
    events=[];row={};session=types.SimpleNamespace(exit_code=0,input=None,output=None,stderr=None,pid=42)
    def finish():
        events.append("finish")
        if kind=="finish-fails":raise RuntimeError("injected finish failure")
    def verify(*args):
        events.append("verify-normal-finish")
        if kind=="verify-fails":raise RuntimeError("injected transport failure")
    def children():events.append("children");return{43}if kind=="child-remains"else set()
    def identity(pid):events.append("pid-identity");return{"pid":42}if kind=="PID-remains"else None
    def cleanup_call(*args):events.append("forced-cleanup");need(args[2]==114,"unchanged absolute cleanup bound");row["cleanup_called"]=True
    ns=dict(n=types.SimpleNamespace(s=session,finish=finish,frames=[]),row=row,capture=types.SimpleNamespace(verify_normal_finish=verify),out=Path("/unused-observation-fixture"),image={"image":{"sha256":"fixture-only"}},json=json,read=lambda p:b"{}",need=need,children=children,pid_identity=identity,finish_ok=False,signal=types.SimpleNamespace(alarm=lambda n:None),time=types.SimpleNamespace(monotonic=lambda:99),deadline=1000,force_cleanup=cleanup_call,traceback=types.SimpleNamespace(format_exc=lambda:"injected observation"))
    error=None
    try:exec(normal,ns)
    except Exception as e:error=dict(type=type(e).__name__,message=str(e))
    exec(cleanup,ns)
    return dict(kind=kind,events=events,error=error,finish_ok=ns["finish_ok"],cleanup_called=bool(row.get("cleanup_called")))
def main():
    result=dict(schema="heptatorch.nativeSGD28.actual-pure-final-cleanup-controls.v1",native_executed=False,process_started=False,actual_pipe_IO_executed=False,rows=[],inputs=[])
    for version in(4,5):
        p=ROOT/("RUN_NATIVE_CASE.v%d.py"%version);b=p.read_bytes();normal,cleanup,source=blocks(b.decode());result["inputs"].append(dict(version=version,**pin(b),exact_AST_blocks=source))
        for kind in("normal","child-remains","PID-remains","verify-fails","finish-fails"):
            row=fixture(normal,cleanup,kind);row["version"]=version
            if kind=="normal":need(row["error"]is None and row["finish_ok"]and not row["cleanup_called"],"normal exact terminal flow")
            else:
                need(row["error"]is not None,"injected final error reached")
                expected=not(version==4 and kind in("child-remains","PID-remains"))
                need(row["cleanup_called"]==expected,"exact observed old counterexample/new cleanup")
                if version==5:need(not row["finish_ok"],"never mark failed terminal complete")
            result["rows"].append(row)
    result["status"]="PASS_EXACT_AST_FINAL_CLEANUP_CONTROLS_ONLY";result["controls"]=10
    p=ROOT/"FINAL_CLEANUP_CONTROLS.json";raw=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode();p.write_bytes(raw);need(p.read_bytes()==raw,"whole control report")
    print(json.dumps(dict(status=result["status"],controls=10,report=pin(raw)),sort_keys=True))
if __name__=="__main__":main()
