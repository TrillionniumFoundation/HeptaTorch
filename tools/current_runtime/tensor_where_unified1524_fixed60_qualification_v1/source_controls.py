#!/usr/bin/env python3
"""SOURCE only: own1524 dual-reference60 admission and the retained observer controls.

No candidate, interpreter, Torch, transport Session, or replay is started here.
The original source controls remain complete historical source, with no claim
that their earlier results transfer to this candidate or were rerun here.
"""
import argparse,copy,hashlib,importlib.util,json,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
ADMISSION_BOUND=True
ADMIT_SHA='7ff771cda9ab2e0f66ba1d20c4df1a625e524f1f59863780308b048ecc347a39'

def dump(path,value):
    with Path(path).open("x")as stream:
        json.dump(value,stream,sort_keys=True,indent=2,allow_nan=False);stream.write("\n")

def changed_observer_controls(gate,cases,bound):
    """Exercise only the newly changed projection and dense proxy predicates."""
    need=gate.need;positive=[];negative=[]
    for index,projected in enumerate(bound["projected"]):
        if projected is not None:
            need(cases.recover_row(projected)==bound["original"][index],"whole original row projection inverse")
    supported=[r for r in bound["projected"]if r is not None and r["qualification_scope"]in("SAME_DTYPE_NUMERICAL_COMPARISON","PROMOTION_NUMERICAL_COMPARISON")]
    for row in supported:
        for field in("output_alias_before_mutation","output_alias_after_mutation"):
            expected=row[field];proxy=gate.mutation_proxy_expected(expected)
            need(proxy["logical_hex"]==expected["physical_hex"]and proxy["physical_hex"]==expected["physical_hex"]
                 and proxy["shape"]==[expected["numel"]]and proxy["strides"]==[1]
                 and set(proxy)==gate.SNAPSHOT_FIELDS,"dense physical reinterpretation leaves all original bytes present")
            positive.append(dict(index=row["spec"]["index"],field=field,
              original_snapshot_sha256=gate.digest(expected),proxy_snapshot_sha256=gate.digest(proxy)))
    def refusal(label,call):
        try:call()
        except AssertionError as error:
            negative.append(dict(label=label,error_type=type(error).__name__,message=str(error)));return
        raise AssertionError("changed observer accepted invalid fixture: "+label)
    sample=copy.deepcopy(next(r["output"]for r in supported if r["output"]["numel"]>1))
    changes=[
      ("missing-original-field",lambda b:b.pop("base_is_none")),
      ("negative-shape",lambda b:b.update(shape=[-1])),
      ("Bool-is-not-integer-numel",lambda b:b.update(numel=True)),
      ("proxy-dimension-over-original-limit",lambda b:b.update(numel=262145)),
      ("shape-numel-disagreement",lambda b:b.update(shape=[b["numel"]+1],strides=[1])),
      ("overlapping-physical-addresses",lambda b:b.update(shape=[b["numel"]],strides=[0])),
      ("gapped-physical-addresses",lambda b:b.update(shape=[b["numel"]],strides=[2])),
      ("nonzero-fresh-output-offset",lambda b:b.update(storage_offset=b["element_width"])),
      ("padding-outside-complete-output",lambda b:b.update(storage_bytes=b["storage_bytes"]+b["element_width"])),
      ("physical-byte-loss",lambda b:b.update(physical_hex=b["physical_hex"][:-2])),
      ("logical-byte-change",lambda b:b.update(logical_hex=(bytes([bytes.fromhex(b["logical_hex"])[0]^1])+bytes.fromhex(b["logical_hex"])[1:]).hex())),
      ("wrong-original-layout-flag",lambda b:b.update(contiguous=not b["contiguous"])),
      ("wrong-physical-element-width",lambda b:b.update(element_width=b["element_width"]*2)),
      ("requires-grad-outside-original-domain",lambda b:b.update(requires_grad=1))]
    for label,change in changes:
        bad=copy.deepcopy(sample);change(bad)
        refusal(label,lambda bad=bad:gate.mutation_proxy_expected(bad))
    for index in(46,47):
        bad=copy.deepcopy(bound["projected"][index]);bad["qualification_scope"]="SAME_DTYPE_NUMERICAL_COMPARISON"
        refusal("promotion-%d-cannot-be-relabelled-same-dtype"%index,lambda bad=bad:cases.recover_row(bad))
    bad=copy.deepcopy(bound["original"][40]);bad["stage"]="operator"
    refusal("constructor-boundary-cannot-be-native-operator",lambda bad=bad:cases.classify(bad))
    bad=copy.deepcopy(bound["original"][0]["spec"]);bad["condition"]={"identity_of":"other"}
    refusal("original-identity-cannot-reference-forward-role",lambda bad=bad:cases.project_spec(bad))
    need(len(positive)==114 and len(negative)==18,"all57 observed outputs with two unchanged proxy projections; original18 refusals retained")
    return dict(schema="heptatorch.where1524.fixed60.changed-observer-controls.v1",positive=positive,negative=negative,
      positive_count=len(positive),refusals=len(negative),whole_original_rows_restored=59,
      native_executed=False,Torch_executed=False,HIA_interpreter_used=False,
      original_parent_controls_rerun=False,original_reference_negative_controls_rerun=False)

def protocol_source_plan(gate,bound):
    """Pack the exact frozen control commands; symbolic identities are not executions."""
    wire,_=gate.native.framework();need=gate.need
    def token(kind,slot):return(1<<32)|(kind<<24)|slot
    names=list(gate.ROLES)+["wrong-condition-%d"%d for d in(0,2,4,5,6)]+[
      "wrong-other-%d"%d for d in(0,1,4,5,6)]+["incompatible-condition","incompatible-self",
      "empty-condition","empty-self","vector-condition","gradient","gradient-result"]
    handles={name:token(1,i+1)for i,name in enumerate(names)}
    holder=types.SimpleNamespace(wire=wire)
    base=bound["projected"][32]
    for role in gate.ROLES:
        geometry=base["spec"]["self"]if role=="other"else base["spec"][role]
        handles["create-"+role]=gate.native.Run.create(holder,geometry)
    handles["alias-self"]=gate.native.Run.alias(holder,handles["self"],base["spec"]["self"])
    queries={}
    for i,role in enumerate(gate.ROLES):
        q=[0]*14;q[6]=token(2,i+1);q[7]=token(3,i+1);q[12]=token(6,i+1);queries[role]=q
    plan=gate.protocol_plan(wire,handles,queries)
    rows=[]
    for row in plan:
        request=wire.packet(row["commands"])
        rows.append(dict(label=row["label"],expected_status=row["status"],late=row["late"],
          commands=len(row["commands"]),request_bytes=len(request),request_sha256=gate.sha(request)))
    need(len(rows)==80 and sum(row["late"]for row in rows)==8 and len({r["label"]for r in rows})==80,
         "original protocol plan count; all late failures are included")
    need(sum(row["expected_status"]==0 for row in rows)==1
         and next(row for row in rows if row["expected_status"]==0)["label"]=="other-dtype-0"
         and all(row["expected_status"]!=0 for row in rows if row["late"]),
         "only the unchanged I64/F32 packet is an acceptance; all eight late failures remain refusals")
    return dict(schema="heptatorch.where1524.fixed60.protocol-source-plan.v1",rows=rows,
      planned_transactions=80,post_release_stale_refusals=3,total_planned_refusals=82,
      total_planned_acceptances=1,total_original_protocol_transactions=83,
      late_failures_included_in_total=8,symbolic_handles_only=True,
      responses_generated=False,Owner_generated=False,native_executed=False)

def main(a):
    if not ADMISSION_BOUND or ADMIT_SHA is None:
        raise AssertionError("own1524 SOURCE/cold and exact dual-reference admission are not frozen; inactive draft")
    raw=(HERE/"admit.py").read_bytes()
    if hashlib.sha256(raw).hexdigest()!=ADMIT_SHA:raise AssertionError("whole exact dual-reference60 admission")
    spec=importlib.util.spec_from_file_location("where60_SOURCE_admission",HERE/"admit.py")
    admit=importlib.util.module_from_spec(spec);sys.modules[spec.name]=admit
    exec(compile(raw,str(HERE/"admit.py"),"exec",dont_inherit=True,optimize=0),admit.__dict__)
    need=admit.need
    need(sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize and sys.dont_write_bytecode,
         "original isolated unoptimized SOURCE environment")
    a.output.mkdir(parents=True,exist_ok=False)
    profile,ledger,contract=admit.admit(a.expected_contract_sha256)
    reference,bound=admit.reference_binding(contract,ledger)
    gate=admit.module(HERE/"gate.py","where60_SOURCE_gate",contract["local_inputs"]["gate.py"]["sha256"],ledger)
    controls=changed_observer_controls(gate,admit.cases,bound)
    protocol=protocol_source_plan(gate,bound)
    admit.finish_inputs(ledger)
    for name,value in(("source-proof.json",profile),("reference-binding.json",reference),
       ("changed-observer-controls.json",controls),("protocol-source-plan.json",protocol),
       ("input-inventory.json",ledger)):
        dump(a.output/name,value)
    report=dict(schema="heptatorch.where1524.fixed60.SOURCE-controls.v1",status="PASS_SOURCE_ONLY",
      contract_sha256=a.expected_contract_sha256,source_sha256=admit.SOURCE,native_sha256=admit.NATIVE,
      complete_local_source_files=len(contract["local_inputs"])+1,complete_parent_source_files=247,
      scope_plan=bound["plan"],changed_observer_positive=114,changed_observer_refusals=18,
      protocol_plan=83,protocol_refusals_planned=82,protocol_acceptances_planned=1,late_failures_included=8,bound_inputs=len(ledger),
      output_files={name:admit.file_digest(a.output/name)for name in(
        "source-proof.json","reference-binding.json","changed-observer-controls.json",
        "protocol-source-plan.json","input-inventory.json")},
      native_executed=False,Torch_executed=False,HIA_interpreter_used=False,
      original_parent_controls_rerun=False,original_reference_negative_controls_rerun=False,
      all48_upstream_compatible=False,all60_upstream_compatible=False,full_upstream_contract_qualified=False)
    dump(a.output/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--expected-contract-sha256",required=True)
    p.add_argument("--output",required=True,type=lambda x:Path(x).resolve());main(p.parse_args())
