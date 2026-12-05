import importlib.util
from pathlib import Path
_p = Path(__file__).resolve().parents[2] / "tools" / "job-ep04-anh.py"
_s = importlib.util.spec_from_file_location("j4", _p); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m)
SHOTS = _m.SHOTS
SHOTS = [(i, c, "[A] raises both hands in the middle calming [B] and [C], who glare at each other across him, in " + _m.DIN + ". Nobody holds hands.") if i == "s4f" else (i, c, d) for i, c, d in SHOTS]
