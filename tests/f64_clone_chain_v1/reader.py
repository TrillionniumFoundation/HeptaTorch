"""Whole original reference custody with explicit complete chain-row predicates."""
import hashlib as _hashlib
from pathlib import Path as _Path

_ROOT = _Path(__file__).resolve().parents[2]
_ORIGINAL = _ROOT / "tests/f64_clone_autograd_smoke_v1/reader.py"
_ORIGINAL_SHA = "436a047bf32fe716b37733e25fc5c3e745d79ae1f7b8f805c04669d22ce99d08"
_raw = _ORIGINAL.read_bytes()
if _hashlib.sha256(_raw).hexdigest() != _ORIGINAL_SHA:
    raise ValueError("entire fixed original reference reader")
_source = _raw.decode()
_edits = [
    ("heptatorch.f64-clone-smoke.reference.v1","heptatorch.f64-clone-chain.reference.v1",1),
    ("==[2,8,8,0]","==[12,48,48,0]",1),
    ("len(lines)==2","len(lines)==12",1),
    ("actual_cases=2,actual_events=8,actual_backward_calls=6",
     "actual_cases=12,actual_events=48,actual_backward_calls=36",1),
]
for _a,_b,_count in _edits:
    if _source.count(_a)!=_count or _b in _source:
        raise ValueError("one whole chain population specialization")
    _source=_source.replace(_a,_b)
_start=_source.index("    for sample,row in zip(rows,observed):\n")
_end=_source.index("    census=",_start)
_original_rows=_source[_start:_end]
_ROW_READER="    for sample,row in zip(rows,observed):\n        binding.need(row[\"id\"]==sample[\"id\"] and row[\"input_sha256\"]==cases.digest(sample)\n                     and row[\"calls\"]==4 and row[\"actual_Torch_executed\"] is True\n                     and row[\"expected_gradient_values_or_versions_calculated_by_host\"] is False,\n                     \"literal complete chain case and actual-only values\")\n        binding.need([event[\"action\"] for event in row[\"results\"]]==sample[\"actions\"]\n                     and all(event[\"status\"]==\"success\" for event in row[\"results\"]),\n                     \"all four actual events in exact order\")\n        initial=row[\"initial\"]\n        binding.need(set(initial)=={\"leaf\",\"clones\"} and len(initial[\"clones\"])==sample[\"depth\"],\n                     \"whole literal chain source census\")\n        values=[clean(initial[\"leaf\"]),*[clean(value) for value in initial[\"clones\"]]]\n        binding.need(values[0][\"identity\"][\"requires_grad\"] and values[0][\"identity\"][\"is_leaf\"]\n                     and values[0][\"identity\"][\"grad_fn\"] is None,\n                     \"actual original direct F64 leaf\")\n        binding.need([value[\"identity\"][\"retains_grad\"] for value in values[1:]]\n                     ==[index in sample[\"retained\"] for index in range(sample[\"depth\"])],\n                     \"literal retained flags of every intermediate and root\")\n        binding.need(len({value[\"identity\"][\"tensor_impl\"] for value in values})==len(values)\n                     and len({value[\"identity\"][\"storage_impl\"] for value in values})==len(values),\n                     \"actual independent whole forward Tensor and Storage identities\")\n        for name in (\"held_seeds_before\",\"held_seeds_after\",\"held_gradients_after\"):\n            for value in row[name]:clean(value)\n        binding.need(row[\"held_seeds_before\"]==row[\"held_seeds_after\"]\n                     and len(row[\"held_seeds_before\"])==(3 if sample[\"seed\"]==\"held-explicit\" else 0),\n                     \"every complete externally held seed unchanged\")\n        binding.need(all(not clean(value)[\"identity\"][\"requires_grad\"] for value in row[\"held_seeds_before\"]),\n                     \"actual noAD held explicit seeds\")\n        held={}\n        for event in row[\"results\"]:\n            for side in (\"before\",\"after\"):\n                state=event[side]\n                binding.need(set(state)=={\"leaf\",\"clones\",\"leaf_gradient\",\"clone_gradients\"}\n                             and len(state[\"clones\"])==len(state[\"clone_gradients\"])==sample[\"depth\"],\n                             \"whole actual intermediate-gradient population\")\n                clean(state[\"leaf\"])\n                for value in state[\"clones\"]:clean(value)\n                for value in [state[\"leaf_gradient\"],*state[\"clone_gradients\"]]:\n                    if value is not None:\n                        actual=clean(value)\n                        binding.need(actual[\"identity\"][\"is_leaf\"] and not actual[\"identity\"][\"requires_grad\"]\n                                     and actual[\"identity\"][\"grad_fn\"] is None\n                                     and not actual[\"identity\"][\"retains_grad\"],\n                                     \"actual independent noAD gradient object\")\n                binding.need(state[\"leaf\"]==initial[\"leaf\"] and state[\"clones\"]==initial[\"clones\"],\n                             \"every entire source remains unchanged by all observations and backwards\")\n                binding.need(all(value is None for index,value in enumerate(state[\"clone_gradients\"])\n                                 if index not in sample[\"retained\"]),\n                             \"unretained intermediates have no gradient binding\")\n            state=event[\"after\"]\n            if event[\"action\"]==\"clear\":\n                binding.need(state[\"leaf_gradient\"] is None and all(value is None for value in state[\"clone_gradients\"]),\n                             \"all actual requested gradient bindings cleared\")\n            else:\n                binding.need(state[\"leaf_gradient\"] is not None\n                             and all(state[\"clone_gradients\"][index] is not None for index in sample[\"retained\"]),\n                             \"all actual requested gradients after identity backward\")\n                for value in [state[\"leaf_gradient\"],*state[\"clone_gradients\"]]:\n                    if value is not None:\n                        actual=clean(value);held[actual[\"identity\"][\"tensor_impl\"]]=actual\n        first=row[\"results\"][0][\"before\"]\n        binding.need(first[\"leaf_gradient\"] is None and all(value is None for value in first[\"clone_gradients\"]),\n                     \"no preexisting gradient bindings\")\n        binding.need(len(row[\"held_gradients_after\"])==3*(1+len(sample[\"retained\"])),\n                     \"every externally held actual gradient observation retained\")\n        for value in row[\"held_gradients_after\"]:\n            actual=clean(value)\n            binding.need(held[actual[\"identity\"][\"tensor_impl\"]]==actual,\n                         \"entire final held-gradient bytes, Version and identity\")\n"
if _source.count(_original_rows)!=1 or _ROW_READER in _source:
    raise ValueError("one complete explicitly replaced observation loop")
_source=_source[:_start]+_ROW_READER+_source[_end:]
_inverse=_source.replace(_ROW_READER,_original_rows,1)
for _a,_b,_count in reversed(_edits):
    if _inverse.count(_b)!=_count:raise ValueError("whole reference reader inverse cardinality")
    _inverse=_inverse.replace(_b,_a)
if _inverse.encode()!=_raw or _ORIGINAL.read_bytes()!=_raw:
    raise ValueError("every original reference reader byte restored")
READ_REFERENCE_DERIVATION=dict(original_sha256=_ORIGINAL_SHA,
    effective_sha256=_hashlib.sha256(_source.encode()).hexdigest(),
    original_row_loop_sha256=_hashlib.sha256(_original_rows.encode()).hexdigest(),
    new_row_loop_sha256=_hashlib.sha256(_ROW_READER.encode()).hexdigest(),
    entire_original_file_inverse=True,
    all_original_process_source_library_maps_hash_gzip_EOF_predicates_preserved=True,
    complete_original_clean_function_byte_identical=True,
    new_explicit_chain_rows=True,
    edits=[dict(before=a,after=b,occurrences=n) for a,b,n in _edits])
exec(compile(_source,str(_ORIGINAL)+":whole-chain-reference-reader","exec",dont_inherit=True,optimize=0),globals())
