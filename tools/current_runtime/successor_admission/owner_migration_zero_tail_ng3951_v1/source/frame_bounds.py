"""Exact byte-range and remove-loop certificates for the source-bound release frame."""
import caller_integer_bounds as B
import address_word_derivation as E
P=B.P
def prove():
 d=B.Certificates();S,F,J,I0=[P.var(n)for n in('slots','free_count','index','original_index')];base=128+512*S;data=144+552*S
 capacity={'S>=4':(S-4,'admitted slots'),'S>=0':(S,'admitted slots'),'S<=65536':(65536-S,'admitted slots'),'F<=S+1':(S+1-F,'free-list invariant')}
 d.context('active',{**capacity,'J>=0':(J,'scan invariant'),'J<F':(F-J-1,'actual active source guard')})
 d.claim('active row index at most slots','active',S-J,[(1,['F<=S+1']),(1,['J<F'])])
 d.claim('active free row inside full free table','active',base+16*(S+1)-(base+16*J+16),[(16,['F<=S+1']),(16,['J<F'])])
 d.claim('free writes start after all slot rows','active',(base+16*J)-base,[(16,['J>=0'])])
 d.claim('free writes avoid S P and count words','active',base+16*J-40,[(88,[]),(512,['S>=0']),(16,['J>=0'])])
 d.claim('free metadata ends before pool','active',data-(base+16*(S+1))-96,[(24,['S>=4'])])
 d.context('insertion',{**capacity,'F<=S':(S-F,'actual F<S+1 insertion entry guard'),'J>=0':(J,'cutpoint invariant'),'J<=F':(F-J,'cutpoint invariant'),'J>0':(J-1,'actual backward-step guard when used')})
 d.claim('inserted or shifted row at most slots','insertion',S-J,[(1,['F<=S']),(1,['J<=F'])])
 d.claim('backward index remains nonnegative','insertion',J-1,[(1,['J>0'])])
 d.claim('backward index still at most count','insertion',F-(J-1),[(1,['J<=F']),(1,[])])
 d.claim('inserted count fits table','insertion',S+1-(F+1),[(1,['F<=S'])])
 d.context('remove',{**capacity,'I0>=0':(I0,'valid remove input'),'I0<F':(F-I0-1,'valid remove input'),'J>=I0':(J-I0,'remove-loop invariant'),'J<F':(F-J-1,'remove-loop invariant')})
 d.claim('remove write after original suffix start','remove',(base+16*J)-(base+16*I0),[(16,['J>=I0'])])
 d.claim('remove whole row ends before old count','remove',base+16*F-(base+16*J+16),[(16,['J<F'])])
 d.claim('remove zero row at least original index','remove',(F-1)-I0,[(1,['I0<F'])])
 d.claim('remove suffix length cannot underflow','remove',F-I0,[(1,['I0<F']),(1,[])])
 d.claim('remove count decrement nonnegative','remove',F-1,[(1,['I0<F']),(1,['I0>=0'])])
 d.claim('remove count decrement within capacity','remove',S+1-(F-1),[(1,['F<=S+1']),(1,[])])
 d.claim('remove suffix ends before data','remove',data-(base+16*F)-96,[(16,['F<=S+1']),(24,['S>=4'])])
 E.need(E.H+32==E.H+24+8 and E.H+40<=E.H+128,'count interval avoids S P and all slots')
 return dict(status='PASS_UNIVERSAL_RELEASE_FRAME_AND_REMOVE_BOUNDS',**d.output(),all_bounds_use_same_owner_S=True,initial_legal_state_remains_a_premise=True)
