"""Decode the extended kind-3 mode-1 result without hiding optimizer errors."""
from pathlib import Path
import hashlib
import importlib.util
import struct

_PARENT=Path(__file__).resolve().parent.parent/"typed_owned_sgd_captured_v1"/"client.py"
_PARENT_SHA="7b240b56deae3e04accb0777ce531fbeb19377c30fad7f10acf020cbd2ce13e9"
if hashlib.sha256(_PARENT.read_bytes()).hexdigest()!=_PARENT_SHA:
    raise ValueError("fixed captured2299 client identity changed")
_spec=importlib.util.spec_from_file_location("options_captured2299_client",_PARENT)
_parent=importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_parent)
OptimizerTransportError=_parent.OptimizerTransportError
StepOutcome=_parent.StepOutcome
captured_request=_parent.captured_request

def decode_response(transport_status,record):
    """Return an outcome or raise a transport/protocol error.

    Old success, weight-decay and learning-rate responses use the exact frozen
    decoder. New error 3 carries original F32 dampening; error 4 carries original
    F32 momentum. A captured outcome must still be handled with raise_for_error.
    """
    status=_parent._word(transport_status,"transport_status")
    if status:
        return _parent.decode_response(status,record)
    if not isinstance(record,dict):
        return _parent.decode_response(status,record)
    opcode=_parent._word(record.get("opcode"),"opcode")
    value=_parent._word(record.get("value"),"header_value")
    payload=record.get("payload")
    if opcode!=72 or type(payload) is not bytes or len(payload)!=64:
        return _parent.decode_response(status,record)
    version,outcome,kind,code,group,occurrence,dtype,coefficient=struct.unpack("<8Q",payload)
    if code not in (3,4):
        return _parent.decode_response(status,record)
    if version!=1 or outcome!=1 or kind!=1 or value!=0:
        raise ValueError("malformed extended captured optimizer exception")
    if group>=1024 or occurrence>=4096 or dtype not in (5,6):
        raise ValueError("exception location outside the supported owned-SGD contract")
    if coefficient>0xffffffff or (coefficient&0x7fffffff)>0x7f7fffff:
        raise ValueError("exception coefficient must be an original finite F32 word")
    maximum_bits={5:0x477fe000,6:0x7f7f0000}[dtype]
    maximum=struct.unpack("<f",struct.pack("<I",maximum_bits))[0]
    if code==3:
        damping=struct.unpack("<f",struct.pack("<I",coefficient))[0]
        # Binary64 validates disclosed error metadata; optimizer arithmetic is HIA.
        if not abs(1.0-damping)>maximum:
            raise ValueError("dampening does not overflow the binary64 1-d checked alpha")
    elif not maximum_bits<coefficient<=0x7f7fffff:
        raise ValueError("Nesterov momentum is not a checked finite typed-alpha overflow")
    return StepOutcome(False,code,group,occurrence,dtype,coefficient)
