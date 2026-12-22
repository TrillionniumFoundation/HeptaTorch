#!/usr/bin/env python3
"""Derive bounded F32 SumKernel accumulators from the fixed native parent."""
import hashlib
from pathlib import Path
import re
import sys


def generate(parent):
    source = (parent / 'tools/current_runtime/source/runtime.hepta').read_text()
    assert hashlib.sha256(source.encode()).hexdigest() == '727cb1b5bc0447a77dec3b7ac353779956ca76d21918a3113dd37530d79d97d5'
    output = {}
    for suffix in ('cascade', 'lane', 'sum'):
        name = 'mse_reduce_order_' + suffix
        start = source.index('fn ' + name + '(')
        raw = source[start:source.index('\nend\n', start) + 5]
        contexts = ['view_base', 'view_mask', 'view_order'] + (['view_mode'] if suffix == 'sum' else [])
        chunks = re.split(r'(?=^block )', raw, flags=re.M)
        chunks[0] = chunks[0].replace(') ->', ',' + ','.join('entry_' + key + ':u64' for key in contexts) + ') ->', 1)
        for i in range(1, len(chunks)):
            lines = chunks[i].splitlines(True)
            block = re.match(r'block (\w+)\(', lines[0])[1]
            values = [block + '_' + key for key in contexts]
            lines[0] = lines[0].replace(')\n', ',' + ','.join(value + ':u64' for value in values) + ')\n')
            for j in range(1, len(lines)):
                line = lines[j]
                if '"function":"mse_reduce_order_' in line:
                    line = re.sub(r'call\(([^)]*)\)', lambda m: 'call(' + m[1] + ',' + ','.join(values[:3]) + ')', line)
                if line.lstrip().startswith(('jump ', 'branch ')):
                    line = re.sub(r'(\w+)\(([^)]*)\)', lambda m: m[1] + '(' + m[2] + ',' + ','.join(values) + ')', line)
                lines[j] = line
            chunks[i] = ''.join(lines)
        raw = ''.join(chunks)
        raw = re.sub(r'mse_reduce_order_(element|cascade|lane|sum)', r'expand_view_reduce_\1_v1', raw)
        if suffix == 'sum':
            raw = raw.replace('  mso1:bool = compare.ge(entry_count,mso0)\n', '''  large_inner:bool = compare.ge(entry_count,mso0)
  vector_mode:u64 = const() {"value":2}
  selected_vector:bool = compare.eq(entry_view_mode,vector_mode)
  mso1:bool = bool.and(large_inner,selected_vector)
''')
            raw = raw.replace('  mso7:u64 = int.div.checked(mso5,mso6)\n', '''  row_groups:u64 = int.div.checked(mso5,mso6)
  direct_mode:u64 = const() {"value":3}
  selected_direct:bool = compare.eq(entry_view_mode,direct_mode)
  mso7:u64 = select(selected_direct,mso5,row_groups)
''')
            old = '  jump tail(tail_start_s,tail_start_node,tail_start_count,tail_start_units,tail_start_rows,tail_start_width,tail_start_step,mso28,mso29,tail_start_view_base,tail_start_view_mask,tail_start_view_order,tail_start_view_mode)\n'
            assert raw.count(old) == 1
            raw = raw.replace(old, '''  direct_code:u64 = const() {"value":3}
  direct_selected:bool = compare.eq(tail_start_view_mode,direct_code)
  branch direct_selected direct(tail_start_s,tail_start_node,tail_start_count,tail_start_step,tail_start_view_base,tail_start_view_mask,tail_start_view_order) tail(tail_start_s,tail_start_node,tail_start_count,tail_start_units,tail_start_rows,tail_start_width,tail_start_step,mso28,mso29,tail_start_view_base,tail_start_view_mask,tail_start_view_order,tail_start_view_mode)
block direct(d_s:mutbuf,d_node:u64,d_count:u64,d_step:u64,d_base:u64,d_mask:u64,d_order:u64)
  d_zero:u64 = const() {"value":0}
  d_one:u64 = const() {"value":1}
  d_sum:u64 = call(d_s,d_node,d_zero,d_count,d_step,d_one,d_base,d_mask,d_order) {"function":"expand_view_reduce_cascade_v1"}
  ret(d_sum)
''')
            raw = raw.replace('  ret(mso49)', '  ret(finish_acc)')
        output['expand_view_reduce_' + suffix + '_v1'] = raw.encode()
    return output


if __name__ == '__main__':
    destination = Path(__file__).resolve().parent / 'functions'
    for name, raw in generate(Path(sys.argv[1]).resolve()).items():
        (destination / (name + '.hepta')).write_bytes(raw)
