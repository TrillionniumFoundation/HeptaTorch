#!/usr/bin/env python3
"""Raw public-enum SysV inputs and foreign typed caller; no type-rule oracle."""
import itertools
import struct

INVALID = (47, 48, 63, 64, 255, 65535, (1 << 32)-1, 1 << 32,
           (1 << 63)-1, 1 << 63, (1 << 64)-1)
EXPORTS = ("heptatorch_can_cast", "heptatorch_promote_types")
ENTRY = "heptatorch_dtype_abi_probe"


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def requests():
    pairs = list(itertools.product(range(47), repeat=2))
    rejected = list(itertools.product(INVALID, range(47))) + \
               list(itertools.product(range(47), INVALID)) + \
               list(itertools.product(INVALID, repeat=2))
    rows = [(function, left, right) for function in range(2) for left, right in pairs]
    rows += [(function, left, right) for function in range(2) for left, right in rejected]
    need(len(rows) == len(set(rows)) == 6728 and len(pairs) == 2209
         and len(rejected) == 1155, "complete47-pair domain and all eleven invalid boundary classes")
    return rows


def wire():
    return b"".join(struct.pack("<3Q", *row) for row in requests())


def caller():
    head = r'''#include "heptatorch_dtype.h"
#ifdef __cplusplus
static_assert(sizeof(uint64_t)==8 && sizeof(void*)==8, "exact scalar SysV widths");
extern "C" uint64_t heptatorch_dtype_abi_probe(void);
#else
_Static_assert(sizeof(uint64_t)==8 && sizeof(void*)==8, "exact scalar SysV widths");
#endif
struct request { uint64_t api, left, right; };
static const struct request requests[] = {
'''
    rows = "".join("  {UINT64_C(%d), UINT64_C(%d), UINT64_C(%d)},\n" % row for row in requests())
    tail = r'''};
static long emit(const void *data, unsigned long size) {
    long result;
    __asm__ volatile("syscall" : "=a"(result)
                     : "a"(1L), "D"(1L), "S"(data), "d"(size)
                     : "rcx", "r11", "cc", "memory");
    return result;
}
uint64_t heptatorch_dtype_abi_probe(void) {
    for (uint64_t i=0; i<sizeof(requests)/sizeof(requests[0]); ++i) {
        const struct request *r=&requests[i];
        uint64_t result = r->api == 0
            ? heptatorch_can_cast(r->left, r->right)
            : heptatorch_promote_types(r->left, r->right);
        const uint64_t record[5]={i, r->api, r->left, r->right, result};
        const unsigned char *position=(const unsigned char*)record;
        unsigned long remaining=sizeof(record);
        while (remaining) {
            long written=emit(position, remaining);
            if (written == -4) continue;
            if (written <= 0 || (unsigned long)written > remaining) return UINT64_C(91);
            position += written;
            remaining -= (unsigned long)written;
        }
    }
    return UINT64_C(0);
}
'''
    return (head + rows + tail).encode()


def decode(raw):
    expected = requests()
    need(len(raw) == 40 * len(expected), "all complete five-word actual SysV result records")
    result = []
    for index, request in enumerate(expected):
        row = struct.unpack_from("<5Q", raw, 40 * index)
        need(row[:4] == (index, *request), "actual public function/arguments remain in exact wire order")
        packed = row[4]
        error, value = packed >> 32, packed & 0xffffffff
        need(error in range(8) and (error == 0 or value == 0),
             "actual packed scalar ABI result uses its complete declared domain")
        if request[1] >= 47 or request[2] >= 47:
            need(packed == 1 << 32, "every invalid raw identifier returns exact documented error1")
        elif request[0] == 0:
            need(error == 0 and value in (0,1), "all valid can_cast results are raw native booleans")
        elif error == 0:
            need(value < 47, "all successful promotions return a public dtype, never a private Tensor tag")
        result.append(dict(index=index, function=request[0], left=request[1], right=request[2],
                           packed=packed, error=error, value=value))
    return result
