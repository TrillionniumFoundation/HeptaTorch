"""Original complete metadata/Version reader with the original five tolerances.

Only the dyadic recipe's exact numeric assertion is replaced for the separate
long schedules. Every original metadata and identity assertion remains exact.
The official comparison also evaluates all captured words with the unchanged
original Torch isclose predicate; this finite Python check is not a substitute.
"""
import math
import struct
from common import need


def compare_words(actual,expected,rtol,atol):
    need((rtol,atol)==(5e-5,5e-6),'unchanged original five numeric tolerances')
    need(len(actual)==len(expected),'complete numeric word sequence')
    pairs=[]
    for a,b in zip(actual,expected):
        x,y=struct.unpack('<2f',struct.pack('<2I',a,b))
        need(math.isfinite(x)and math.isfinite(y),'selected finite original SGD schedule')
        error=abs(x-y)
        # Retain the full raw pair and real absolute error. The authoritative
        # original torch.isclose predicate is executed by compare_schedule5.py.
        pairs.append(dict(actual_word=a,reference_word=b,absolute_error=error))
    return dict(elements=len(pairs),rtol=rtol,atol=atol,pairs=pairs,
                numeric_assertion='PENDING_SEPARATE_ORIGINAL_TORCH_ISCLOSE',
                max_absolute_error=max((p['absolute_error']for p in pairs),default=0.))


def make_type(OriginalReplay):
    class ScheduleReplay(OriginalReplay):
        def __init__(self,check,codec,rtol,atol):
            super().__init__(check,codec,'optimizer')
            need((rtol,atol)==(5e-5,5e-6),'fixed numeric policy')
            self.rtol,self.atol=rtol,atol
            self.numeric_elements=0

        def tensor(self, tid, info, *, gradient=False):
            result = {}
            if not gradient:
                meta = list(self.b.words(self.c.one(13, tid)))
                self.eq(len(meta), 16, 'metadata width')
                rank = len(info['shape'])
                self.eq(meta[0], rank, 'rank')
                self.eq(meta[1], len(info['binary32_words']), 'numel')
                self.eq(meta[2], int(info['requires_grad']), 'requires_grad')
                self.eq(meta[3:3+rank], info['shape'], 'shape')
                self.eq(meta[7:7+rank], info['strides'], 'strides')
                self.eq(meta[13], info['version'], 'Version counter')
                self.eq(meta[14], info['storage_offset_bytes'], 'storage offset bytes')
                self.eq(meta[15], info['storage_bytes'], 'Storage byte size')
                key = ('incarnation', self.handle_incarnations[tid]) if tid in self.handle_incarnations else ('public', tid)
                self.identity(self.ref_tensor, info['tensor_identity'], key, 'Tensor')
                self.identity(self.ref_storage, info['storage_identity'], meta[11], 'Storage')
                result['metadata'] = meta
            rec = self.c.one(11 if gradient else 10, tid)
            expected = info['binary32_words']
            self.eq(rec['value'], len(expected), 'value count')
            assert len(rec['payload']) == 4*len(expected)
            got = list(struct.unpack('<'+'I'*len(expected), rec['payload']))
            comparison=compare_words(got,expected,self.rtol,self.atol)
            self.numeric_elements += len(expected)
            result['binary32_words'] = got
            result['numeric_comparison'] = comparison
            return result

    return ScheduleReplay
