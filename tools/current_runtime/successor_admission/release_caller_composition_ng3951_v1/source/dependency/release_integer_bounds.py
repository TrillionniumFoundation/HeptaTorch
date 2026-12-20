"""Exact affine derivations for the admitted release loop invariants.

Each inequality is verified as a nonnegative integer combination of named
hypotheses. Equalities may be used with signed integer coefficients. These
are universal integer identities, not sampled capacity/offset cases.
"""
import json

def add(*items):
    result={}
    for item in items:
        for key,value in item.items():result[key]=result.get(key,0)+value
    return {k:v for k,v in result.items()if v}
def scale(n,p):return {k:n*v for k,v in p.items()if n*v}
def v(name):return {name:1}
def c(n):return {'1':n}if n else {}
def sub(a,b):return add(a,scale(-1,b))

class Derivations:
    def __init__(self):self.rows=[]
    def claim(self,name,target,nonnegative,weights,zero=None,zero_weights=None):
        zero=zero or {};zero_weights=zero_weights or {}
        assert set(weights)<=set(nonnegative)and set(zero_weights)<=set(zero)
        assert all(type(x)is int and x>=0 for x in weights.values())
        assert all(type(x)is int for x in zero_weights.values())
        obtained=add(*[scale(a,nonnegative[n])for n,a in weights.items()],
                     *[scale(a,zero[n])for n,a in zero_weights.items()])
        assert obtained==target,(name,obtained,target)
        self.rows.append(dict(name=name,target_nonnegative=target,
            hypotheses_nonnegative=nonnegative,nonnegative_integer_weights=weights,
            hypotheses_zero=zero,signed_integer_equality_weights=zero_weights,
            checked_affine_identity=True))

def prove():
    d=Derivations();S,J,F,P,Q,N,E,L,A,K=(v(x)for x in ('S','J','F','P','Q','N','E','L','A','K'))
    one={'one':c(1)}
    slots={'S_min':sub(S,c(4)),'S_max':sub(c(65536),S),'J_min':J,'J_upper':sub(S,J),**one}
    B=add(c(128),scale(512,S));D=add(c(144),scale(552,S))
    start=add(B,scale(16,J));end=add(start,c(16))
    d.claim('free_row_starts_at_least_2152_bytes_after_S_word',sub(sub(start,c(24)),c(2152)),slots,{'S_min':512,'J_min':16})
    d.claim('free_row_starts_at_least_2136_bytes_after_count_word',sub(sub(start,c(40)),c(2136)),slots,{'S_min':512,'J_min':16})
    d.claim('whole_free_row_ends_at_least_96_bytes_before_data',sub(sub(D,end),c(96)),slots,{'J_upper':16,'S_min':24})
    d.claim('whole_physical_free_row_end_at_most_34742416',sub(c(34742416),add(c(139264),end)),slots,{'S_max':528,'J_upper':16})
    d.claim('data_base_after_count_word_by_at_least_2312',sub(sub(D,c(40)),c(2312)),slots,{'S_min':552})

    index={'count_capacity':sub(add(S,c(1)),F),'index_present':sub(sub(F,J),c(1)),**slots}
    d.claim('present_free_index_is_at_most_S',sub(S,J),index,{'count_capacity':1,'index_present':1})
    d.claim('next_index_is_at_most_65537',sub(c(65537),add(J,c(1))),slots,{'S_max':1,'J_upper':1})
    suffix_end=add(B,scale(16,F))
    d.claim('remove_suffix_ends_before_data_by_at_least_96',sub(sub(D,suffix_end),c(96)),index,{'count_capacity':16,'S_min':24})

    # False range-error guard first gives Q<=P, making P-Q the ordinary
    # integer difference. Its second false atom then gives N<=P-Q.
    request={'Q_nonnegative':Q,'N_nonnegative':N,'Q_within_pool':sub(P,Q),
             'release_end_within_pool':sub(sub(P,Q),N),'pool_bound':sub(c(1<<30),P),**one}
    d.claim('positive_release_end_has_no_u64_wrap',sub(c((1<<64)-1),add(Q,N)),request,
            {'one':(1<<64)-1-(1<<30),'pool_bound':1,'release_end_within_pool':1})
    d.claim('release_length_at_most_pool',sub(P,N),request,{'Q_nonnegative':1,'release_end_within_pool':1})
    d.claim('release_length_at_most_2_pow_30',sub(c(1<<30),N),request,
            {'pool_bound':1,'Q_nonnegative':1,'release_end_within_pool':1})

    # L is the existing extent length; E is its starting offset.
    # For the two-sided merge, A is the next offset and K its length.
    left={'old_start_nonnegative':E,'released_end':sub(sub(P,Q),N),**one}
    left_eq={'left_contiguous':sub(sub(Q,E),L)}
    d.claim('left_merged_end_within_pool',sub(P,add(E,L,N)),left,
            {'released_end':1},left_eq,{'left_contiguous':1})
    d.claim('left_merged_length_within_pool',sub(P,add(L,N)),left,
            {'old_start_nonnegative':1,'released_end':1},left_eq,{'left_contiguous':1})
    right={'old_end':sub(P,add(E,L)),**one};right_eq={'right_contiguous':sub(E,add(Q,N))}
    d.claim('right_merged_end_within_pool',sub(P,add(Q,N,L)),right,{'old_end':1},right_eq,{'right_contiguous':1})
    both={'next_end':sub(P,add(A,K)),'old_start_nonnegative':E,**one}
    both_eq={**left_eq,'next_contiguous':sub(A,add(Q,N))}
    d.claim('two_sided_merged_end_within_pool',sub(P,add(E,L,N,K)),both,{'next_end':1},both_eq,{'left_contiguous':1,'next_contiguous':1})
    d.claim('two_sided_merged_length_within_pool',sub(P,add(L,N,K)),both,
            {'next_end':1,'old_start_nonnegative':1},both_eq,{'left_contiguous':1,'next_contiguous':1})

    # Loop progress follows the exact source cutpoint transitions.
    scan={'active':sub(sub(F,J),c(1)),**one}
    oldrank=sub(F,J);newrank=sub(F,add(J,c(1)))
    d.claim('scan_next_rank_nonnegative',newrank,scan,{'active':1})
    d.claim('scan_rank_decreases_by_one',sub(sub(oldrank,newrank),c(1)),one,{})
    insert={'positive_index':sub(J,c(1)),**one}
    oldrank=add(scale(2,J),c(1));shifted=add(scale(2,sub(J,c(1))),c(1));stopped=scale(2,J)
    d.claim('insertion_shifted_rank_positive',sub(shifted,c(1)),insert,{'positive_index':2})
    d.claim('insertion_shift_rank_decreases_by_two',sub(sub(oldrank,shifted),c(2)),one,{})
    d.claim('insertion_stop_rank_decreases_by_one',sub(sub(oldrank,stopped),c(1)),one,{})
    coalesce={'two_rows':sub(sub(F,J),c(2)),**one}
    oldrank=sub(F,J);merged=sub(sub(F,c(1)),J);advanced=sub(F,add(J,c(1)))
    d.claim('coalescing_merge_rank_stays_positive',sub(merged,c(1)),coalesce,{'two_rows':1})
    d.claim('coalescing_advance_rank_stays_positive',sub(advanced,c(1)),coalesce,{'two_rows':1})
    d.claim('coalescing_merge_rank_decreases_by_one',sub(sub(oldrank,merged),c(1)),one,{})
    d.claim('coalescing_advance_rank_decreases_by_one',sub(sub(oldrank,advanced),c(1)),one,{})

    # Check the unsigned base-16 decomposition coefficient by coefficient.
    coefficients=[((1<<i) if i<4 else 16*(1<<(i-4)))-(1<<i) for i in range(64)]
    assert coefficients==[0]*64
    return dict(schema='heptatorch.extent-release.integer-derivations.v1',
        status='PASS_UNIVERSAL_CONDITIONAL_INTEGER_IDENTITIES',derivations=d.rows,
        exact_integer_linear_combination_count=len(d.rows),
        low_four_bit_decomposition=dict(bits=64,all_coefficient_differences_zero=True,
            identity='x = 16 * (x >> 4) + (x & 15)',
            consequence='aligned nonzero unsigned lengths are at least 16'),
        implicit_hypotheses_promoted=False,sampled_capacities_used_as_proof=False,
        remaining_list_induction_reasoning='See the complete proof document and typed source transition report.',
        native_executed=False,source33_admitted=False,whole_original35_qualified=False)

if __name__=='__main__':print(json.dumps(prove(),sort_keys=True,indent=2))
