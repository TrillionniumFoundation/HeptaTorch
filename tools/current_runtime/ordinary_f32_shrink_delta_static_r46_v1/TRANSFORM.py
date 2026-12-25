import hashlib
NAME = "capacity_f32_elu_celu_gelu_forward_r46_v1"
BEFORE_SHA256 = "e2846c22caef59e19200fce046d0d1ff9dcdb0e1ead9e0711f2c025ca87b9d35"
PAIRS = [["  branch element_shrink_selected cap_shrink_math(element_s,element_x,element_raw,element_y,element_req,element_count,element_p,element_strides,element_alpha,element_inverse,element_i,element_kind,element_word) cap_normal_math(element_s,element_x,element_raw,element_y,element_req,element_count,element_p,element_strides,element_alpha,element_inverse,element_i,element_kind,element_word)","  branch element_shrink_selected cap_shrink_math(element_s,element_x,element_raw,element_y,element_req,element_count,element_p,element_strides,element_alpha,element_inverse,element_i,element_kind,element_word,element_shrink_delta) cap_normal_math(element_s,element_x,element_raw,element_y,element_req,element_count,element_p,element_strides,element_alpha,element_inverse,element_i,element_kind,element_word)"],["block cap_shrink_math(shr_element_s:mutbuf,shr_element_x:u64,shr_element_raw:u64,shr_element_y:u64,shr_element_req:u64,shr_element_count:u64,shr_element_p:u64,shr_element_strides:u64,shr_element_alpha:u64,shr_element_inverse:u64,shr_element_i:u64,shr_element_kind:u64,shr_word:u64)","block cap_shrink_math(shr_element_s:mutbuf,shr_element_x:u64,shr_element_raw:u64,shr_element_y:u64,shr_element_req:u64,shr_element_count:u64,shr_element_p:u64,shr_element_strides:u64,shr_element_alpha:u64,shr_element_inverse:u64,shr_element_i:u64,shr_element_kind:u64,shr_word:u64,shr_original_kind:u64)"],["  shr_graph_base:u64 = const() {\"value\":67}\n  shr_original_kind:u64 = int.sub.wrap(shr_element_kind,shr_graph_base)\n",""]]
def transform(before):
    assert isinstance(before, str)
    assert hashlib.sha256(before.encode()).hexdigest() == BEFORE_SHA256
    after = before
    edits = []
    for old, new in PAIRS:
        assert old != new and after.count(old) == 1
        start = after.index(old)
        edits.append({"start": start, "whole_before": old, "whole_after": new})
        after = after[:start] + new + after[start+len(old):]
    back = after
    for e in reversed(edits):
        i=e["start"];new=e["whole_after"];old=e["whole_before"]
        assert back[i:i+len(new)] == new
        back = back[:i] + old + back[i+len(new):]
    assert back == before
    return after, edits
