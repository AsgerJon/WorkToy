"""
The 'cars' package holds one car per file, one of them in a package of
its own.

- Mercedes
- Volvo
- Audi
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from ._mercedes import Mercedes
from ._volvo import Volvo
from .german._audi import Audi
