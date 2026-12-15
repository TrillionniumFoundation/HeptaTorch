"""Additional Saved/Tensor source-domain evidence; never an Owner verifier."""
import hashlib
import re

SOURCE="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
BASELINE="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
LIMIT=1073741824
FROZEN_BINDING="744ce8479fd598af7f81dc44509799806afb1722d89123a6b3b69bf4960d491a"
FACTS={
 "saved_create":"e8e4894dc542979155e18bbf002015c9c11f5d2baf47a5f7f93ebf086161a3c0",
 "so_saved_live":"0e0ee7cd8b5bd76419d657935624e3be03ea8ea6c33395a13dffdc74c3deb9e7",
 "so_tensor_live":"bfb8262435c5f4be26792532c5b251344bb0a44da6be9eefa9fffa53f0d53ede",
 "dtype_original_weak_lock":"848230d24d629f84e10a112135eabab015a36aaa1419111a9755508c3d0d6df7",
}

def need(ok,label):
    if not ok:raise ValueError(label)

def sha(raw):return hashlib.sha256(raw).hexdigest()

def functions(raw,count):
    matches=list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]* entry\([A-Za-z_][A-Za-z_0-9]*\)\n.*?^end\n",raw,re.M|re.S))
    result={m[1].decode():m[0] for m in matches}
    need(len(matches)==len(result)==count,"whole unique function population")
    need(raw[:matches[0].start()]+b"".join(result.values())==raw,"entire source byte coverage")
    return result

def source_contract(current,historical):
    need(sha(current)==SOURCE and sha(historical)==BASELINE,"exact current2019 and original800 source")
    actual,old=functions(current,2019),functions(historical,800)
    need(all(sha(old[n])==pin for n,pin in FACTS.items()),"all four entire original role/offset definitions")
    for name in ("saved_create","dtype_original_weak_lock"):
        need(actual[name]==old[name],"whole unchanged role creator/lookup: "+name)
    create=old["saved_create"]
    need(b'  v55:u64 = const() {"value":5}\n  v56:u64 = call(v47,v55) {"function":"so_slot_new"}\n'
         b'  v57:u64 = call(v47,v55,v56) {"function":"so_slot_lookup"}\n' in create,"Saved allocates table kind5")
    need(b'  v68:u64 = const() {"value":40}\n  v69:u64 = int.add.wrap(v57,v68)\n'
         b'  v70:u64 = const() {"value":232}\n  v71:u64 = int.add.wrap(v50,v70)\n'
         b'  v72:u64 = call(v47,v71) {"function":"getw"}\n'
         b'  v73:u64 = call(v47,v69,v72) {"function":"so_uput"}\n' in create,"Saved byte offset is row byte40/word5")
    before=b'  v51:bool = compare.gt(v46,v50)\n'
    after=(b'  offset_above_limit:bool = compare.gt(v46,v50)\n'
           b'  empty_span_zero:u64 = const() {"value":0}\n'
           b'  saved_span_nonempty:bool = compare.ne(v49,empty_span_zero)\n'
           b'  v51:bool = bool.and(saved_span_nonempty,offset_above_limit)\n')
    need(actual["so_saved_live"].count(after)==1
         and actual["so_saved_live"].replace(after,before,1)==old["so_saved_live"],
         "whole Saved lookup inverse preserves kind5 and byte40 field")
    tensor_prefix=(b'  v44:u64 = const() {"value":32}\n'
                   b'  v45:u64 = int.add.wrap(v41,v44)\n'
                   b'  v46:u64 = call(v39,v45) {"function":"so_uget"}\n')
    tensor_kind=(b'  v2:u64 = const() {"value":1}\n'
                 b'  v3:u64 = call(v0,v2,v1) {"function":"so_slot_lookup"}\n')
    need(all(tensor_prefix in f and tensor_kind in f for f in (old["so_tensor_live"],actual["so_tensor_live"])),
         "both complete Tensor lookups use kind1 byte32/word4")
    need(b'  v2:u64 = const() {"value":4}\n'
         b'  v3:u64 = call(v0,v2,v1) {"function":"so_slot_lookup"}\n'
         in actual["dtype_original_weak_lock"],"kind4 is Weak, not Saved")
    return dict(schema="heptatorch.common2019.saved-domain.role-contract.v1",
        source_sha256=SOURCE,historical_source_sha256=BASELINE,
        original_functions=FACTS,current_functions={n:sha(actual[n])for n in FACTS},
        role_fields={"Tensor":{"kind":1,"byte_offset":32,"word":4},
                     "Saved":{"kind":5,"byte_offset":40,"word":5},"Weak":{"kind":4}},
        maximum_allowed_byte_offset=LIMIT,original_frozen_scanner_sha256=FROZEN_BINDING,
        original_source_modified=False,original_numerical_or_Owner_predicates_modified=False,
        all_runtime_rows_still_require_original_complete_Owner_verification=True)

def verify_offsets(snapshot):
    """Call only after the original full raw decode and complete Owner verifier.

    This is an additional finite source-applicability predicate. It neither
    verifies Owner transitions nor substitutes for any original numerical gate.
    """
    need(isinstance(snapshot,dict) and isinstance(snapshot.get("tables"),dict),"original complete decoded Owner")
    tables=snapshot["tables"]
    if snapshot.get("length")==0:
        need(snapshot.get("pointer")==0 and tables=={},"original empty Owner table representation")
        return dict(empty_owner=True,tensor_rows=0,saved_rows=0,weak_rows=0,
                    maximum_Tensor_byte_offset=0,maximum_Saved_byte_offset=0,
                    maximum_Tensor_or_Saved_byte_offset=0,Weak_used_as_Saved=False)
    need(all(k in tables for k in ("1","4","5")),"complete original role tables")
    counts={"1":0,"5":0};maximum={"1":0,"5":0}
    for kind,index in (("1",4),("5",5)):
        for row in tables[kind]:
            need(isinstance(row,(list,tuple)) and len(row)>index,"complete original table row")
            if row[1]:
                offset=row[index]
                need(type(offset)is int and 0<=offset<=LIMIT,
                     "actual "+("Tensor"if kind=="1"else"Saved")+" byte-offset source domain")
                counts[kind]+=1;maximum[kind]=max(maximum[kind],offset)
    weak=sum(1 for row in tables["4"] if row[1])
    return dict(empty_owner=False,tensor_rows=counts["1"],saved_rows=counts["5"],weak_rows=weak,
                maximum_Tensor_byte_offset=maximum["1"],maximum_Saved_byte_offset=maximum["5"],
                maximum_Tensor_or_Saved_byte_offset=max(maximum.values()),Weak_used_as_Saved=False)

def selfcheck():
    """Field-confusion controls only, not an actual native or full Owner test."""
    def sample(tensor=0,saved=0,saved_version=0,weak_payload=0,saved_live=1):
        return dict(pointer=1,length=1,tables={
            "1":[[1,1,0,0,tensor,0,0,0]],
            "4":[[1,1,0,0,weak_payload,0,0,0]],
            "5":[[1,saved_live,0,0,saved_version,saved,0,0]]})
    passed=[]
    for name,value in [
        ("Saved_word4_is_version_not_offset",sample(saved=7,saved_version=1<<63)),
        ("Weak_word4_is_not_a_Saved_offset",sample(weak_payload=1<<63)),
        ("inclusive_original_offset_limit",sample(tensor=LIMIT,saved=LIMIT)),
        ("inactive_Saved_row_is_not_live",sample(saved=LIMIT+1,saved_live=0)),
        ("original_empty_Owner",dict(pointer=0,length=0,tables={}))]:
        verify_offsets(value);passed.append(name)
    for name,value in [("reject_true_Saved_word5_over_limit",sample(saved=LIMIT+1)),
                       ("reject_true_Tensor_word4_over_limit",sample(tensor=LIMIT+1))]:
        try:verify_offsets(value)
        except ValueError:passed.append(name)
        else:raise AssertionError(name)
    return dict(status="PASS_ADDITIONAL_FIELD_SELECTION_CONTROLS",controls=passed,
                native_executed=False,complete_Owner_test_claimed=False)
