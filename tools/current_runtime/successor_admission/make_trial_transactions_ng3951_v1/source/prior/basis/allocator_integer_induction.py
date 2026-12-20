"""Exact arbitrary-integer certificates for complete source-derived transitions.

Inequalities are identities with nonnegative products of declared premises;
no sampled owner population or increased GuardVM bound is used.
"""
import dataclasses
import address_word_derivation as E
import allocator_loop_derivation as L

@dataclasses.dataclass(frozen=True)
class P:
    coefficients: tuple
    @staticmethod
    def make(terms):
        return P(tuple(sorted((tuple(sorted(m)),a) for m,a in terms.items() if a)))
    @staticmethod
    def var(name): return P.make({(name,):1})
    @staticmethod
    def const(n): return P.make({():n})
    def __add__(self,other):
        result=dict(self.coefficients)
        for m,a in poly(other).coefficients: result[m]=result.get(m,0)+a
        return P.make(result)
    __radd__=__add__
    def __neg__(self): return P.make({m:-a for m,a in self.coefficients})
    def __sub__(self,other): return self+-poly(other)
    def __rsub__(self,other): return poly(other)+-self
    def __mul__(self,other):
        result={}
        for left,a in self.coefficients:
            for right,b in poly(other).coefficients:
                m=tuple(sorted(left+right));result[m]=result.get(m,0)+a*b
        return P.make(result)
    __rmul__=__mul__
    def record(self): return [{"monomial":list(m),"coefficient":a}for m,a in self.coefficients]
    def word(self):
        result=E.constant(0)
        for monomial,coefficient in self.coefficients:
            item=E.constant(coefficient%E.U)
            for variable in monomial: item=E.multiply(item,E.variable(variable))
            result=E.add(result,item)
        return result

def poly(value): return value if isinstance(value,P) else P.const(value)

def prove(source_api):
    S,R,F,I,K,Q,Z,A,G,INC,HINT=[P.var(n)for n in
        ("slots","pool","free_count","index","family","free_offset","free_length",
         "aligned_request","generation","positive_increment","pool_hint")]
    B=128+512*S;D=144+552*S;row=128+64*((K-1)*S+I-1);free=B+16*I
    contexts={
        "slot_selected":{
            "S>=4":(S-4,"admitted capacity"),"S<=65536":(65536-S,"admitted capacity"),
            "S>=0":(S,"admitted capacity"),"1<=K":(K-1,"caller family domain"),
            "K<=8":(8-K,"caller family domain"),"1<=I":(I-1,"slot-loop invariant"),
            "I<=S":(S-I,"source selected-path guard"),"0<=G":(G,"unsigned source read"),
            "G<2^32-1":((1<<32)-2-G,"source strict generation guard")},
        "free_active":{
            "S>=4":(S-4,"admitted capacity"),"S>=0":(S,"admitted capacity"),
            "S<=65536":(65536-S,"admitted capacity"),
            "F<=S+1":(S+1-F,"legal state / actual header count guard"),
            "0<=I":(I,"extent-loop invariant"),"I<F":(F-I-1,"source active-row guard")},
        "remove_exit":{
            "S>=4":(S-4,"admitted capacity"),"S>=0":(S,"admitted capacity"),
            "1<=F":(F-1,"remove call precondition I0<F"),
            "F<=S+1":(S+1-F,"legal prior state"),
            "I<=F-1":(F-1-I,"remove-loop invariant"),"I+1>=F":(I+1-F,"source exit guard")},
        "selected_extent":{
            "0<=Q":(Q,"legal free offset"),"16<=A":(A-16,"nonzero aligned request"),
            "A<=Z":(Z-A,"source fit guard"),"Q+Z<=P":(R-Q-Z,"legal whole free interval"),
            "P<=2^30":((1<<30)-R,"admitted capacity")},
        "partial_extent":{
            "0<=Q":(Q,"legal free offset"),"16<=A":(A-16,"nonzero aligned request"),
            "A<Z":(Z-A-1,"source fit and unequal-length guards"),
            "Q+Z<=P":(R-Q-Z,"legal whole free interval"),"P<=2^30":((1<<30)-R,"admitted capacity")},
        "growth_loop_exit":{
            "1<=increment":(INC-1,"complete growth positive-return proof"),
            "hint>=P+increment":(HINT-R-INC,"source loop exit guard"),
            "P+increment<=2^30":((1<<30)-R-INC,"source increment-limit guard")}}
    certificates=[]
    def cert(name,context,target,terms):
        reconstructed=P.const(0)
        for coefficient,factors in terms:
            E.need(type(coefficient)is int and coefficient>=0,"nonnegative certificate coefficient")
            product=P.const(coefficient)
            for factor in factors:
                E.need(factor in contexts[context],"only declared premises")
                product*=contexts[context][factor][0]
            reconstructed+=product
        E.need(reconstructed==poly(target),"exact nonnegative identity: "+name)
        certificates.append({"name":name,"context":context,"target_ge_zero":poly(target).record(),
            "sum_of_nonnegative_products":[{"coefficient":a,"factors":list(fs)}for a,fs in terms],
            "exact_polynomial_identity":True})
    cert("slot row begins at least 128","slot_selected",row-128,
         [(64,["1<=K","S>=0"]),(64,["1<=I"])])
    cert("complete slot row ends before free table","slot_selected",B-(row+64),
         [(64,["K<=8","S>=0"]),(64,["I<=S"])])
    cert("slot writes avoid complete S word","slot_selected",row-24,
         [(104,[]),(64,["1<=K","S>=0"]),(64,["1<=I"])])
    cert("slot-data gap at least 176 bytes","slot_selected",D-(row+64)-176,
         [(64,["K<=8","S>=0"]),(64,["I<=S"]),(40,["S>=4"])])
    cert("slot ordinal pre-subtract at least one","slot_selected",(K-1)*S+I-1,
         [(1,["1<=K","S>=0"]),(1,["1<=I"])])
    cert("slot ordinal at most 8*S-1","slot_selected",8*S-((K-1)*S+I),
         [(1,["K<=8","S>=0"]),(1,["I<=S"])])
    cert("generation increment positive","slot_selected",G,[(1,["0<=G"])])
    cert("generation increment fits 32 bits","slot_selected",((1<<32)-1)-(G+1),[(1,["G<2^32-1"])])
    cert("slot index increment at most S+1","slot_selected",S+1-(I+1),[(1,["I<=S"])])
    cert("free table begins at least 2176","free_active",B-2176,[(512,["S>=4"])])
    cert("complete active row ends by count","free_active",B+16*F-(free+16),[(16,["I<F"])])
    cert("all free metadata ends by 528*S+144","free_active",528*S+144-(free+16),
         [(16,["F<=S+1"]),(16,["I<F"])])
    cert("free metadata-data gap at least 96 bytes","free_active",D-(free+16)-96,
         [(24,["S>=4"]),(16,["F<=S+1"]),(16,["I<F"])])
    cert("free metadata avoids S bytes","free_active",free-24,
         [(104,[]),(512,["S>=0"]),(16,["0<=I"])])
    cert("search backedge stays within count","free_active",F-(I+1),[(1,["I<F"])])
    cert("remove final index has no underflow","remove_exit",F-1,[(1,["1<=F"])])
    cert("terminal cursor equals last, lower half","remove_exit",I-(F-1),[(1,["I+1>=F"])])
    cert("terminal cursor equals last, upper half","remove_exit",F-1-I,[(1,["I<=F-1"])])
    cert("last-row clear lies below data","remove_exit",D-(B+16*F)-96,
         [(24,["S>=4"]),(16,["F<=S+1"])])
    cert("allocation prefix remains in pool","selected_extent",R-(Q+A),[(1,["Q+Z<=P"]),(1,["A<=Z"])])
    cert("selected offset-plus-one stays below 2^30","selected_extent",(1<<30)-(Q+1),
         [(1,["P<=2^30"]),(1,["Q+Z<=P"]),(1,["A<=Z"]),(1,["16<=A"]),(15,[])])
    cert("allocated endpoint has no u64 wrap","selected_extent",(1<<30)-(Q+A),
         [(1,["P<=2^30"]),(1,["Q+Z<=P"]),(1,["A<=Z"])])
    cert("partial residual length positive","partial_extent",Z-A-1,[(1,["A<Z"])])
    cert("partial residual endpoint unchanged","partial_extent",(Q+A)+(Z-A)-(Q+Z),[])
    cert("positive growth forbids no-room success","growth_loop_exit",HINT-R-1,
         [(1,["hint>=P+increment"]),(1,["1<=increment"])])
    return finish(source_api,contexts,certificates,B,D,row,free)

def finish(source_api,contexts,certificates,B,D,row,free):
    sy=source_api.base_symbols();links=[]
    for name,expression,derived in [
        ("free table",B,source_api.free_base(sy["S"])),
        ("data start",D,source_api.data_base(sy["S"])),
        ("slot row",row,source_api.slot_row(sy["S"],sy["K"],sy["I"])),
        ("free row",free,source_api.free_row(sy["S"],sy["I"]))]:
        E.need(L.same(expression.word(),derived),"actual source/integer equation link "+name)
        links.append({"name":name,"integer_polynomial":expression.record(),
                      "source_word_expression":L.normal(derived.term),"same_modulo_2_64":True})
    residues=[];quotient=P.var("quotient")
    for residue in range(16):
        n=16*quotient+residue;carry,low=divmod(residue+15,16);rounded=16*(quotient+carry)
        E.need(n+15==rounded+low and 0<=low<16,"complete Euclidean residue identity")
        qmax=(1<<26) if residue==0 else (1<<26)-1
        E.need(16*(qmax+carry)==1<<30,"universal rounded upper bound")
        residues.append({"request":n.record(),"residue":residue,"quotient_max":qmax,
                         "aligned":rounded.record(),"discarded_low_bits":low,"identity_checked":True})
    E.need((1<<30)+15<E.U and (1<<30)%16==0,"alignment addition no wrap")
    maximum=E.H+552*65536+144+(1<<30)
    E.need(maximum==1110057104 and maximum<1<<31,"complete physical owner bound")
    E.need(((1<<32)-1)<<32<E.U and 8<<24<1<<32 and 65536<1<<24,"disjoint handle fields/checked shifts")
    return {"status":"EXACT_INTEGER_IDENTITIES_WITH_EXPLICIT_PREMISES",
        "contexts":{name:{p:{"polynomial_ge_zero":expr.record(),"source_of_premise":origin}
                    for p,(expr,origin)in entries.items()}for name,entries in contexts.items()},
        "certificates":certificates,"word_integer_correspondence":links,
        "alignment_all_16_residue_classes":residues,
        "alignment_coverage":"Every N<=2^30 uniquely equals 16*q+r, 0<=r<16. Symbolic quotient identities, not owner samples.",
        "handle_fields":{"generation_bits":[32,63],"family_bits":[24,27],"index_bits":[0,16],
                         "pairwise_disjoint":True,"generation_nonzero":True},
        "physical_owner_upper_bound":maximum,"count_word_relative":[32,40],"S_word_relative":[16,24],
        "count_S_disjoint":True,"induction":INDUCTION}

INDUCTION={
    "method":"Exact whole-source transition matching plus the integer certificates above; the following arbitrary-list/set induction is explicit and reviewable.",
    "exclusive_owner":"One valid current mutable owner is used throughout each call; no external concurrent write changes S, the count or list between reads.",
    "extent_search":{
        "initial":"I=0; 0<=I<=F. For N=0 the complete source returns 1 without any reads or writes.",
        "invariant":"For N>0, A=16*ceil(N/16); every earlier free length is <A and owner bytes are unchanged before selection.",
        "backedge":"I<F and current length<A; I'=I+1<=F with no writes; natural variant F-I decreases by one.",
        "exhaustion":"I>=F plus I<=F implies I=F; returns zero without mutation.",
        "selection":"The first fitting interval [Q,Q+Z), A<=Z, yields Q+1. Exact fit removes that entry. Partial fit replaces it by [Q+A,Q+Z)."},
    "extent_remove":{
        "precondition":"0<=I0<F<=S+1.",
        "invariant":"I0<=J<=F-1. Entries t<I0 equal old[t]; I0<=t<J equal old[t+1]; J<=t<F equal old[t]. Count and S remain unchanged during copying.",
        "backedge":"J+1<F: copy both words of row J+1 to J. Distinct 16-byte rows do not alias. The second source read is 24 bytes after the first destination and remains the original second word. Advance J; variant F-1-J decreases.",
        "exit":"Exit guard and invariant imply J=F-1. Zero the complete last 16-byte row, set count F-1. Active list is exactly old[:I0]+old[I0+1:]."},
    "slot_search":{
        "initial":"I=1; 1<=I<=S+1; family K is supplied in 1..8.",
        "invariant":"Every earlier row is occupied or has generation>=2^32-1; the owner is unchanged before selection.",
        "backedge":"I<=S and ineligible row; I'=I+1<=S+1; variant S+1-I decreases by one.",
        "selection":"First eligible row has live=0 and generation<2^32-1. available returns one. new clears the complete 64-byte row, writes generation+1/live=1 and returns its nonzero handle.",
        "exhaustion":"I>S plus invariant implies I=S+1; returns zero without mutation.",
        "row_injectivity":"Ordinal (K-1)*S+(I-1) is injective for K in 1..8, I in 1..S by unique Euclidean quotient/remainder with positive S. The 64-byte rows are disjoint."},
    "growth":{
        "invariant":"Request/owner/pool/count/base stay fixed; 0<=I<=F. Every call belongs to the complete readonly closure.",
        "backedge":"I<F<=S+1, so I+1<=F. Checked per-entry bounds precede endpoint addition; invalid geometry returns original request.",
        "return":"Every completed return is original R or R-tail under strict R>tail. Positive R therefore gives 1<=result<=R."},
    "capacity":{
        "request_upper_bound":"Actual source tests N>2^30 and returns zero before extent_room, align or growth. N at the entry to the capacity proof ranges over the full u64 domain.",
        "no_room":"The zero-size room helper always returns one. A no-room branch has N>0, so its aligned request and independently proved growth increment are positive.",
        "invariant":"S/P/increment fixed, hint positive and >=P; target=P+increment<=2^30.",
        "backedge":"While hint<target, set hint'=2*hint<2^31. max(0,target-hint) strictly decreases and no u64 wrap occurs.",
        "exit":"A positive increment implies hint>=target>P. Hence a no-room loop cannot take the success guard. Only physical status/hints may be written on failure; success writes no bytes.",
        "slot_hint":"If unavailable, S is doubled only as a hint. Since S>=4, 2*S>S, and that path cannot take the unchanged-capacity success guard."},
    "interval_sets":{
        "prior_invariant":"Every active free interval is nonempty, 16-byte aligned, in [0,P), pairwise disjoint, and disjoint from all live or pending allocated extents.",
        "partition_identity":"[Q,Q+Z)=[Q,Q+A) disjoint-union [Q+A,Q+Z), for 0<A<=Z.",
        "exact_case":"A=Z leaves an empty residual and list deletion removes precisely that entry.",
        "partial_case":"A<Z leaves a positive aligned residual with unchanged endpoint Q+Z. All other entries stay identical.",
        "new_reservation":"The returned nonempty prefix is a subset of a prior free interval. It is disjoint from every old live/pending allocation and every other free interval.",
        "sequential_calls":"Insert the returned prefix into abstract pending/live reservations before applying the invariant again; the next allocated prefix is disjoint. This does not assert that extent_allocate creates a storage slot.",
        "zero_case":"An N=0 request denotes the empty extent at zero; it is not a distinct nonempty reservation.",
        "metadata":"All allocator metadata writes precede D(S). Their complete byte intervals avoid S. extent_allocate/remove/slot_new do not write pool data.",
        "remaining_obligations":"Legal caller state, release, clone/resize relocation, descriptor containment and every other owner writer need their own induction. Header acceptance and owner snapshots alone do not supply it."},
    "u64_intermediate_bounds":{
        "table":"512*S<=33554432; B=128+512*S<=33554560.",
        "slots":"0<=K-1<=7; 1<=(K-1)*S+I<=8*S<=524288. Subtract-one, multiply-by-64 and add-128 do not wrap; row+64<=B.",
        "free_rows":"Active I<=F-1<=S<=65536, hence 16*I<=1048576 and full row end<=528*S+144. Removal has F>=1 before F-1.",
        "alignment":"N<=2^30 gives N+15<2^64. Clearing the low four bits produces 0<=A<=2^30, and N>0 implies A>=16.",
        "selected_extent":"A<=Z and Q+Z<=P<=2^30 imply Q+A<=2^30, no underflow in Z-A, and Q+1<=2^30-15.",
        "generation":"G<2^32-1 makes 1<=G+1<=2^32-1. The checked 32-bit shift and 24-bit family shift both fit u64 and have disjoint fields.",
        "physical":"S<=65536 and P<=2^30 give H+D(S)+P<=1110057104<2^31; usize64 casts and physical metadata additions are exact."}}
