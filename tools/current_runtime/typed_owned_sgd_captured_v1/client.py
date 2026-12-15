"""Decode opcode 72 mode 1 without treating an optimizer exception as success."""
import struct
from typing import NamedTuple

class OptimizerTransportError(RuntimeError):
    """The entire protocol frame failed and its Owner changes were rolled back."""
    def __init__(self,status):
        self.status=status
        super().__init__("optimizer transport frame failed with status "+str(status))

class StepOutcome(NamedTuple):
    success: bool
    error_code: int
    group_index: int
    occurrence_index: int
    dtype: int
    coefficient_bits: int

    @property
    def message(self):
        if self.success:return ""
        name={5:"c10::Half",6:"c10::BFloat16"}[self.dtype]
        return "value cannot be converted to type "+name+" without overflow"

    def raise_for_error(self):
        if not self.success:
            error=RuntimeError(self.message)
            error.optimizer_result=self
            raise error
        return self

def _word(value,label):
    if type(value) is not int or not 0<=value<=0xffffffffffffffff:
        raise ValueError("invalid unsigned wire word: "+label)
    return value

def captured_request(optimizer_handle):
    """Request the explicit kind-3 caught-error mode; the old mode remains zero."""
    handle=_word(optimizer_handle,"optimizer_handle")
    if not handle:raise ValueError("zero optimizer handle")
    return (72,handle,1,0,0,0,0,0)

def decode_response(transport_status,record):
    """Accept the frame status and one record from the existing wire parser.

    A returned StepOutcome can describe an optimizer exception after committed
    earlier mutations. Call raise_for_error() for Python RuntimeError behavior.
    A nonzero frame status always raises OptimizerTransportError instead.
    """
    status=_word(transport_status,"transport_status")
    if status:raise OptimizerTransportError(status)
    if not isinstance(record,dict):raise ValueError("one opcode 72 response record required")
    opcode=_word(record.get("opcode"),"opcode")
    value=_word(record.get("value"),"header_value")
    payload=record.get("payload")
    if opcode!=72 or type(payload) is not bytes or len(payload)!=64:
        raise ValueError("wrong captured-step opcode or payload length")
    version,outcome,kind,code,group,occurrence,dtype,coefficient=struct.unpack("<8Q",payload)
    if version!=1:raise ValueError("unsupported captured-step payload version")
    if outcome==0:
        if value!=1 or any((kind,code,group,occurrence,dtype,coefficient)):
            raise ValueError("malformed captured-step success")
        return StepOutcome(True,0,0,0,0,0)
    if outcome!=1 or value!=0 or kind!=1 or code not in (1,2):
        raise ValueError("malformed captured optimizer exception")
    if group>=1024 or occurrence>=4096 or dtype not in (5,6):
        raise ValueError("exception location outside the supported owned-SGD contract")
    maximum={5:0x477fe000,6:0x7f7f0000}[dtype]
    if not maximum<coefficient<=0x7f7fffff:
        raise ValueError("exception coefficient is not a checked finite typed-alpha overflow")
    return StepOutcome(False,code,group,occurrence,dtype,coefficient)
