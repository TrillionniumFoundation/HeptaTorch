"""Replay the unchanged original source transforms and full small-sum verifier."""
import json
import types

def replay(read,M,base,clients,expected,expected_clients):
    def mod(name):
        raw=read("originals/"+name)
        m=types.ModuleType(name.replace(".","_"))
        m.__file__=name
        exec(compile(raw,name,"exec"),m.__dict__)
        return m
    FT=mod("FILL_TRANSFORM.py")
    ST=mod("SMALL_SUM_TRANSFORM.py")
    SV=mod("SMALL_SUM_INDEPENDENT_VERIFIER.py")
    spec=json.loads(read("originals/SMALL_SUM_SPEC.json"))
    BI=json.loads(read("originals/SOURCE12_STATIC_INDEX.json"))
    FI=json.loads(read("originals/FILL_STATIC_INDEX.json"))
    recorded=json.loads(read("originals/SMALL_SUM_FILL_BOTH_ORDER_INVERSE.json"))
    RR="tools/current_runtime/source/runtime.hepta"
    MR="tools/current_runtime/source/manifest.json"
    fill=FT.apply(base,M)
    small,sd=ST.transform(M,base,spec)
    final_a,fsd=ST.transform(M,fill,spec)
    final_b=FT.apply(small,M)
    assert final_a==final_b==expected
    assert ST.reverse(small,sd)==base and FT.reverse(fill,base[MR],M)==base
    assert ST.reverse(final_a,fsd)==fill and FT.reverse(final_a,small[MR],M)==small
    pin=lambda b:dict(bytes=len(b),sha256=__import__("hashlib").sha256(b).hexdigest())
    for label,tree in dict(base=base,fill=fill,small_sum=small,combined=final_a).items():
        assert {r:pin(b)for r,b in tree.items()}==recorded["source_stages"][label]
    assert sd==recorded["original_small_sum_forward_inverse"]
    assert fsd==recorded["small_sum_after_fill_forward_inverse"]
    small_proof=SV.verify(M,base,small,spec,BI)
    combined_proof=SV.verify(M,fill,final_a,spec,FI)
    addition=recorded["original_adamw_append"].encode()
    assert len(addition)==934
    for role,old in clients.items():
        new=dict(old)
        new["heptatorch/_tensor.py"]=FT.transform_client(role,new["heptatorch/_tensor.py"])
        if role=="matching":
            new["heptatorch/optim.py"]+=addition
        assert new==expected_clients[role]
        restored=dict(new)
        if role=="matching":
            assert restored["heptatorch/optim.py"].endswith(addition)
            restored["heptatorch/optim.py"]=restored["heptatorch/optim.py"][:-len(addition)]
        restored["heptatorch/_tensor.py"]=FT.inverse_client(role,restored["heptatorch/_tensor.py"])
        assert restored==old
    return dict(original_fill_transform_reexecuted=True,original_small_sum_transform_reexecuted=True,
                original_small_sum_verifier_reexecuted=True,complete_four_source_stages_equal=True,
                both_orders_complete82_equal=True,complete_two_client14_both_orders_equal=True,
                original_fill_verifier_preserved=True,original_fill_verifier_reexecuted=False,
                small_sum_proof=small_proof,combined_proof=combined_proof)
