"""
Moody refuses the classes based on it that ask for it.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from typing import TYPE_CHECKING

from worktoy.mcls import BaseObject

if TYPE_CHECKING:  # pragma: no cover, no mutate
  from typing import Any


class Moody(BaseObject):
  """Refuses the classes based on it that say so with a class keyword: in
  '__class_init__' for 'fails='init'', in '__subclasshook__' for
  'fails='hook''. Every class refused is kept in 'refused'."""

  refused = []

  @classmethod
  def __class_init__(
      cls,
      name: str,
      bases: tuple,
      space: Any,
      **kwargs,
  ) -> None:
    if kwargs.get('fails', '') == 'init':
      Moody.refused.append(cls)
      raise ValueError('refused by __class_init__')

  @classmethod
  def __subclasshook__(cls, sub: type) -> object:
    if sub.__keyword_arguments__.get('fails', '') == 'hook':
      Moody.refused.append(sub)
      raise ValueError('refused by __subclasshook__')
    return NotImplemented
