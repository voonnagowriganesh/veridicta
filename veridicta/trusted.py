"""Execute an explicitly trusted local Python source file."""

from contextlib import redirect_stdout
import hashlib
from pathlib import Path
import sys


def collect(path, function, scenarios):
    path = Path(path).resolve()
    if path.suffix != ".py" or not function.isidentifier():
        raise ValueError("target must be a Python source file and function a Python identifier")
    source = path.read_bytes()
    return collect_source(source, str(path), function, scenarios)


def collect_source(source, source_label, function, scenarios):
    """Execute exact trusted source bytes, including a Git blob selected elsewhere."""
    if not isinstance(source, bytes) or not function.isidentifier():
        raise ValueError("trusted source must be bytes and function a Python identifier")
    namespace = {"__name__": "veridicta_trusted_target", "__file__": source_label}
    print(
        "Warning: the trusted target runs with your user permissions and can access files and the network.",
        file=sys.stderr,
    )
    with redirect_stdout(sys.stderr):
        try:
            exec(compile(source, source_label, "exec"), namespace)
            implementation = namespace.get(function)
            if not callable(implementation):
                raise ValueError(f"target has no callable named {function!r}")
            observations = [
                {
                    "id": scenario["id"],
                    "input": scenario["input"],
                    "observed": implementation(**scenario["input"]),
                }
                for scenario in scenarios
            ]
        except (Exception, SystemExit) as exc:
            raise ValueError(f"trusted target failed ({type(exc).__name__}): {exc}") from exc
    return observations, hashlib.sha256(source).hexdigest()
