"""Universal integer certificates for the eight migrated family tails."""
import address_word_derivation as E
from caller_integer_bounds import Certificates,P

def prove():
 d=Certificates();S0,S1,P0,P1,F,I,J=[P.var(n)for n in('old_slots','new_slots','old_pool','new_pool','old_free_count','copy_family','tail_family')];H=E.H
 B=lambda s:128+512*s;D=lambda s:144+552*s
 start=H+128+64*J*S1+64*S0;end=H+128+64*(J+1)*S1;copy_start=H+128+64*I*S1;copy_end=copy_start+64*S0;size=H+D(S1)+P1;maximum=H+144+552*65536+(1<<30)
 base={'S0>=4':(S0-4,'admitted old capacity'),'S0>=0':(S0,'admitted old capacity'),'S1>=S0':(S1-S0,'caller growth premise, absent from migration callee'),'S1>=0':(S1,'admitted new capacity'),'S1<=65536':(65536-S1,'admitted new capacity'),'P0>=16':(P0-16,'admitted old pool'),'P1>=P0':(P1-P0,'caller growth premise, absent from migration callee'),'P1<=2^30':((1<<30)-P1,'admitted new pool'),'F>=0':(F,'legal old free list'),'F<=S0+1':(S0+1-F,'legal old free list'),'I>=0':(I,'active copy-family loop invariant'),'I<=7':(7-I,'actual copy guard I<8, unsigned integer'),'J>=0':(J,'arbitrary tail family'),'J<=7':(7-J,'arbitrary tail family')}
 d.context('admitted',base)
 d.claim('tail is a nonnegative interval','admitted',end-start,[(64,['S1>=S0'])])
 d.claim('all tails start after slot-area boundary','admitted',start-(H+128),[(64,['J>=0','S1>=0']),(64,['S0>=0'])])
 d.claim('all tails end before new free table','admitted',H+B(S1)-end,[(64,['J<=7','S1>=0'])])
 d.claim('prefix copy ends before every tail','admitted',start-H,[(128,[]),(64,['J>=0','S1>=0']),(64,['S0>=0'])])
 d.claim('all header stores end before every tail','admitted',start-(H+56),[(72,[]),(64,['J>=0','S1>=0']),(64,['S0>=0'])])
 d.claim('new free table starts after every tail','admitted',H+B(S1)-end,[(64,['J<=7','S1>=0'])])
 d.claim('new data starts after every tail','admitted',H+D(S1)-end,[(16,[]),(40,['S1>=0']),(64,['J<=7','S1>=0'])])
 d.claim('free-table extent has a data gap of at least96','admitted',D(S1)-(B(S1)+16*(S1+1))-96,[(24,['S1>=S0']),(24,['S0>=4'])])
 d.claim('new free table fits copied old entries','admitted',16*(S1+1)-16*F,[(16,['S1>=S0']),(16,['F<=S0+1'])])
 d.claim('copied old data fits new pool','admitted',P1-P0,[(1,['P1>=P0'])])
 d.claim('copy begins inside new family area','admitted',copy_start-(H+128),[(64,['I>=0','S1>=0'])])
 d.claim('copy ends before new free table','admitted',H+B(S1)-copy_end,[(64,['I<=7','S1>=0']),(64,['S1>=S0'])])
 d.claim('tail end lies inside the new owner','admitted',size-end,[(32,[]),(40,['S1>=0']),(64,['J<=7','S1>=0']),(1,['P1>=P0']),(1,['P0>=16'])])
 d.claim('complete allocation is positive','admitted',size-(H+144+552*4+16),[(552,['S1>=S0']),(552,['S0>=4']),(1,['P1>=P0']),(1,['P0>=16'])])
 d.claim('complete new allocation upper bound','admitted',maximum-size,[(552,['S1<=65536']),(1,['P1<=2^30'])])
 d.claim('all new allocation plus private header fits signed mmap bound','admitted',(1<<63)-1-(size+16),[((1<<63)-1-maximum-16,[]),(552,['S1<=65536']),(1,['P1<=2^30'])])
 d.context('copy_at_or_before_tail',{**base,'I<=J':(J-I,'exhaustive integer order case')})
 d.claim('copy at or before tail ends no later than tail start','copy_at_or_before_tail',start-copy_end,[(64,['I<=J','S1>=0'])])
 d.context('copy_after_tail',{**base,'I>=J+1':(I-J-1,'complementary integer order case')})
 d.claim('copy after tail starts no earlier than tail end','copy_after_tail',copy_start-end,[(64,['I>=J+1','S1>=0'])])
 E.need(maximum==1110057104 and 0<H+144+552*4+16<=maximum<(1<<31),'exact universal whole-owner bounds')
 # These are complete monotone upper bounds for source arithmetic after
 # the named active-loop and growth premises; none is a sampled capacity.
 maxima=dict(slot_product=7*65536,slot_offset=128+64*7*65536,slot_prefix_width=64*65536,slot_family_end=128+64*8*65536,free_start=128+512*65536,free_capacity=16*(65536+1),free_end=144+528*65536,data_base=144+552*65536,pool_copy=1<<30,whole_owner=maximum,allocator_private_end=maximum+16)
 E.need(all(type(n)is int and 0<=n<E.U for n in maxima.values()),'all unsigned intermediate endpoints nonwrapping')
 return dict(schema='heptatorch.migration-zero-tail-integers.v1',status='PASS_UNIVERSAL_ZERO_TAIL_INTEGER_IDENTITIES',**d.output(),intervals=dict(tail_start=start.record(),tail_end=end.record(),copy_start=copy_start.record(),copy_end=copy_end.record(),new_owner_size=size.record()),copy_order_cases=['I<=J','I>=J+1'],copy_order_cases_exhaustive_for_integers=True,same_capacity_tail_length='64*(S1-S0)=0 under S1=S0',all_source_intermediate_maxima=maxima,initial_old_state_legality_proved_here=False,caller_growth_premises_proved_here=False,global_owner_induction_proved=False,source33_admitted=False)
