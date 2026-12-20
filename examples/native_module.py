"""Train a registered native Module with native plain SGD."""
import argparse
import json
from pathlib import Path
import sys


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--trace", type=Path)
    args = parser.parse_args()
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bindings/python"))
    from heptatorch import TensorSession, nn, optim

    with TensorSession(args.binary, expected_sha256=args.sha256,
                       trace_directory=args.trace) as session:
        class Scale(nn.Module):
            def __init__(self):
                super().__init__()
                self.weight = nn.Parameter(session.tensor([2.0, 3.0]))
                self.register_buffer("bias", session.zeros(2))

            def forward(self, input):
                return self.weight * input + self.bias

        model = Scale()
        optimizer = optim.SGD(model.parameters(), lr=0.125)
        inputs = session.ones(2)
        history = []
        for step in range(5):
            optimizer.zero_grad()
            prediction = model(inputs)
            squared = prediction * prediction
            loss = squared.sum()
            loss.backward()
            history.append({"step": step, "loss": loss.item(),
                            "gradient": model.weight.grad.tolist()})
            optimizer.step()
            loss.release()
            squared.release()
            prediction.release()
        model.eval()
        state = model.state_dict()
        result = {"training": model.training, "history": history,
                  "parameters": [name for name, _ in model.named_parameters()],
                  "state_keys": list(state), "weight": model.weight.tolist(),
                  "audit": session.audit()}
        if result["weight"] != [0.474609375, 0.7119140625]:
            raise AssertionError("native five-step SGD result")
        if [entry["loss"] for entry in history] != [
                13.0, 7.3125, 4.11328125, 2.313720703125, 1.3014678955078125]:
            raise AssertionError("native five-step training losses")
        for tensor in state.values():
            tensor.release()
    if args.trace is not None:
        (args.trace / "example.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
