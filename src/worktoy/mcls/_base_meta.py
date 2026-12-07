"""
BaseMeta is the metaclass that wires up the overload protocol.
"""
#  Apache-2.0 license
#  Copyright (c) 2025-2026 Asger Jon Vistisen
from __future__ import annotations

from typing import TYPE_CHECKING

from . import AbstractMetaclass
from . import BaseSpace as BSpace
from ._late_registry import _LateRegistry
from ._wait_desc import WaitDesc

if TYPE_CHECKING:  # pragma: no cover, no mutate
  from typing import TypeAlias

  Types: TypeAlias = tuple[type, ...]


class BaseMeta(AbstractMetaclass):
  """
  A class using '@overload' needs a metaclass whose namespace gathers the
  declarations and builds the dispatchers, on top of everything
  'AbstractMetaclass' does. A project writing a metaclass of its own
  with overloading needs a metaclass to build on. A signature may need
  to name a class made later, and the metaclass must notice that class
  being made.

  Implementation
  --------------

  'BaseMeta' is 'AbstractMetaclass' with 'BaseSpace' as the namespace.
  'BaseObject' uses it. A metaclass with a namespace of its own
  subclasses 'BaseMeta' and returns an instance of a 'BaseSpace'
  subclass from '__prepare__'. 'WAIT[name]' gives the class of the name
  made by this metaclass or one based on it, or a placeholder for it
  until it is made; see 'WaitDesc'. 'getWaiting' and 'getLates' tell what
  is waited for and what came, and 'getLateName' the name a class goes
  by.

  Attributes
  ----------

  WAIT : WaitDesc
    Stands in a class body for a class made later.
  """

  WAIT = WaitDesc()

  @classmethod
  def __prepare__(mcls, name: str, bases: Types, **kwargs) -> BSpace:
    return BSpace(mcls, name, bases, **kwargs)

  @classmethod
  def getLateName(mcls, name: str, **kwargs) -> str:
    """
    A 'WAIT' finds a class by its full path, its module and the name it
    goes by joined by a dot, as 'graph.Node', and a dotted name in the
    'WAIT' tells apart two packages that each have a class of one name.
    The name must be known from the class statement line, its name and
    class keywords, since a second class statement at a waited name is
    refused as its body binds '__module__', before any line of it runs.
    A metaclass whose classes share a name within one module, as two
    parts of a library made in one file may, says here which name each
    goes by.

    Parameters
    ----------

    name : str
      The name of the class statement.

    **kwargs
      The keywords of the class statement.

    Returns
    -------

    str
      The name the class goes by: the name of the statement.
    """
    return name

  @classmethod
  def getWaiting(mcls) -> tuple[str, ...]:
    """
    A program that imported every class it has may ask whether a 'WAIT'
    names a class that never came.

    Returns
    -------

    tuple[str, ...]
      The names waited for, through this metaclass or one based on it,
      whose class is not made.
    """
    return _LateRegistry.getWaiting(mcls)

  @classmethod
  def getLates(mcls) -> tuple[type, ...]:
    """
    The classes that were waited for and have come.

    Returns
    -------

    tuple[type, ...]
      The classes made after a 'WAIT', through this metaclass or one
      based on it, named them.
    """
    return _LateRegistry.getLates(mcls)
