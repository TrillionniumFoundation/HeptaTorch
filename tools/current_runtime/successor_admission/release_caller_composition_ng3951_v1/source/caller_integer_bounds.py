"""Universal caller range identities with named, unpromoted legal-state premises."""
import allocator_integer_induction as I
import address_word_derivation as E
import allocator_loop_derivation as L
P=I.P

class Certificates:
 def __init__(self):self.contexts={};self.rows=[]
 def context(self,name,items):self.contexts[name]=items
 def claim(self,name,context,target,terms):
  obtained=P.const(0)
  for weight,factors in terms:
   E.need(type(weight)is int and weight>=0,'nonnegative certificate coefficient');term=P.const(weight)
   for factor in factors:E.need(factor in self.contexts[context],'declared inequality only');term*=self.contexts[context][factor][0]
   obtained+=term
  E.need(obtained==I.poly(target),'exact universal integer identity: '+name)
  self.rows.append(dict(name=name,context=context,target_ge_zero=I.poly(target).record(),terms=[dict(coefficient=w,factors=fs)for w,fs in terms],identity_checked=True))
 def output(self):return dict(contexts={c:{n:dict(polynomial_ge_zero=p.record(),origin=o)for n,(p,o)in rows.items()}for c,rows in self.contexts.items()},certificates=self.rows)

def prove():
 d=Certificates();S,S0,S1,P0,P1,F,J,K,X,Q,N,R,A,Z,OWN=[P.var(n)for n in('slots','old_slots','new_slots','old_pool','new_pool','old_free_count','family_index','family','slot_index','storage_offset','new_raw','old_raw','new_aligned','old_allocated','owners')]
 B=lambda s:128+512*s;D=lambda s:144+552*s
 base={'S>=4':(S-4,'admitted current capacity'),'S<=65536':(65536-S,'admitted current capacity'),'S>=0':(S,'admitted current capacity')}
 d.context('slot',{**base,'K>=1':(K-1,'successful typed slot lookup'),'K<=8':(8-K,'successful typed slot lookup'),'I>=1':(X-1,'successful typed slot lookup'),'I<=S':(S-X,'successful typed slot lookup')})
 row=128+64*((K-1)*S+X-1)
 d.claim('slot starts beyond header','slot',row-128,[(64,['K>=1','S>=0']),(64,['I>=1'])])
 d.claim('whole row ends before free table','slot',B(S)-(row+64),[(64,['K<=8','S>=0']),(64,['I<=S'])])
 d.claim('whole row avoids capacity words','slot',row-32,[(96,[]),(64,['K>=1','S>=0']),(64,['I>=1'])])
 d.claim('whole row lies before data with gap176','slot',D(S)-(row+64)-176,[(40,['S>=4']),(64,['K<=8','S>=0']),(64,['I<=S'])])
 fields=[]
 for name,offset,length in [('generation',0,8),('live',8,8),('storage_offset',16,8),('raw',24,8),('allocated',32,8),('refs',40,8),('owners',48,8),('dead',56,8),('drop_clear',8,56)]:
  E.need(0<=offset and offset+length<=64,'full metadata field inside selected row');fields.append(dict(name=name,offset=offset,length=length,contained_in_row=True))
 E.need(0+8<=8 and 8+56==64,'drop leaves exactly complete generation word')

 common={'S0>=4':(S0-4,'admitted old slots'),'S1>=4':(S1-4,'admitted new slots'),'S1>=0':(S1,'admitted new slots'),'S1<=65536':(65536-S1,'admitted new slots'),'S1>=S0':(S1-S0,'caller growth premise, not a migration guard'),'P0>=16':(P0-16,'admitted old pool'),'P1<=2^30':((1<<30)-P1,'admitted new pool'),'P1>=P0':(P1-P0,'caller growth premise, not a migration guard'),'F>=0':(F,'legal old free count'),'F<=S0+1':(S0+1-F,'legal old free count')}
 d.context('migration',{**common,'J>=0':(J,'family cutpoint invariant'),'J<=7':(7-J,'source active guard J<8, integer domain')})
 start=128+64*J*S1;copied_end=start+64*S0;next_start=128+64*(J+1)*S1
 d.claim('copied family prefix starts at slot area','migration',start-128,[(64,['J>=0','S1>=0'])])
 d.claim('copied old rows leave nonnegative added tail','migration',next_start-copied_end,[(64,['S1>=S0'])])
 d.claim('whole new family before free table','migration',B(S1)-next_start,[(64,['J<=7','S1>=0'])])
 d.claim('old family fits current table','migration',B(S1)-copied_end,[(64,['J<=7','S1>=0']),(64,['S1>=S0'])])
 d.claim('copied free entries fit new free table','migration',16*(S1+1)-16*F,[(16,['S1>=S0']),(16,['F<=S0+1'])])
 d.claim('new free table ends before data by96','migration',D(S1)-(B(S1)+16*(S1+1))-96,[(24,['S1>=4'])])
 d.claim('data copy stays inside new pool','migration',P1-P0,[(1,['P1>=P0'])])
 d.claim('suffix endpoint is exact new pool endpoint','migration',P0+(P1-P0)-P1,[])
 d.claim('positive suffix starts after old pool','migration',P0-16,[(1,['P0>=16'])])
 d.claim('pool endpoint has no u64 wrap','migration',E.MAX-P1,[(E.MAX-(1<<30),[]),(1,['P1<=2^30'])])
 # Finite residue classes represent all unsigned integers via symbolic quotient.
 q=P.var('quotient');residues=[]
 for r in range(16):
  n=16*q+r;carry,low=divmod(r+15,16);aligned=16*(q+carry);E.need(n+15==aligned+low and 0<=low<16,'all integer residue identities');delta=16*carry-r;E.need(0<=delta<=15,'alignment ceiling difference');qmax=(1<<26)if r==0 else(1<<26)-1;E.need(16*(qmax+carry)==1<<30,'rounded universal upper bound');residues.append(dict(residue=r,request=n.record(),aligned=aligned.record(),quotient_max=qmax,added_bytes=delta,discarded_low_bits=low))
 E.need((1<<30)+15<E.U,'no alignment add wrap under raw upper bound')
 d.context('trim',{'Q>=0':(Q,'legal storage interval'),'A>=0':(A,'nonwrapping alignment derivation'),'N>=0':(N,'unsigned requested length'),'N<=R':(R-N,'actual raw-size guard'),'R<=Z':(Z-R,'legal old allocated storage'),'A<=Z':(Z-A,'actual aligned-size guard'),'Q+Z<=P':(P0-Q-Z,'legal old exclusive interval'),'P<=2^30':((1<<30)-P0,'admitted old pool')})
 d.claim('new raw fits legal allocation','trim',Z-N,[(1,['N<=R']),(1,['R<=Z'])])
 d.claim('new raw fits alignment upper bound','trim',(1<<30)-N,[(1,['P<=2^30']),(1,['Q+Z<=P']),(1,['Q>=0']),(1,['N<=R']),(1,['R<=Z'])])
 d.claim('trim prefix endpoint stays in pool','trim',P0-(Q+A),[(1,['Q+Z<=P']),(1,['A<=Z'])])
 d.claim('trim tail length has no underflow','trim',Z-A,[(1,['A<=Z'])])
 d.claim('trim tail endpoint is old endpoint','trim',(Q+A)+(Z-A)-(Q+Z),[])
 d.claim('trim release offset has no u64 wrap','trim',E.MAX-(Q+A),[(E.MAX-(1<<30),[]),(1,['P<=2^30']),(1,['Q+Z<=P']),(1,['A<=Z'])])
 d.claim('trim old endpoint has no u64 wrap','trim',E.MAX-(Q+Z),[(E.MAX-(1<<30),[]),(1,['P<=2^30']),(1,['Q+Z<=P'])])
 d.context('owners',{'owners>=2':(OWN-2,'live guard owners>=1, release frame, and post owners!=1'),'owners<=MAX':(E.MAX-OWN,'unsigned owner word')})
 d.claim('retained owners decrement stays positive','owners',(OWN-1)-1,[(1,['owners>=2'])])
 d.claim('retained owners decrement cannot wrap','owners',E.MAX-(OWN-1),[(1,['owners<=MAX']),(1,[])])
 d.context('storage',{'Q>=0':(Q,'legal storage interval'),'Z>=0':(Z,'legal allocated extent'),'Q+Z<=P':(P0-Q-Z,'legal old exclusive interval'),'P<=2^30':((1<<30)-P0,'admitted pool')})
 d.claim('whole storage release stays within pool','storage',P0-(Q+Z),[(1,['Q+Z<=P'])])
 d.claim('whole storage endpoint never wraps','storage',E.MAX-(Q+Z),[(E.MAX-(1<<30),[]),(1,['P<=2^30']),(1,['Q+Z<=P'])])
 d.claim('whole storage length at most pool','storage',P0-Z,[(1,['Q>=0']),(1,['Q+Z<=P'])])
 # Exact endpoint checks of every multiplication/addition under the named domains.
 maxima=dict(slots_times512=512*65536,family_index_times_slots=7*65536,family_prefix_offset=128+64*7*65536,family_end=128+64*8*65536,free_capacity_bytes=16*(65536+1),free_end=128+512*65536+16*(65536+1),data_base=144+552*65536,whole_owner=E.H+144+552*65536+(1<<30))
 E.need(maxima['whole_owner']==1110057104 and all(0<=v<E.U for v in maxima.values()),'all admitted source intermediate bounds')
 return dict(status='PASS_UNIVERSAL_CALLER_INTEGER_IDENTITIES_WITH_EXPLICIT_PREMISES',**d.output(),slot_fields=fields,alignment_all_residue_classes=residues,u64_intermediate_upper_bounds=maxima,source_growth_guards_exist=False,legal_state_and_owned_interval_hypotheses_proved_here=False,source33_admitted=False)
