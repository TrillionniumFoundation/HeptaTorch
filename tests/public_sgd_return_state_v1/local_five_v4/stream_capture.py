"""Original transport, Owner and rollback predicates with disk-backed rows."""
from pathlib import Path
import types

from captured import framework as original_framework
from common import need
from stream_rows import DiskRows, write_json


def framework(journals):
    journals = Path(journals).absolute()
    need(journals.parent.resolve(strict=True) == journals.parent and not journals.exists()
         and not journals.is_symlink(), 'new independent complete capture journals')
    journals.mkdir()
    context = original_framework()
    Original = context.native.CapturedRun

    class StreamingCapturedRun(Original):
        def __init__(self, wire, observe, binary, directory, *, session=None, persist=True):
            super().__init__(wire, observe, binary, directory, session=session, persist=persist)
            self.structural = DiskRows(journals/(Path(directory).name+'.structural.zrows'))

        def save(self):
            if not self.persist_files:
                return
            write_json(self.path/'observations.json', dict(frames=self.frames, owners=self.owners,
                structural=self.structural, rollback_bytes=self.rollback_bytes, readonly_bytes=self.readonly_bytes))
            for name, value in (('events.json', self.events), ('owner-objects.json', self.owner_objects)):
                write_json(self.path/name, value)

        def finish(self):
            super().finish()
            self.structural.finish()

    facade = types.SimpleNamespace(**vars(context.native))
    facade.CapturedRun = StreamingCapturedRun
    context.native = facade
    return context
