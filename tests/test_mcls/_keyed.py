"""
Keyed takes the class keywords a metaclass has parameters for.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:  # pragma: no cover, no mutate
  from typing import Optional


class Keyed:
  """A plain base whose '__init_subclass__' takes the five keywords that
  are also what a metaclass calls the arguments of its own methods."""

  received: dict = {}

  def __init_subclass__(
      cls,
      name: Optional[str] = None,
      bases: Optional[str] = None,
      space: Optional[str] = None,
      module: Optional[str] = None,
      qualname: Optional[str] = None,
      **kwargs,
  ) -> None:
    super().__init_subclass__(**kwargs)
    given = dict(
        name=name, bases=bases, space=space, module=module,
        qualname=qualname,
    )
    cls.received = {k: v for k, v in given.items() if v is not None}
