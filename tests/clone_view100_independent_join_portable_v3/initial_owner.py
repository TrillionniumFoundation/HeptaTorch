"""Exact complete pre-descriptor initialization state, separate from live/final Owner populations."""
import hashlib,json,re,struct
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASIS_SHA='1b3ec66e78b20253a6c4ed539948b71bda18ffa110cc0c5da43dba1275de5637'
def need(value,message):
    if not value:raise AssertionError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def admit_runtime(raw):
    basis=(HERE/'basis-initialization-eight-functions.json').read_bytes()
    need(hashlib.sha256(basis).hexdigest()==BASIS_SHA,'whole reviewed original eight-function initialization closure')
    functions=json.loads(basis)
    starts=list(re.finditer(rb'^fn ([^(]+)',raw,re.M))
    actual={}
    for index,match in enumerate(starts):
        name=match.group(1).decode()
        if name in functions:
            actual[name]=raw[match.start():starts[index+1].start() if index+1<len(starts) else len(raw)].decode()
    need(actual==functions and len(actual)==8,'every complete initialization/address/size function belongs unchanged to this exact candidate runtime')
    return dict(functions=8,complete_source=pin(basis),runtime=pin(raw),
        original_initialization_functions_byte_equal=True)
def validate(memory,raw):
    # init_state first fills the entire buffer with zero. so_state_size and
    # so_data_base give BASE + 144 + 552*slots + pool. so_state_init then
    # writes its header and one complete free extent; init_state writes two
    # descriptor-state header words. No descriptor page or Tensor exists yet.
    base,slots,pool=139264,64,131072
    size=base+144+552*slots+pool
    expected=bytearray(size)
    fields={8:1,64:3616483195992888392,
        base:3616476577615795272,base+8:2,base+16:slots,
        base+24:pool,base+32:1,base+48:1,base+128+512*slots+8:pool}
    for offset,value in fields.items():
        struct.pack_into('<Q',expected,offset,value)
    need(len(raw)==size and raw==bytes(expected),
         'all305808 actual initial Owner bytes exactly equal the complete zero-fill/header/free-extent initialization contract')
    need(memory.slots==slots and memory.q(8)==1,
         'exact original initial slot capacity and first unallocated descriptor index')
    need(all(not memory.live_rows(kind) for kind in range(1,9)),
         'every row of all eight complete Owner tables is initially unallocated')
    need(all(memory.q(start+8*i)==0 for start in (4096,6144) for i in range(256)),
         'all descriptor-page pointers and page-buffer handles are initially absent')
    return dict(complete_owner=pin(raw),nonzero_words=len(fields),live_tensor_rows=0,
        live_owner_rows=0,allocated_descriptor_pages=0,complete_free_pool_bytes=pool,
        entire_initial_owner_byte_equal=True,initial_state_only=True)
