"""Explicit isolated source binding for one complete reordered link's 300-second budget."""
import ast,contextlib,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
POLICY="only-full51-reordered-session-300s-v1"
ORIGINAL_PROCESSES="c75c17340b338180c58bf16a25d93daca24c18a46c4369c710cc510059d4b783"
DERIVED_PROCESSES="f6e42b1dce97a5522b879428ca63ddb93b02af780b00099efd65a64b6ddb47ff"

def bind_sources(S,args,inputs):
    index=json.loads(inputs.bind(HERE/"source-index.json",args.source_manifest_sha256))
    S.need(index["schema"]=="heptatorch.desktop59.reordered300-source.v1"
      and index["policy"]==POLICY,"complete explicit source and resource contract")
    S.fixed_members(HERE,index["files"],inputs,extras=("source-index.json",))
    for name in index["files"]:
        raw=inputs.bind(HERE/name)
        if name.endswith(".py"):compile(raw,str(HERE/name),"exec",dont_inherit=True,optimize=0)
    proof=json.loads(inputs.bind(HERE/"whole-source-inverses.json"))
    for row in proof["derivations"]:
        before=inputs.bind(HERE/"basis"/row["name"])
        after=inputs.bind(HERE/row["name"])
        S.need(S.pin(before)=={k:row["original"][k] for k in ("bytes","sha256")}
          and S.pin(after)=={k:row["derived"][k] for k in ("bytes","sha256")},"whole source inverse pins")
        restored=after
        for change in reversed(row["changes"]):
            old,new=change["before"].encode(),change["after"].encode()
            S.need(restored.count(new)==change["count"]==1,"entire exact inverse replacement")
            restored=restored.replace(new,old)
        S.need(restored==before,"every original byte recovered")
        a,b=S.definitions(before),S.definitions(after)
        S.need(a.keys()==b.keys() and sorted(n for n in a if a[n]!=b[n])==sorted(row["changed_function_ASTs"]),
          "only the explicitly listed functions changed")
    S.need(inputs.bind(args.stage/"qualifier/processes.py",ORIGINAL_PROCESSES)
      ==inputs.bind(HERE/"basis/processes-reordered300.py"),"same actual original process observer")
    S.need(inputs.bind(args.project/"tests/generator_workspace32_abi59_ci_v1/native59.py")
      ==inputs.bind(HERE/"basis/native59.py")
      and inputs.bind(args.project/"tests/generator_workspace32_abi59_ci_v1/pure59.py")
      ==inputs.bind(HERE/"basis/pure59.py"),"same full original native and pure producers")
    return dict(policy=POLICY,source_manifest=S.pin(inputs.bind(HERE/"source-index.json")),
                original_requested_seconds=30,actual_reordered_seconds=300,
                all_other_process_deadlines_unchanged=True)

def checked_budget(S,rows):
    S.need(len(rows)==71,"all original 71 process rows before budget qualification")
    changed=[]
    for row in rows:
        reordered=row["current51_object_reordered_link"]
        S.need(type(reordered) is bool and row["execution_budget_policy"]==POLICY
          and row["original_requested_timeout_seconds"]==30
          and row["effective_timeout_seconds"]==(300 if reordered else 30),
          "actual per-process budget matches explicit complete-reordered-only policy")
        if reordered:
            S.need(row["index"]==70 and row["binary_sha256"]==S.LINKER
              and row["kind"]=="fixed-native-tool" and row["exit_code"]==0
              and row["timed_out"] is False and row["error"] is None,
              "the one full51-object reordered tool actually completed")
            changed.append(row["index"])
    S.need(changed==[70],"only original last reordered-session process budget changed")
    return dict(policy=POLICY,changed_process_indexes=changed,requested_seconds=30,actual_seconds=300)

@contextlib.contextmanager
def qualifier_modules(S,package,inputs):
    names=("admission","observe","processes","controls","client")
    previous={name:sys.modules.get(name) for name in names}
    try:
        result={}
        for name in names[:-1]:
            path=HERE/"processes-reordered300.py" if name=="processes" else Path(package)/(name+".py")
            expected=DERIVED_PROCESSES if name=="processes" else None
            value=S.module(path,name,inputs,expected)
            result[name]=sys.modules[name]=value
        result["run"]=S.module(Path(package)/"run.py","exact2662_original_entry59_resource300",inputs)
        yield result
    finally:
        for name,value in previous.items():
            if value is None:sys.modules.pop(name,None)
            else:sys.modules[name]=value
