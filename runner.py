import ast
import contextlib
import inspect
import io
import time
import traceback
from dataclasses import dataclass, field


@dataclass
class ExecutionResult:
    stdout: str = ""
    stderr: str = ""
    elapsed_ms: float = 0.0
    success: bool = True
    functions: dict = field(default_factory=dict)


def run_code(code: str) -> ExecutionResult:
    """Executes Python code and extracts user-defined functions."""
    stdout_buf = io.StringIO()
    stderr_buf = io.StringIO()
    namespace = {"__name__": "__main__"}
    success = True

    start = time.perf_counter()
    try:
        compiled = compile(code, "<playground>", "exec")
        with contextlib.redirect_stdout(stdout_buf), contextlib.redirect_stderr(stderr_buf):
            exec(compiled, namespace)
    except Exception:
        success = False
        traceback.print_exc(file=stderr_buf)
    elapsed_ms = (time.perf_counter() - start) * 1000

    # Collect functions defined inside the editor
    functions = {}
    for name, obj in namespace.items():
        if inspect.isfunction(obj) and obj.__code__.co_filename == "<playground>":
            functions[name] = obj

    return ExecutionResult(
        stdout=stdout_buf.getvalue(),
        stderr=stderr_buf.getvalue(),
        elapsed_ms=elapsed_ms,
        success=success,
        functions=functions,
    )


def call_user_function(func, args_text: str) -> tuple[bool, str, str]:
    """
    Calls a user-defined function using literal arguments.
    Example args_text: '"Alice", greeting="Hi"' or '10, 20'
    Returns: (success, printed_output, return_or_error_text)
    """
    try:
        call_ast = ast.parse(f"_fn({args_text})", mode="eval").body
        pos_args = [ast.literal_eval(arg) for arg in call_ast.args]
        kw_args = {}
        for kw in call_ast.keywords:
            if kw.arg is None:
                raise ValueError("**kwargs unpacking is not supported in the tester.")
            kw_args[kw.arg] = ast.literal_eval(kw.value)
    except Exception as exc:
        tip = (
            f"Invalid arguments: {exc}\n"
            'Tip: Use Python literals, e.g.: "Alice", 42, [1, 2, 3], key="value"'
        )
        return False, "", tip

    stdout_buf = io.StringIO()
    stderr_buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(stdout_buf), contextlib.redirect_stderr(stderr_buf):
            ret_val = func(*pos_args, **kw_args)
        printed = stdout_buf.getvalue()
        if stderr_buf.getvalue():
            printed += "\n" + stderr_buf.getvalue()
        return True, printed, repr(ret_val)
    except Exception:
        return False, stdout_buf.getvalue(), traceback.format_exc()
