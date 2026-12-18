# SPDX-FileCopyrightText: 2026 BlackBird8018
# SPDX-License-Identifier: Apache-2.0

"""Load the pure modules without importing Home Assistant."""

import importlib
import importlib.util
import sys
import types
from pathlib import Path

PKG = Path(__file__).parent.parent / "custom_components" / "bottle_pilot"


def _load(name: str):
    spec = importlib.util.spec_from_file_location(f"bp_{name}", PKG / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[f"bp_{name}"] = module
    spec.loader.exec_module(module)
    return module


model = _load("model")
feeding = _load("feeding")
texts = _load("texts")


# modules with relative imports: a bare package around the folder, without
# running its __init__ (which needs Home Assistant)
_pure = types.ModuleType("bp_pure")
_pure.__path__ = [str(PKG)]
sys.modules["bp_pure"] = _pure
learning = importlib.import_module("bp_pure.learning")
