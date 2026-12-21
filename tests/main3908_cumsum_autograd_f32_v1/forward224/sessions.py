"""Original EveryFrame Owner transport; no cumsum arithmetic in Python."""
import binding

def session_classes(original):
    class EveryFrame:
        def exchange(self, request):
            if not hasattr(self, "frame_endpoints"):
                self.frame_endpoints = []
            before = self.owner()
            response = super().exchange(request)
            after = self.owner()
            def pin(owner):
                return dict(pointer=owner["pointer"], length=owner["length"], live=owner["live"],
                            **binding.identity(owner["bytes"]))
            self.frame_endpoints.append(dict(frame=len(self.frame_endpoints) + 1,
                before=pin(before), after=pin(after), request=binding.identity(request), response=binding.identity(response)))
            return response
    class Live(EveryFrame, original.Live):
        pass
    class Replay(EveryFrame, original.Replay):
        pass
    return Live, Replay
