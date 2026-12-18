"""Admit the exact complete original observers, custody reader and frozen case population."""
import argparse,ast,hashlib,json,stat,sys
from pathlib import Path
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"ordinary complete observation source")
    b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"stable entire source");return b
def inverse(old,new,rule,count):
    need(pin(old)==rule["original"] and pin(new)==rule["derived"] and len(rule["edits"])==count and rule["whole_original_inverse"] is True,"whole inverse pins and population")
    forward=old.decode()
    for e in rule["edits"]:
        need(forward.count(e["before"])==e["count"],"whole original forward cardinality");forward=forward.replace(e["before"],e["after"])
    back=new.decode()
    for e in reversed(rule["edits"]):
        need(back.count(e["after"])==e["count"],"whole original reverse cardinality");back=back.replace(e["after"],e["before"])
    need(forward.encode()==new and back.encode()==old,"entire original source restores byte for byte")
def functions(raw):return {n.name:ast.get_source_segment(raw.decode(),n) for n in ast.walk(ast.parse(raw)) if isinstance(n,ast.FunctionDef)}
def verify(root):
    root=Path(root);index=json.loads(read(root/"source-index.json"));files={x.name:read(x) for x in root.iterdir()}
    need(set(files)==set(index["files"])|{"source-index.json"},"whole declared observation source population")
    def locked(candidate):
        need(set(candidate)==set(files),"whole source membership")
        for name,wanted in index["files"].items():need(pin(candidate[name])==wanted,"whole source pin "+name)
        for name,raw in candidate.items():
            if name.endswith(".py"):ast.parse(raw)
    locked(files)
    need(pin(files["basis-observer.py"])==dict(bytes=12123,sha256="d3e7a3cfa38af26ab54d5be45d185d8e8abd3f82fcd8423f8e6025fbfede57aa"),"whole original public observer")
    inverse(files["basis-observer.py"],files["observer.py"],json.loads(files["observer-inverse.json"]),2)
    old,new=functions(files["basis-observer.py"]),functions(files["observer.py"])
    need(set(old)==set(new) and {k for k in old if old[k]!=new[k]}=={"create","tensor"},"all original Owner/frame/release observation methods unchanged")
    need(all(old[k]==new[k] for k in ("issue","owner","finish")),"complete original exact Owner rollback and every frame")
    inverse(files["basis-paired-admission3410.py"],files["basis-paired-admission-v2.py"],json.loads(files["paired-inverse.json"]),28)
    inverse(files["basis-paired-admission-v2.py"],files["paired_admission.py"],json.loads(files["paired-inverse-v3.json"]),12)
    old,new=functions(files["basis-paired-admission3410.py"]),functions(files["paired_admission.py"])
    need(all(old[k]==new[k] for k in ("_process","bind","load","inventory")),"all original full physical/process/product gates unchanged")
    need(pin(files["cases.json"])==dict(bytes=349097,sha256="cea2087262789e21155aa52b88a8c9b57f18de1381044d53233fe358c1d4f393"),"complete already-collected fixed raw input plan")
    plan=json.loads(files["cases.json"])
    need(len(plan["cases"])==plan["expected_case_count"]==203 and len(plan["native_rejections"])==12 and plan["expected_cycle_count"]==387,"entire fixed reference and rollback population")
    need(len(set(x["name"] for x in plan["cases"]))==203 and len(plan["original_tensor_fields"])==14,"complete unique cases and original fourteen fields")
    need(sum(bool(x["expect_forward_error"]) for x in plan["cases"])==8 and sum(bool(x["expect_backward_error"]) for x in plan["cases"])==3,"full declared error population")
    need(all(r["expected_outer_status"]==7 and r["all_Owner_bytes_unchanged"] is True for r in plan["native_rejections"]),"all malformed-wire rollback gates")
    need(pin(files["current_runtime_process.py"])==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523") and pin(files["resource.py"])==dict(bytes=7709,sha256="20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3"),"whole original process and resource contracts")
    inverse(files["basis-driver-v1.py"],files["basis-driver-v2.py"],json.loads(files["driver-inverse-v2.json"]),1)
    inverse(files["basis-driver-v2.py"],files["basis-driver-v4.py"],json.loads(files["driver-inverse-v3.json"]),3)
    need(pin(files["public-gradient-ownership-bodies.json"])==dict(bytes=14686,sha256="c5f76d5af885e995c7d011739f77b80714235466222f09eb3ab513805bdadb7b"),"whole current original public ownership bodies")
    inverse(files["basis-ownership-source-v2.py"],files["ownership_source.py"],json.loads(files["ownership-source-inverse-v3.json"]),2)
    inverse(files["basis-run-v1.py"],files["basis-run-v2.py"],json.loads(files["run-inverse-v2.json"]),1)
    inverse(files["basis-run-v2.py"],files["run.py"],json.loads(files["run-inverse-v3.json"]),2)
    inverse(files["basis-source-check-v1.py"],files["basis-source-check-v2.py"],json.loads(files["source-check-inverse-v2.json"]),2)
    inverse(files["basis-source-check-v2.py"],files["basis-source-check-v3.py"],json.loads(files["source-check-inverse-v3.json"]),1)
    need(pin(files["protocol-source-v3.json"])==dict(bytes=107471,sha256="5f0654e3b856248197e84119d759f5b7540e9b05d1865b10a7bc475e154f7f0b"),"whole current31 protocol and graph bodies")
    need(len(json.loads(files["protocol-source-v3.json"]))==31,"complete source-derived graph protocol population")
    inverse(files["basis-protocol-contract-v3.py"],files["protocol_contract.py"],json.loads(files["protocol-contract-inverse-v4.json"]),8)
    inverse(files["basis-source-check-v3.py"],files["basis-source-check-v4.py"],json.loads(files["source-check-inverse-v4.json"]),4)
    inverse(files["basis-driver-v4.py"],files["driver.py"],json.loads(files["driver-inverse-v5.json"]),1)
    inverse(files["basis-source-check-v4.py"],files["source_check.py"],json.loads(files["source-check-inverse-v5.json"]),4)
    original_driver=files["basis-driver-v4.py"].decode();current_driver=files["driver.py"].decode()
    need(original_driver.count("for name in watched:")==3 and current_driver==original_driver.replace("for name in watched:","for name in sorted(watched):"),"only all three original watched-set iterations receive deterministic ordering")
    old_functions,new_functions=functions(files["basis-driver-v4.py"]),functions(files["driver.py"])
    need(set(old_functions)==set(new_functions) and {name for name in old_functions if old_functions[name]!=new_functions[name]}=={"observe"},"all other original driver functions remain whole-byte identical")
    loop_count=0
    for node in ast.walk(ast.parse(files["driver.py"])):
        if isinstance(node,ast.For) and isinstance(node.iter,ast.Call) and isinstance(node.iter.func,ast.Name) and node.iter.func.id=="sorted" and len(node.iter.args)==1 and isinstance(node.iter.args[0],ast.Name) and node.iter.args[0].id=="watched" and not node.iter.keywords:loop_count+=1
    need(loop_count==3,"exactly all three original watched iterations sort the same complete set")
    import importlib.util
    spec=importlib.util.spec_from_file_location("ce_complete_graph_owner_controls",root/"protocol_owner_controls.py")
    checker=importlib.util.module_from_spec(spec);spec.loader.exec_module(checker)
    graph_controls=checker.verify(root)
    controls=[]
    for name in ("observer.py","owner_client.py","lifetime.py","memory.py","paired_admission.py","cases.json","driver.py","current_runtime_process.py","protocol_contract.py","protocol-source-v3.json","graph-retention-bodies-v4.json","pre-backward-owner-fixture-v4.json","protocol_owner_controls.py"):
        broken=dict(files);broken[name]=files[name]+b"\n"
        try:locked(broken)
        except ValueError:controls.append(dict(name=name,complete_source_mutation_rejected=True))
        else:raise ValueError("corrupted complete source admitted: "+name)
    return dict(schema="heptatorch.class-index-ce.complete-native-source.v1",status="PASS_COMPLETE_NATIVE_OBSERVER_SOURCES",
        source_inputs={k:pin(v) for k,v in files.items()},complete_inverse_edits=[2,28,1],successor_inverse_edits=[12,3,2,1,2,2,1],corruption_controls=controls,
        graph_retention_controls=graph_controls,deterministic_original_watched_iterations=3,whole_original_driver_inverse=True,
        cases=203,cycles=387,rejection_cases=12,original_tensor_fields=14,complete_descriptor_words=84,complete_Owner_tables=8,
        native_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--report",type=Path,required=True);a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"real isolated source gate")
    report=verify(Path(__file__).resolve().parent);a.report.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:report[k] for k in ("status","cases","cycles","rejection_cases","original_tensor_fields")}))
if __name__=="__main__":main()
