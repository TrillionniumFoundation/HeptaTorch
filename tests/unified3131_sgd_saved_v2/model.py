"""Reuse the whole original Saved105 Model and the independently proved v2 empty-page successor."""
import sys
import binding
original=binding.ROOT/"tests/f64_inplace_ad_saved_v2/adapter.py"
binding.read(original,"2ec43bbc0a4c6d53aa62353b42ec6b1bfec5c77f4fd32d6e1115048acbb85f91")
adapter=binding.load(original,"unified3131_original_complete_empty_owner_adapter")
_original_sys_path=list(sys.path)
try:
 installed=adapter.install()
finally:
 sys.path[:]=_original_sys_path
binding.need(installed.binding is binding and installed.derivation["whole_original_source_inverse"] and installed.derivation["original_model_file_unchanged"],"whole original all84-word/all8-table observer plus exact empty-page fix")
installed.model.SGD_SAVED_MODEL_DERIVATION=installed.derivation
sys.modules[__name__]=installed.model
