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
  from typing import Any


class LateClassGuard(AbstractSpaceHook):
  """
  'SomeMeta.WAIT['graph.Node']' stands for the one class made by
  'SomeMeta' or a metaclass based on it that the name matches: by the
  whole name the class goes by, its late name, and its module or a package
  holding it. A second class statement matching the name would leave it
  unknown which class is meant, and must fail at its line, before its body
  runs, whichever metaclass of the family makes it, a metaclass writing a
  '__prepare__' of its own included. Which package the class is in, and
  under which qualified name, decide whether it matches, and both are
  known only once the body has begun.

  Implementation
  --------------

  'setItemPhase' waits for the binding of '__qualname__', which Python
  makes in every class body right after '__module__', before any line
  of it, and which 'ReservedNamespaceHook' lets through once. It reads
  the module the namespace holds by then and the late name the
  metaclass gives the class, from its name, module, qualified name and
  class keywords (see 'BaseMeta.getLateName'), and refuses the class
  statement with 'DuplicateLateClass' when a 'WAIT' names a name that
  matches the class and the family has a class matching it already. A
  namespace holding no '__module__' by then, as one filled by hand, is
  left to 'LateClassHook', which makes the same check as the class is
  created. It claims nothing. A class statement that fails in the body
  leaves the name free, since no class is made, and so does one that
  '__class_init__' or a '__subclasshook__' of a base refuses, since
  'BaseMeta.__init__' then withdraws the class. A class that the
  '__init__' of a metaclass based on 'BaseMeta' refuses after handing on
  keeps the name.
  """

  def setItemPhase(self, key: str, val: Any, old: Any = None, ) -> bool:
    """
    The class statement must fail before its body runs, as soon as its
    module and qualified name are known.

    Returns
    -------

    bool
      'False', so the namespace stores the binding.

    Raises
    ------

    DuplicateLateClass
      A 'WAIT' names a name that matches the class, and the family has
      a class matching it.
    """
    if key != '__qualname__':
      return False
    space = self.space
    if not dict.__contains__(space, '__module__'):
      #  This branch is reached by the following:
      #  - A namespace filled by hand, binding '__qualname__' first
      return False
    module = dict.__getitem__(space, '__module__')
    mcls = space.getMetaclass()
    name = space.getClassName()
    kwargs = space.getKwargs()
    lateName = _LateRegistry.lateNameOf(mcls, module, name, val, **kwargs)
    _LateRegistry.guard(mcls, module, lateName)
    return False
