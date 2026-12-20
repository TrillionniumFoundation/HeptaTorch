"""Explicit conditional phase contract; counters alone do not establish ownership."""
CONTRACT={
 'so_storage_release':{
  'before':'A legal owner relates the storage handle to its exclusive aligned interval [Q,Q+Z), valid generation/live words and exact reference accounting.',
  'normal_release_failure':'The source forwards a nonzero extent-release result. The source-bound release phase analysis proves no preceding write on any normal nonzero release return, so this failure leaves the owner unchanged.',
  'pending':'After successful release, free metadata already contains the extent while the old storage metadata still exists. The interval is pending-released, not a simultaneous live reservation. No observer may treat this intermediate owner as admitted.',
  'postread':'Release preserves the entire family2 row. Thus post-release owners equals its old value. live gives owners>=1; the !=1 branch gives owners>=2 and a positive nonwrapping decrement.',
  'drop':'The same valid family2 handle retains S/generation/live across release. The complete lookup source therefore returns the same row; drop clears bytes8..63, preserves generation and returns0.',
  'retain':'Exact source writes offset=0,allocated=0,refs=0,owners=oldowners-1,dead=1. Raw length remains, so it must not itself identify a live reservation.',
  'other_families':'All other rows, including family1 and family3, are unchanged. This alone does not prove descriptors that referenced the released storage remain valid.'},
 'dview_trim_preserve':{
  'before':'A legal aligned [Q,Q+Z) reservation, plus the source version/layout guards and refs=owners=1. These assumptions identify this operation\'s exclusive interval.',
  'pending':'Successful release moves [Q+A,Q+Z) to free and leaves live prefix [Q,Q+A); the pre-update length word cannot continue to denote a full live reservation.',
  'failure':'A normal release failure preserves owner bytes, then the caller invokes terror9 and returns0. terror may update the physical status word.',
  'success':'Commit raw=N and allocated=A; Q is unchanged. Nonwrapping source/range links prove the new prefix and released suffix exactly partition the old interval.',
  'cross_object':'Descriptor/version/layout provenance remains a legal-old-state requirement, not a consequence of the two local counters.'},
 'so_state_migrate':{
  'before':'A legal immutable old owner and a fresh, nonalias destination with admitted growing capacities.',
  'construct':'Exact source copies all eight old family prefixes, old active free entries and old pool bytes. The destination is a construction-phase owner until all requirements pass.',
  'release':'Only new suffix [oldP,newP) is released; every old free/live/pending interval is within [0,oldP).',
  'zero_tail':'Added family tails require the separately pinned successful zero-allocation contract and full clone/copy write exclusions. This phase contract does not yet supply that exclusion proof.',
  'failure':'Destination contents can already be modified. A failed destination must be discarded or withheld from the admitted owner population; no rollback is claimed.'}}
DUTIES=[
 'The legal old owner invariant identifies exact storage reservations and reference accounting; local live counters do not prove exclusivity.',
 'Keep a live/pending/free partition throughout release and metadata commit, with no concurrent mutable alias or observer of an admitted temporary owner.',
 'Every still-private-valid descriptor must retain its required tensor/version/storage relationships, including descriptor+216==family1.row+16 and descriptor+224==family1.row+24 where required.',
 'Generic slot_drop for family1 or family3 clears their referenced fields. Its external caller must invalidate affected descriptors or retain the corresponding live references.',
 'The storage-release drop checked here uses family2. Descriptor192/216/224 and live/uid304/320/240 are not globally proved safe solely by the free-list frame.',
 'Fresh migration allocation, copy/write exclusions and admission of the finished destination require their own composition.']
