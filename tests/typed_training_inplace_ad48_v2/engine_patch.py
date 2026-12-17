"""Source-based success relocation and exact visited-work lifecycle only."""
def changes():
    before = '            n.check("same actual Owner pointer/length/live", {k: before[k] for k in ("pointer", "length", "live")}, {k: after[k] for k in ("pointer", "length", "live")})'
    after = '''            n.check("same actual Owner length/live on committed trial", {k: before[k] for k in ("length", "live")}, {k: after[k] for k in ("length", "live")})
            binding.need(before["pointer"] > 0 and after["pointer"] > 0,
                         "both real committed Owner endpoint addresses recorded")
'''
    return [
        (before, after.rstrip("\n"), 1),
        ('                               original_grad_enabled_during_call=event["grad_enabled_during_call"]))',
         '                               original_owner_pointer_before=before["pointer"],\n'
         '                               original_owner_pointer_after=after["pointer"],\n'
         '                               original_grad_enabled_during_call=event["grad_enabled_during_call"]))', 1),
        ('            n.one(*command)\n        synchronize(event, index)',
         '            n.one(*command)\n            state.after_backward(name)\n        synchronize(event, index)', 1),
    ]
