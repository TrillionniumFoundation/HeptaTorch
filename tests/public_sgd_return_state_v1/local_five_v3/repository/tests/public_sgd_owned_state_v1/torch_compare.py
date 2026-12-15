"""The unchanged complete original five-schedule Torch comparison predicate.

Only captured binary32 words are reconstructed as CPU float32 Tensors. No
optimizer algorithm or expected trajectory is implemented by this adapter.
"""
import struct
from types import SimpleNamespace


def compare(torch,actual_words,reference_words,rtol,atol):
    assert (rtol,atol)==(5e-5,5e-6)
    assert len(actual_words)==len(reference_words)
    assert all(type(v)is int and 0<=v<1<<32 for v in actual_words+reference_words)
    payload=struct.pack('<'+'I'*len(actual_words),*actual_words)
    reference_raw=struct.pack('<'+'I'*len(reference_words),*reference_words)
    value=len(actual_words);size=len(payload);index=0
    expected={0:torch.tensor(struct.unpack('<'+'f'*len(reference_words),reference_raw),dtype=torch.float32)}
    assert expected[0].contiguous().numpy().tobytes()==reference_raw
    self=SimpleNamespace(row=dict(rtol=rtol,atol=atol,max_absolute_error=0.,compared_values=0))
    assert size == value*4
    actual = torch.tensor(struct.unpack('<'+str(value)+'f', payload), dtype=torch.float32)
    reference = expected[index].detach().cpu().to(dtype=torch.float32).reshape(-1)
    assert actual.shape == reference.shape
    finite = torch.isfinite(actual) & torch.isfinite(reference)
    if bool(finite.any()):
        delta = (actual[finite].double()-reference[finite].double()).abs()
        self.row['max_absolute_error'] = max(self.row['max_absolute_error'], delta.max().item())
    self.row['compared_values'] += reference.numel()
    assert bool(torch.isclose(actual, reference, rtol=self.row['rtol'], atol=self.row['atol'], equal_nan=True).all()), (index, actual, reference)
    return dict(self.row)
