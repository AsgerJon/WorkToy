"""
The '_garage' package is a small project of one class per file, whose
classes name each other through 'WAIT' by the package they are imported
from. 'parking' comes first, so the cars are made later.

- House
- cars
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from ._house import House
from . import cars
