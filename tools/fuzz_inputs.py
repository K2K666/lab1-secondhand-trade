"""Hypothesis generation, shrinking and replay of invalid Unicode inputs."""
import argparse
import json
import sys
from pathlib import Path
from hypothesis import find, given, settings, strategies as st

parser = argparse.ArgumentParser()
parser.add_argument("--code", type=Path, default=Path("code"))
parser.add_argument("--output", type=Path)
parser.add_argument("--baseline", action="store_true")
args = parser.parse_args()
sys.path.insert(0, str(args.code.resolve()))
from campus_trade import accounts
from campus_trade.core import ApiError, text

def breaks(value, password=False):
    try:
        result = accounts._password(value, new=True) if password else text(value, "value")
        result.encode("utf-8")
    except ApiError:
        return False
    except UnicodeEncodeError:
        return True
    return False

config = settings(max_examples=1000, derandomize=True, database=None, deadline=None)
if args.baseline:
    scalar = st.integers(0, 0x10ffff).map(chr)
    cases = []
    for password in (False, True):
        strategy = scalar.map(lambda c: "abcdefgh" + c) if password else scalar
        example = find(strategy, lambda v: breaks(v, password), settings=config)
        cases.append({"target": "password" if password else "text", "input": example,
                      "exception": "UnicodeEncodeError", "reproduced": breaks(example, password)})
    result = {"tool": "Hypothesis", "mode": "baseline", "cases": cases,
              "note": "Unhandled exception at UTF-8 boundary; HTTP returns 500, process stays alive."}
else:
    @config
    @given(st.text(alphabet=st.integers(0, 0x10ffff).map(chr), max_size=140))
    def check(value):
        assert not breaks(value)
        assert not breaks(value, True)
    check()
    result = {"tool": "Hypothesis", "mode": "fixed", "examples": 1000, "passed": True,
              "replays": [{"input": "\ud800", "text_safe": not breaks("\ud800"),
                           "password_safe": not breaks("abcdefgh\ud800", True)}]}
if args.output:
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=True, indent=2), encoding="utf-8")
print(json.dumps(result, ensure_ascii=True, indent=2))
