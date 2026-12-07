"""Minimal offline stand-in for Streamlit, enough to run app.py's form pages in a test.
Inputs are given by widget label; forms listed in `submit` are treated as submitted."""
import contextlib
import runpy
import sys
import types
from pathlib import Path

APP = Path(__file__).resolve().parent.parent / "app.py"


class Rerun(Exception):
    """Raised by st.rerun(), like the real one, to stop the script."""


class FakeStreamlit(types.ModuleType):
    def __init__(self, page, inputs=None, submit=()):
        super().__init__("streamlit")
        self.inputs, self.submit = dict(inputs or {}), set(submit)
        self.widgets = {}   # label -> keyword arguments the app passed
        self.messages = []  # text shown with st.info / st.error
        self._form = None
        self.session_state = {}
        self.sidebar = types.SimpleNamespace(
            title=lambda *a, **k: None, caption=lambda *a, **k: None,
            radio=lambda label, options: page, button=lambda *a, **k: False)

    # layout / output
    def set_page_config(self, **k): pass
    def title(self, *a, **k): pass
    def subheader(self, *a, **k): pass
    def caption(self, *a, **k): pass
    def dataframe(self, *a, **k): pass
    def info(self, text): self.messages.append(text)
    def error(self, text): self.messages.append(text)
    def columns(self, n): return [contextlib.nullcontext() for _ in range(n)]
    def rerun(self): raise Rerun()
    def stop(self): raise Rerun()

    @contextlib.contextmanager
    def form(self, key, clear_on_submit=False):
        self._form = key
        yield
        self._form = None

    # widgets
    def text_input(self, label, **k):
        self.widgets[label] = k
        return self.inputs.get(label, "")

    def number_input(self, label, **k):
        self.widgets[label] = k
        return self.inputs.get(label, k.get("value", k.get("min_value", 0)))

    def form_submit_button(self, label):
        return self._form in self.submit


def run_app(page, inputs=None, submit=()):
    """Run app.py once against the fake. Returns the fake so tests can inspect it."""
    st = FakeStreamlit(page, inputs, submit)
    old = sys.modules.get("streamlit")
    sys.modules["streamlit"] = st
    try:
        runpy.run_path(str(APP), run_name="__main__")
    except Rerun:
        pass
    finally:
        if old is None:
            sys.modules.pop("streamlit", None)
        else:
            sys.modules["streamlit"] = old
    return st
