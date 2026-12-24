"""
LateClassHook settles what waits for a class as the class is made.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from typing import TYPE_CHECKING

from .._late_registry import _LateRegistry
from . import AbstractSpaceHook

if TYPE_CHECKING:  # pragma: no cover, no mutate
  from typing import Any


class LateClassHook(AbstractSpaceHook):
  """
  A signature may name a class not made yet through the placeholder
  'SomeMeta.WAIT['Late']' gives. When the class is made, it must take
  the place of the placeholder in every signature naming it, in the
  waiting class and in every class built on it, before the class can
  have a single object, so no call is lost by waiting. A class whose
  own signatures name a placeholder must be known to it, to be settled
  later, or at once where the class waited for was made while the body
  still ran. And two class statements at a waited name running at once in
  two threads, both past the guard, must give one class and one refusal.

  Implementation
  --------------

  'newClassPhase' hands the new class to the registry of late classes,
  with its module and its late name, the name it goes by, which the
  metaclass says from the name, module, qualified name and class
  keywords of the class. The registry refuses it with
  'DuplicateLateClass' when another class matching a waited name was
  made since its guard passed, and with 'DuplicateSignature' when it
  would leave a class body with two functions at one signature. It notes
  the class with its module and late name, notes it with each placeholder
  its own signatures name, and settles each placeholder whose name
  matches it, read through a metaclass of its family: the class takes the
  place of the placeholder in the signatures of the waiting classes, and
  every dispatcher sharing them is compiled again at its next call.
  """

  def newClassPhase(self, cls: Any) -> Any:
    """
    The class just made settles what waits for it.

    Raises
    ------

    DuplicateLateClass
      Another class of a waited name was made while this one was.

    DuplicateSignature
      A body declares two functions at what is now one signature.
    """
    space = self.space
    mcls = space.getMetaclass()
    name = space.getClassName()
    module, qualname = cls.__module__, cls.__qualname__
    kwargs = space.getKwargs()
    lateNameOf = _LateRegistry.lateNameOf
    lateName = lateNameOf(mcls, module, name, qualname, **kwargs)
    _LateRegistry.noteClass(cls, module, lateName, space)
    return cls
