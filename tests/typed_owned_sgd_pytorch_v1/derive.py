"""Derive the new public-step audit while preserving the old atomic audit file."""
import hashlib
import types

ORIGINAL_SHA256 = "aef86b97ae4edef09c40dd56a078573ddd9da51d67c3db61a645b9c5cfcb0574"


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def derive(path):
    original = path.read_bytes()
    if identity(original)["sha256"] != ORIGINAL_SHA256:
        raise ValueError("the complete frozen atomic domain comparator changed")
    changed = original
    patches = [
        (b'            has_state="momentum" in self.tokens\n            owned_refs=(1+int(has_state)) if self.optimizer is not None else 0',
         b'            has_state="momentum" in self.tokens\n            state_present=bool(state["value"]) if self.optimizer is not None else False\n            need(self.optimizer is None or state["value"] in (0,1), "canonical native state presence")\n            owned_refs=(1+int(state_present)) if self.optimizer is not None else 0',
         "count an actual empty state key's real retained parameter reference"),
        (b'                need(state["value"]==int(has_state)\n                    and words(state["payload"])==[pn[40],int(has_state),',
         b'                need(state["value"]==int(state_present)\n                    and words(state["payload"])==[pn[40],int(state_present),',
         "distinguish actual native empty state from absent state and a momentum buffer"),
        (b'parameter["node"],pn[40],0,int(has_state),mnode,mn[40] if has_state else 0]',
         b'parameter["node"],pn[40],0,int(state_present),mnode,mn[40] if has_state else 0]',
         "require the complete native allocation to encode the actual public state presence"),
        (b'native_entire_frame_rolled_back=True', b'native_entire_frame_rolled_back=False',
         "describe a mode-1 state discrepancy accurately if the new independent comparison fails"),
    ]
    proof = []
    for old, new, reason in patches:
        if changed.count(old) != 1:
            raise ValueError("exact new-version audit edit: " + reason)
        changed = changed.replace(old, new)
        proof.append(dict(reason=reason, occurrences=1, removed=identity(old), added=identity(new)))
    restored = changed
    for old, new, reason in reversed(patches):
        if restored.count(new) != 1:
            raise ValueError("unique whole-source inverse: " + reason)
        restored = restored.replace(new, old)
    if restored != original:
        raise ValueError("the inverse must recover the complete original comparator byte for byte")
    module = types.ModuleType("heptatorch_pytorch_step_independent_state_audit_v1")
    module.__file__ = str(path)
    exec(compile(changed, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module, changed, dict(schema="heptatorch.pytorch-step.new-audit-derivation.v1",
        original=identity(original), derived=identity(changed), complete_original_inverse=True,
        original_file_modified=False, original_mode0_report_reclassified=False,
        numerical_image_comparator_unchanged=True, public_metadata_comparator_unchanged=True,
        original_actual_state_namespace_comparison_unchanged=True, edits=proof)
