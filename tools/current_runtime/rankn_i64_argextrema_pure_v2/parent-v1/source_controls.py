#!/usr/bin/env python3
"""Full unchanged parent191 controls plus exact153 inverse/boundary controls."""
import argparse,copy,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
B=HERE.parents[3]
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
    sys.modules[name]=m;spec.loader.exec_module(m);return m
reader=load(HERE/"read_record.py","argextrema153_source_reader")
lineage=load(HERE/"lineage.py","argextrema153_source_lineage")
replay=load(HERE/"replay.py","argextrema153_source_replay");E=replay.E;need=E.need
boundary=load(HERE/"boundary.py","argextrema153_source_boundary")
def main(a):
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"fixed pure interpreter")
    c=reader.verify_sources(a.expected_contract_sha256);a.output.mkdir(parents=True,exist_ok=False)
    parent=load(HERE/"parent-v5/source_controls.py","argextrema153_unmodified_parent191_controls")
    # Only three absolute context bindings restore the original repository
    # locations after placing all unchanged parent25 sources under parent-v5.
    need(parent.HERE==HERE/"parent-v5"and parent.reader.HERE==parent.HERE,"exact relocated complete parent")
    parent.B=B
    parent.reader.PRODUCER=HERE.with_name("rankn_i64_dims_reduce_qualification_v3")
    parent.FAILED_PRODUCER=HERE.with_name("rankn_i64_dims_reduce_qualification_v1")
    parent.main(argparse.Namespace(expected_contract_sha256=lineage.PARENT_SHA,output=a.output/"parent191"))
    inherited=json.loads((a.output/"parent191/report.json").read_bytes())
    need(inherited["negative_count"]==191 and inherited["actual_multipage_negative_controls"]==26
         and inherited["transport_negative_controls"]==26 and inherited["native_executed"]is False
         and inherited["Torch_executed"]is False,"all original191 format/EOF/Owner controls actually executed")
    producer=reader.load(reader.PRODUCER/"admit.py","argextrema153_source_original_admit",reader.PRODUCER_ADMIT)
    pc,ledger=producer.verify_local(reader.PRODUCER_CONTRACT)
    need(len(pc["local_inputs"])+1==101,"all101 complete new producer sources and full preceding87 inverse")
    parent_raw=(HERE/"parent-v5/source-contract.json").read_bytes();previous=json.loads(parent_raw)
    originals={}
    for name in set(previous["local_inputs"])|{"source-contract.json"}:
        path=HERE/"parent-v5"/name
        originals[name]=dict(text=path.read_text(),mode=stat.S_IMODE(path.stat().st_mode))
    active={name:dict(text=(HERE/name).read_text(),mode=stat.S_IMODE((HERE/name).stat().st_mode))
            for name in lineage.CHANGED|lineage.REUSED}
    derivation=json.loads((HERE/"full-file-derivation.json").read_bytes())
    need(len(lineage.recover_full_parent(parent_raw,originals,active,derivation))==25,"all25 parent files full inverse")
    negative=[]
    def reject(name,call):
        try:call()
        except (AssertionError,ValueError,KeyError,TypeError,OSError)as error:
            negative.append(dict(name=name,error_type=type(error).__name__,error=str(error)));return
        raise AssertionError("accepted153 source/control corruption: "+name)
    for key,value in(("cases",85071),("geometries",1461),("processes",1462),("success",56075),
       ("rejected",28995),("protocol_refusals",149),("late_failure_transactions",7),("snapshot_fields",16),
       ("original_parent_files",24),("original_format_negative_controls",190),("exact_H_transport_entries",1),
       ("native_job_id","wrong"),("producer_contract_sha256","0"*64),("parent_pure_contract_sha256","0"*64),
       ("native_executed_by_reader",True),("native_qualification_transferred",True),
       ("raw_H_authority_required_outside_native_record",False),("requires_actual_successful_native_job",False),
       ("successful_batches",0),("cases",True)):
        changed=copy.deepcopy(c);changed[key]=value
        reject("contract-"+key+"-"+str(value),lambda changed=changed:lineage.verify_contract(changed))
    for key,value in(("source_sha256","0"*64),("native_sha256","0"*64),("build_sha256","0"*64),
                      ("functions",1418),("units",26),("source_contract_sha256","0"*64)):
        changed=copy.deepcopy(c);changed["candidate"][key]=value
        reject("candidate-"+key,lambda changed=changed:lineage.verify_contract(changed))
    for name in("read_record.py","evidence.py","replay.py","source-contract.json"):
        changed=copy.deepcopy(originals);changed[name]["text"]+="\n"
        reject("whole-parent-"+name,lambda changed=changed:lineage.recover_full_parent(parent_raw,changed,active,derivation))
    changed=copy.deepcopy(originals);changed["read_record.py"]["mode"]^=1
    reject("whole-parent-mode",lambda:lineage.recover_full_parent(parent_raw,changed,active,derivation))
    for label,mutation in(("missing",lambda x:x.pop("replay.py")),("extra",lambda x:x.update(extra=dict(text="",mode=384)))):
        changed=copy.deepcopy(originals);mutation(changed)
        reject("whole-parent-"+label,lambda changed=changed:lineage.recover_full_parent(parent_raw,changed,active,derivation))
    for name in sorted(lineage.CHANGED|lineage.REUSED):
        changed=copy.deepcopy(active);changed[name]["text"]+="\n"
        reject("complete-derived-"+name,lambda changed=changed:lineage.recover_full_parent(parent_raw,originals,changed,derivation))
    for key,value in(("schema","wrong"),("parent_contract_sha256","0"*64),("producer_after_sha256","0"*64),
                      ("qualification_transferred",True)):
        changed=copy.deepcopy(derivation);changed[key]=value
        reject("whole-inverse-"+key,lambda changed=changed:lineage.recover_full_parent(parent_raw,originals,active,changed))
    changed=copy.deepcopy(derivation);changed["changed"]["read_record.py"]["ndiff"].append("+ wrong\n")
    reject("whole-inverse-corrupted",lambda:lineage.recover_full_parent(parent_raw,originals,active,changed))
    source_negative_count=len(negative);need(source_negative_count==45,"all45 explicit new source/inverse controls")
    def fixture(name):
        root=a.output/("boundary-"+name);root.mkdir()
        authority=a.output/(name+"-external-authority.json");authority.write_bytes(b"synthetic-format-only\n")
        (root/"recorded.bin").write_bytes(b"complete synthetic recorded bytes")
        (root/"records.json").write_bytes(b"synthetic-catalog-only")
        (root/"report.json").write_bytes(b"synthetic-report-only")
        return root,authority,{"recorded.bin":parent.full_record(root/"recorded.bin")}
    root,authority,census=fixture("positive")
    names,binding=boundary.bind(root,authority,census,E)
    need(names=={"recorded.bin","records.json","report.json"}and binding["out_of_band_H_transport_entries"]==0,
         "outside authority with exact native file population")
    boundary_start=len(negative)
    def control(name,mutation):
        root,authority,census=fixture(name);changed=mutation(root,authority,census)
        if changed is not None:authority,census=changed
        reject("external-authority-"+name,lambda:boundary.bind(root,authority,census,E))
        for path in root.rglob("*"):
            if path.is_symlink():path.unlink()
        if authority.is_symlink():authority.unlink()
    control("missing-record",lambda r,a,c:(r/"recorded.bin").unlink())
    control("extra-record",lambda r,a,c:(r/"extra.bin").write_bytes(b"x")and None)
    control("empty-sidecar",lambda r,a,c:(r/".unbound-empty-sidecar").write_bytes(b"")or None)
    def authority_inside(r,a,c):
        p=r/"authority.json";p.write_bytes(a.read_bytes());return p,c
    control("inside",authority_inside)
    def nested_inside(r,a,c):
        p=r/"authority";p.mkdir();q=p/"original.json";q.write_bytes(a.read_bytes());return q,c
    control("inside-subdirectory",nested_inside)
    for name in("records.json","report.json"):
        control("self-"+name,lambda r,a,c,name=name:(a,dict(c,**{name:parent.full_record(r/name)})))
    control("traversal",lambda r,a,c:(a,{"../outside":c["recorded.bin"]}))
    control("absolute",lambda r,a,c:(a,{str(r/"recorded.bin"):c["recorded.bin"]}))
    control("missing-authority",lambda r,a,c:(a.with_name("missing-authority.json"),c))
    def linked_record(r,a,c):os.link(r/"recorded.bin",r/"same-hardlink")
    control("hardlinked-record",linked_record)
    def linked_member(r,a,c):(r/"extra-symlink").symlink_to(a)
    control("symlink-member",linked_member)
    def linked_authority(r,a,c):
        p=a.with_name(a.name+".symlink");p.symlink_to(a);return p,c
    control("symlink-authority",linked_authority)
    changed=copy.deepcopy(census);changed["recorded.bin"]["bytes"]=False
    reject("external-authority-boolean-extent",lambda:boundary.bind(root,authority,changed,E))
    need(len(negative)-boundary_start==14 and len(negative)==59,"all14 exact-boundary plus45 inverse controls")
    ref,recipes,expected=producer.reference_binding(pc,ledger)
    gate=producer.module(reader.PRODUCER/"gate.py","argextrema153_source_fixed_gate",pc["local_inputs"]["gate.py"]["sha256"],ledger)
    rows=[];counts=dict(cases=0,geometries=0,success=0,rejected=0,successful_batches=0)
    for group in producer.reference_groups(expected):
        n=sum(x["status"]=="SUCCESS"for x in group);batches=list(gate.batches(group))
        success_batches=sum(batch[0]["status"]=="SUCCESS"for batch in batches)
        row=dict(index=group[0]["spec"]["geometry"]["index"],cases=len(group),success=n,rejected=len(group)-n,
                 successful_batches=success_batches)
        need(row["index"]==len(rows),"full fixed reference geometry order")
        rows.append(row)
        for key in("cases","success","rejected","successful_batches"):counts[key]+=row[key]
        counts["geometries"]+=1
    declared=json.loads((HERE/"fixed-reference-batch-census.json").read_bytes())
    need(declared==dict(schema="heptatorch.argextrema153.fixed-pure-batch-census.v1",
      observations_sha256=producer.OBS_SHA,counts=counts,geometries=rows),"all85072 original reference rows/batches unchanged")
    need(counts==dict(cases=85072,geometries=1462,success=56076,rejected=28996,
                     successful_batches=c["successful_batches"]),"complete independent153 source population")
    producer.finish_inputs(ledger);reader.verify_sources(a.expected_contract_sha256)
    for path in HERE.rglob("*.py"):compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0)
    report=dict(schema="heptatorch.argextrema153.independent-pure-source-controls.v1",
      status="PASS_COMPLETE_PARENT25_INVERSE_AND_INDEPENDENT153_SOURCE_CONTROLS_ONLY",
      pure_contract_sha256=a.expected_contract_sha256,producer_contract_sha256=reader.PRODUCER_CONTRACT,
      source_sha256=producer.SOURCE,native_sha256=producer.NATIVE,counts=counts,
      parent_source_files=25,producer_source_files=101,original191_controls_preserved=True,
      inherited_format_negative_controls=191,inherited_multipage_negative_controls=26,
      inherited_transport_negative_controls=26,inherited_report_sha256=E.sha((a.output/"parent191/report.json").read_bytes()),
      successor_negative_count=len(negative),successor_negative_controls=negative,
      source_inverse_negative_controls=source_negative_count,external_boundary_negative_controls=14,
      total_negative_controls=191+len(negative),positive_external_boundary=binding,
      parent_control_context_relocation=["B","reader.PRODUCER","FAILED_PRODUCER"],
      actual_native_qualification_transferred=False,native_executed=False,Torch_executed=False,
      reference_rerun=False,numerical_matrix_qualified=False,all_bound_source_bytes_modes_unchanged=True)
    reader.dump(a.output/"complete-input-census.json",ledger)
    reader.dump(a.output/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--expected-contract-sha256",required=True)
    p.add_argument("--output",type=lambda x:Path(x).absolute(),required=True);main(p.parse_args())
