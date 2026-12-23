"""HELD versioned observation contract for two fixed optimizer typed-load cases.

The original cases, encoder and population comparator remain unchanged.
Only a validated process-local generator repr at parameter0.metadata.name has
a versioned comparison representation. All original values and full views are
retained, and the entire original encoded view must be recoverable exactly.
"""
import copy
import hashlib
from pathlib import Path
import re
import traceback

VERSION="heptatorch.optimizer30.typed-load-generator-observation.v1"
CASES=("typed-load-f32-moments-to-f64","typed-load-f64-moments-to-f32")
PATH=("facts","optimizer_state","state","ordered_mapping",0,1,
      "ordered_mapping",3,1,"ordered_mapping",1,1)
PRODUCERS={
    "native":"_StateLoading._cast_state_value_locked.<locals>.<genexpr>",
    "pinned-Torch":"Optimizer.load_state_dict.<locals>._cast.<locals>.<genexpr>",
}
CASE_SCHEMA="heptatorch.optimizer3924.typed-state.actual-shared-scenario.v1"
CASE_STATUS="PASS_FINITE_ACTUAL_MODULE_OPTIMIZER_SCENARIO"
ASSERTIONS=(
    "each moment has its own parameter dtype",
    "scalar step follows its independent dtype policy",
    "foreign moment is imported into the destination Owner",
    "nested tensor metadata follows the pinned parameter-directed cast policy",
    "native import leaves the foreign Tensor and Version unchanged",
)
ORIGINALS={
    "common":dict(blob_sha="7baeb3c9a95a4b3ab4a929e8ac7df5b80cfbb70d",bytes=8847,
        sha256="2d6ddf813e4bfb9df54d7327094464bbfa7f340ea7da0032443096fb815e7e5e"),
    "cases":dict(blob_sha="60ccee2d46aea9cc2c18ec2bbc63cdd81b967f22",bytes=31218,
        sha256="09c5d91ac526149c5fbf02502a01e574c84e11b8386df4a0a4218f612b03964f"),
    "readback":dict(blob_sha="4e1d61475b5ab985d2840a793b6ba233bd69472f",bytes=47240,
        sha256="177221285ce8f6588d4ad225581c821ba4e4e78c23726fedcddb8f0b5a2c1a81"),
}
REPLAY_INPUT=dict(blob_sha="dddfea2fb5d4837d8820b28db75946da171cd79b",bytes=3646,
    sha256="f30148930a1aac847ed2adbbd03b899f6304a7bcbae7e0f9624895b0a7dfdd6f")
REPLAY_PROGRAM=dict(blob_sha="86630f027cbd74dbb1de7965d852cbe935be2a4c",bytes=18845,
    sha256="01195a15ed3b05601b89276ca088f64415bb952957284d188bbe1287c418c946")
FRAMES=dict(blob_sha="88ec79221846720b710abcf0d1b02a31beaa104c",bytes=197451,
    sha256="d7779bcb43e3027e9f08e77f8a8a32dd8891a79477356d13d940fc9b72b29cd5")
# HELD. Only a reviewed literal successor may bind a complete actual passing
# six-view SOURCE report after root has captured and published it.
ADMITTED_REPLAY_REPORT = {"path":"continuation/actual_collector_terminal_recovery_v1/optimizer30-six-view-source/ddb285e00a82a72d11864db8229455346c63d5ea/decoded-complete-original-view-source-report.json","blob_sha":"d45e6671fb9e77964689c5f940ac43c3bb07bdff","bytes":85498,"sha256":"fa4ab5114b19e186095071f679e2ce265e84598d6a43272e58654e768fb76f0e"}
_TOKEN=object()

def _need(value,message):
    if not value:
        raise ValueError("Closed optimizer observation: "+message)

def _identity(raw):
    _need(type(raw) is bytes,"complete byte representation")
    return dict(blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest(),
                bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def _pin(row):
    return {key:row[key] for key in ("blob_sha","bytes","sha256")}

def _mapping(value,keys,label):
    _need(type(value) is dict and set(value)=={"ordered_mapping"},
          "closed "+label+" mapping envelope")
    rows=value["ordered_mapping"]
    _need(type(rows) is list and len(rows)==len(keys)
          and all(type(row) is list and len(row)==2 for row in rows),
          "closed "+label+" mapping rows")
    _need(all(type(row[0]) is type(key) and row[0]==key
              for row,key in zip(rows,keys,strict=True)),
          "closed "+label+" mapping keys and order")
    return rows

def _slot(view,case):
    _need(type(view) is dict and set(view)=={"id","facts","assertions","refusal_labels"}
          and view["id"]==case and case in CASES,"closed original comparison view")
    _need(type(view["assertions"]) is list and view["assertions"]==list(ASSERTIONS)
          and view["refusal_labels"]==[],"original typed-load assertion and refusal labels")
    facts=view["facts"]
    _need(type(facts) is dict and set(facts)=={
        "foreign_before","foreign_after","loaded_moment","parameter_after","optimizer_state"},
        "closed original typed-load facts")
    state=facts["optimizer_state"]
    _need(type(state) is dict and set(state)=={"state_keys","state","param_groups"}
          and type(state["state_keys"]) is list
          and len(state["state_keys"])==2
          and type(state["state_keys"][0]) is int and state["state_keys"][0]==0
          and state["state_keys"][1]=="global_metadata","closed original optimizer state envelope")
    entries=_mapping(state["state"],(0,"global_metadata"),"state")
    fields=_mapping(entries[0][1],("step","exp_avg","exp_avg_sq","metadata"),"parameter0")
    metadata=_mapping(fields[3][1],("nested","name"),"parameter0 metadata")
    return metadata[1]

def _repr(value,backend):
    _need(type(backend) is str and backend in PRODUCERS,"closed original backend")
    _need(type(value) is str,"complete generator repr string")
    producer=PRODUCERS[backend]
    prefix="<generator object "+producer+" at "
    _need(value.startswith(prefix) and value.endswith(">"),
          "complete generator repr and exact backend producer")
    token=value[len(prefix):-1]
    _need(re.fullmatch(r"0x[1-9a-f][0-9a-f]{0,15}",token) is not None,
          "complete nonzero lowercase generator address token")
    _need(value==prefix+token+">","one complete original generator repr")
    return dict(complete_raw_repr=value,producer=producer,
                opaque_process_local_address_token=token,backend=backend)

def _marker(case):
    return dict(schema=VERSION,case=case,field_path=list(PATH),
                observation="source-owned recursive cast of the fixed string keep",
                representation="validated process-local generator repr")

def _restore(C,projected,receipt):
    _need(receipt["schema"]==VERSION and receipt["case"] in CASES
          and receipt["field_path"]==list(PATH),"closed inverse receipt")
    case=receipt["case"]
    original=receipt["complete_original_comparison_view"]
    original_raw=C.encode(original)
    _need(_identity(original_raw)==receipt["original_view_identity"],
          "whole original view identity before inverse")
    observed=_repr(receipt["complete_raw_repr"],receipt["backend"])
    _need(observed==receipt["complete_repr_observation"],
          "retained complete repr and producer")
    _need(_slot(original,case)[1]==receipt["complete_raw_repr"],
          "original complete view retains the exact repr at the one field")
    _need(_identity(C.encode(projected))==receipt["projected_view_identity"],
          "whole projected view identity before inverse")
    restored=copy.deepcopy(projected)
    slot=_slot(restored,case)
    _need(type(slot[1]) is dict and C.encode(slot[1])==C.encode(_marker(case)),
          "exact versioned marker at the one inverse field")
    slot[1]=receipt["complete_raw_repr"]
    _need(C.encode(restored)==original_raw,
          "whole original encoded view recovered by the one-field inverse")
    return restored

def _project_case(C,Q,row):
    """Pure core for SOURCE controls; production admission is mandatory below."""
    _need(type(row) is dict and set(row)=={
        "schema","status","id","backend","facts","assertions","errors","native_only",
        "full_Optimizer_qualified"},"closed original typed-load case envelope")
    case=row["id"]
    _need(type(case) is str and case in CASES,"one of exactly two typed-load cases")
    _need(row["schema"]==CASE_SCHEMA and row["status"]==CASE_STATUS
          and row["full_Optimizer_qualified"] is False
          and row["errors"]==[] and row["native_only"]=={},
          "complete unchanged successful original typed-load case")
    _need(type(row["assertions"]) is list
          and row["assertions"]==[dict(label=label,passed=True) for label in ASSERTIONS],
          "all complete original typed-load assertions")
    frozen_case=C.encode(row)
    original=Q.comparison_view(row)
    frozen_view=C.encode(original)
    observed=_repr(_slot(original,case)[1],row["backend"])
    projected=copy.deepcopy(original)
    _slot(projected,case)[1]=_marker(case)
    receipt=dict(schema=VERSION,case=case,backend=row["backend"],field_path=list(PATH),
        original_case_identity=_identity(frozen_case),
        complete_raw_repr=observed["complete_raw_repr"],
        complete_repr_observation=observed,
        complete_original_comparison_view=copy.deepcopy(original),
        original_view_identity=_identity(frozen_view),
        projected_view_identity=_identity(C.encode(projected)),
        entire_original_encoded_view_restored=False,
        original_raw_case_unchanged=False)
    restored=_restore(C,projected,receipt)
    _need(C.encode(restored)==frozen_view and C.encode(original)==frozen_view,
          "whole original comparison view unchanged")
    _need(C.encode(row)==frozen_case,"complete original raw case unchanged")
    receipt["entire_original_encoded_view_restored"]=True
    receipt["original_raw_case_unchanged"]=True
    return projected,receipt

class _Admission:
    def __init__(self,token,identity,value):
        _need(token is _TOKEN,"source-owned admission construction")
        self._token=token
        self.identity=identity
        self.complete_actual_report=value

def admit_original_view_replay(C,complete_report_raw):
    """Refuse while HELD; a future exact report binding is the activation gate."""
    _need(ADMITTED_REPLAY_REPORT is not None,
          "HELD until the complete actual six-view SOURCE report is pinned")
    _need(type(complete_report_raw) is bytes
          and _identity(complete_report_raw)==_pin(ADMITTED_REPLAY_REPORT),
          "complete fixed actual original-view report")
    value=C.decode(complete_report_raw)
    _need(value["schema"]=="heptatorch.optimizer30.original-current-view-replay.source.v1"
          and value["status"]==
          "PASS_ACTUAL_SIX_ORIGINAL_VIEW_REBUILDS_THREE_SINGLE_LEAF_DIFFERENCES_SOURCE_ONLY",
          "actual successful six-view SOURCE status")
    for key in ("actual_CPython","actual_original_projection_executed",
                "actual_original_encoder_executed","all_read_fixed_inputs_rechecked",
                "all_other_original_comparable_view_values_equal"):
        _need(value[key] is True,"actual report true field "+key)
    for key in ("actual_native","actual_Torch","actual_HIA_compiler",
                "original_compare_population_executed","original_compare_population_modified",
                "original_encoder_modified","original_projection_modified",
                "successor_projection_implemented","historical_failure_reclassified",
                "full_Optimizer_qualification","original_raw_case_cross_process_equality_claimed",
                "primary_present"):
        _need(value[key] is False,"actual report false field "+key)
    _need(value["complete_retention_errors"]==[]
          and type(value["actual_original_view_rebuild_count"]) is int
          and value["actual_original_view_rebuild_count"]==6
          and type(value["complete_pair_count"]) is int and value["complete_pair_count"]==3
          and type(value["complete_leaf_difference_count"]) is int
          and value["complete_leaf_difference_count"]==3,
          "complete six-view three-pair actual report")
    _need(value["input"]["identity"]==REPLAY_INPUT,"exact original SOURCE input")
    expected=dict(program=REPLAY_PROGRAM,frames=FRAMES,original_cases=ORIGINALS["cases"],
                  original_common=ORIGINALS["common"],original_readback=ORIGINALS["readback"])
    inputs=value["complete_fixed_inputs"]
    _need(type(inputs) is list and len(inputs)==5
          and len({row["role"] for row in inputs})==5
          and {row["role"]:_pin(row["pin"]) for row in inputs}==expected,
          "all complete original SOURCE files remain pinned")
    compiled=value["complete_compiled_python"]
    _need(type(compiled) is list and len(compiled)==4
          and {_pin(row)["blob_sha"] for row in compiled}==
          {REPLAY_PROGRAM["blob_sha"]}|{ORIGINALS[key]["blob_sha"] for key in ORIGINALS},
          "all four original SOURCE Python inputs compiled")
    roles=("native-a-to-reference-original-strict-result",
           "native-b-to-reference-original-strict-result",
           "native-a-to-native-b-original-strict-result")
    pairs=value["pairs"]
    _need(type(pairs) is list and [row["role"] for row in pairs]==list(roles),
          "all complete original pair roles")
    for pair in pairs:
        _need(pair["original_status"]=="FAIL_ORIGINAL_EXACT_OPTIMIZER_COMPARISON"
              and pair["original_encoded_views_equal"] is False
              and pair["unchanged_original_projection_replayed"] is True
              and pair["original_raw_cases_not_projected_in_place"] is True,
              "old exact comparison failures remain failures")
        changed=pair["complete_leaf_differences"]
        _need(type(changed) is list and len(changed)==1
              and changed[0]["path"]==list(PATH)
              and changed[0]["difference"]=="value",
              "one complete actual leaf difference per original pair")
        sides=pair["sides"]
        _need(type(sides) is list and [side["side"] for side in sides]==["left","right"],
              "both complete original sides")
        for side in sides:
            raw=C.encode(side["complete_reconstructed_view"])
            _need(side["exact_original_encoded_view_equal"] is True
                  and _identity(raw)==side["original_stored_view_encoded_identity"]
                  and side["complete_reconstructed_view_file"]["identity"]==_identity(raw),
                  "entire original view reconstruction and stored identity")
    return _Admission(_TOKEN,_identity(complete_report_raw),copy.deepcopy(value))

def _original_sources(C,Q,R):
    complete=[]
    for name,module in (("common",C),("cases",Q),("readback",R)):
        raw,fact=C.whole(Path(module.__file__),ORIGINALS[name])
        _need(_identity(raw)==ORIGINALS[name],"whole unchanged original "+name+" source")
        complete.append(dict(role=name,complete_fact=fact,identity=_identity(raw)))
    _need(tuple(Q.CASE_NAMES[21:23])==CASES and len(Q.CASE_NAMES)==30,
          "exact original30 population and two typed-load positions")
    return complete

class _ViewAdapter:
    def __init__(self,C,Q,receipts):
        self._C=C
        self._Q=Q
        self._receipts=receipts
    def __getattr__(self,name):
        return getattr(self._Q,name)
    def comparison_view(self,row):
        if row["id"] not in CASES:
            return self._Q.comparison_view(row)
        view,receipt=_project_case(self._C,self._Q,row)
        self._receipts.append(receipt)
        return view

def _case_identities(C,population):
    return [dict(case=row["id"],identity=_identity(C.encode(row)))
            for row in population["cases"]]

def compare_population_versioned(C,R,native,reference,modules,admission,retention):
    """Call the complete unchanged original comparator with one closed adapter.

    The caller must retain this mutable receipt on success and on any exception,
    just as it retains complete original comparison inputs and errors.
    """
    _need(type(admission) is _Admission and admission._token is _TOKEN
          and ADMITTED_REPLAY_REPORT is not None
          and admission.identity==_pin(ADMITTED_REPLAY_REPORT),
          "the pinned actual six-view gate is mandatory for production comparison")
    _need(type(retention) is dict and not retention,"fresh complete versioned receipt")
    Q=modules["optimizer_cases"]
    source_facts=_original_sources(C,Q,R)
    frozen_left,frozen_right=_case_identities(C,native),_case_identities(C,reference)
    original_modules=dict(modules)
    receipts=[]
    retention.update(schema=VERSION,status="ENTERED",complete_actual_source_gate=admission.identity,
        exact_closed_cases=list(CASES),exact_field_path=list(PATH),
        complete_original_sources=source_facts,complete_projection_receipts=receipts,
        original_native_case_identities=frozen_left,original_reference_case_identities=frozen_right,
        original_compare_population_modified=False,original_encoder_modified=False,
        original_cases_modified=False,complete_original_cases_unchanged=False,
        complete_retention_errors=[],source_contract_is_not_numerical_qualification=True)
    selected=dict(modules)
    selected["optimizer_cases"]=_ViewAdapter(C,Q,receipts)
    primary=None
    try:
        complete=R.compare_population(C,"optimizer",native,reference,selected)
        _need(len(complete)==30 and len(receipts)==4
              and [row["case"] for row in receipts]==
              [CASES[0],CASES[0],CASES[1],CASES[1]],
              "all original30 comparisons and exactly four closed view observations")
        retention["status"]="PASS_VERSIONED_COMPLETE_ORIGINAL30_COMPARISON"
        return complete
    except BaseException as error:
        primary=error
        retention["status"]="FAIL_VERSIONED_COMPLETE_ORIGINAL30_COMPARISON"
        retention["complete_error"]=dict(type=type(error).__name__,message=str(error),
                                         traceback=traceback.format_exc())
        raise
    finally:
        try:
            _need(_case_identities(C,native)==frozen_left
                  and _case_identities(C,reference)==frozen_right,
                  "all complete original raw cases remain unchanged")
            _need(set(modules)==set(original_modules)
                  and all(modules[key] is value for key,value in original_modules.items()),
                  "the original module mapping remains unchanged")
            retention["complete_original_cases_unchanged"]=True
        except BaseException as error:
            retention["status"]="FAIL_VERSIONED_COMPLETE_ORIGINAL30_COMPARISON"
            retention["complete_retention_errors"].append(dict(
                type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
            if primary is None:
                raise
            primary.add_note("Versioned observation retention also failed: "+str(error))
