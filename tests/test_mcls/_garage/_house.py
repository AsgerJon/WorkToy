"""
House takes cars, which are made after it.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from typing import Any

from worktoy.dispatch import overload
from worktoy.mcls import BaseMeta, BaseObject


class House(BaseObject):
  """Names each car as 'from ... import' would."""

  @overload(BaseMeta.WAIT['cars.Mercedes'])
  def park(self, car: Any) -> str:
    return 'Mercedes'

  @overload(BaseMeta.WAIT['_garage.cars.Volvo'])
  def park(self, car: Any) -> str:
    return 'Volvo'

  @overload(BaseMeta.WAIT['cars.Audi'])
  def park(self, car: Any) -> str:
    return 'Audi'
