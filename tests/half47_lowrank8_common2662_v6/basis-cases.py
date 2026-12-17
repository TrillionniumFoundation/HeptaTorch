"""The exact eight alias/view slots in the unchanged original Half47 recipe."""
import ast
import hashlib
import struct
from pathlib import Path

ORIGINAL_BYTES = 15168
ORIGINAL_SHA = '5ea842f9ffcde2bab021773d61e78ea33023b64ad37bbcd7a7a52b6f112bb25b'
ENTRY_BYTES = 7497
ENTRY_SHA = '7b1db2c47be5e94c23455ea49fd4a74fde9184516f1e4c400a9d46538222fc0a'
HERE = Path(__file__).resolve().parent

def need(value, message):
    if not value:
        raise AssertionError(message)

def population(bind):
    raw = bind(HERE / 'basis-original-controls.py', ORIGINAL_SHA, ORIGINAL_BYTES)
    nodes = [node for node in ast.parse(raw).body
             if isinstance(node, ast.FunctionDef) and node.name == 'entry_controls']
    need(len(nodes) == 1, 'one entire original239 entry function')
    node = nodes[0]
    entry = b''.join(raw.splitlines(keepends=True)[node.lineno - 1:node.end_lineno])
    need(len(entry) == ENTRY_BYTES and hashlib.sha256(entry).hexdigest() == ENTRY_SHA,
         'all7497 original entry bytes, including both original factory literals')
    rows = []
    for dtype, word in ((5, 0x3c00), (6, 0x3f80)):
        for operation, opcode, label in (
            ('detach', 19, 'unsupported-half%d-detach' % dtype),
            ('data', 55, 'unsupported-half%d-data-alias' % dtype),
            ('as_strided', 111, 'half-view-%d-111' % dtype),
            ('as_strided', 111, 'same-frame-half-FE-view-%d' % dtype),
        ):
            same_frame = label.startswith('same-frame-')
            # The original FE transaction uses words1/2, not the ordinary
            # half Tensor's one/negative-zero words. Preserve that distinction.
            words = [1, 2] if same_frame else [word, 0x8000]
            rows.append(dict(index=len(rows), label=label, dtype=dtype,
                operation=operation, opcode=opcode, shape=[2], strides=[1], offset=0,
                words=words, same_frame_factory=same_frame,
                original_input_context='same-frame-new97-and-FE-reference1' if same_frame
                                       else 'original-live-half-Tensor',
                additional_lifetime_mutations=[dict(target='result', operation='fill_', value=2.0),
                                               dict(target='source', operation='fill_', value=3.0)],
                original_numerical_case=False, original239_control=True))
    view = struct.pack('<10Q', 1, 2, 0, 0, 0, 1, 0, 0, 0, 0)
    return rows, dict(original_controls_bytes=ORIGINAL_BYTES, original_controls_sha256=ORIGINAL_SHA,
        complete_original_entry_bytes=ENTRY_BYTES, complete_original_entry_sha256=ENTRY_SHA,
        original_entry_requests=239, original_Half47_cases=47,
        exact_alias_slots=4, exact_view_slots=4, only_view_opcode=111,
        opcode69_retained_as_separate_original_refusal=True,
        ordinary_source_words={'5': [0x3c00, 0x8000], '6': [0x3f80, 0x8000]},
        same_frame_FE_source_words=[1, 2],
        original_view_configuration=dict(bytes=len(view), sha256=hashlib.sha256(view).hexdigest(), hex=view.hex()),
        whole_original_recipe_changed=False, original47_or239_qualified=False,
        additional_mutations_are_independent_lifetime_observations=True)
