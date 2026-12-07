"""
LateClassGuard refuses a second class at a name some 'WAIT' names.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from typing import TYPE_CHECKING

from .._late_registry import _LateRegistry
from . import AbstractSpaceHook

if TYPE_CHECKING:  # pragma: no cover, no mutate
  from .. import AbstractNamespace as ASpace


class LateClassGuard(AbstractSpaceHook):
  """
  'SomeMeta.WAIT['Late']' stands for the one class of that name made by
  'SomeMeta' or a metaclass based on it. A second class statement at the
  name would leave it unknown which class is meant, and must fail at its
  line, before its body runs, whichever metaclass of the family makes
  it, a metaclass writing a '__prepare__' of its own included.

  Implementation
  --------------

  'preparePhase' runs as the namespace is made, inside '__prepare__' of
  every metaclass whose namespace is based on 'BaseSpace', and refuses
  the class statement with 'DuplicateLateClass' when a 'WAIT' named the
  name and the family has a class of it already. The name is the one the
  metaclass says the class goes by, from its name and class keywords;
  see 'BaseMeta.getLateName'. A class statement that fails later leaves
  the name free.
  """

  def preparePhase(self, space: ASpace) -> None:
    """
    The class statement must fail before its body runs.

    Raises
    ------

    DuplicateLateClass
      A 'WAIT' named the name, and the family has a class of it.
    """
    mcls = space.getMetaclass()
    name = space.getClassName()
    kwargs = space.getKwargs()
    lateName = _LateRegistry.lateNameOf(mcls, name, **kwargs)
    _LateRegistry.guard(mcls, lateName)
