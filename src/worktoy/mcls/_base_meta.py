"""
BaseMeta is the metaclass that wires up the overload protocol.
"""
#  Apache-2.0 license
#  Copyright (c) 2025-2026 Asger Jon Vistisen
from __future__ import annotations

from typing import TYPE_CHECKING

from ..waitaminute import TypeException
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
  is waited for and what came, 'getWaitingAt' what the signatures of one
  overloaded name of a class still wait for, and 'getLateName' the name
  a class goes by.

  Attributes
  ----------

  WAIT : WaitDesc
    Stands in a signature of '@overload' for a class made later.
  """

  WAIT = WaitDesc()

  @classmethod
  def __prepare__(mcls, name_: str, bases_: Types, **kwargs) -> BSpace:
    return BSpace(mcls, name_, bases_, **kwargs)

  def __init__(
      cls,
      name_: str,
      bases_: Types,
      space_: BSpace,
      **kwargs,
  ) -> None:
    """
    By the time '__class_init__' of a class and '__subclasshook__' of its
    bases run, the class has taken the place of the placeholders that
    waited for it. Where one of them refuses the class by raising, there
    is no such class, and what waited for it must wait again.

    Implementation
    --------------

    The class is handed on to 'AbstractMetaclass.__init__', which runs
    both. Whatever that raises goes through once '_LateRegistry.withdraw'
    has taken the class back.

    Parameters
    ----------

    name_ : str
      The name of the class.

    bases_ : Types
      A 'tuple[type, ...]' of the bases of the class statement.

    space_ : BSpace
      The namespace of the class body, or a plain dictionary.

    **kwargs
      The class keywords.
    """
    try:
      super().__init__(name_, bases_, space_, **kwargs)
    except BaseException:
      _LateRegistry.withdraw(cls)
      raise

  @classmethod
  def getLateName(
      mcls,
      name_: str,
      module_: str,
      qualname_: str,
      **kwargs,
  ) -> str:
    """
    A 'WAIT' finds a class by its module and the name it goes by, its
    late name, as 'graph.Node' names what 'from graph import Node' gives,
    and a dotted name in the 'WAIT' tells apart two packages that each
    have a class of one name. A library whose classes go by names its
    modules do not spell, as a class of a C++ namespace,
    'Qt3DCore.QEntity', kept in the file 'Qt3DCore/_q_entity.py', says
    here which name each goes by. A name in a 'WAIT' matches a class by
    the whole late name, so 'WAIT['QEntity']' never matches the class
    going by 'Qt3DCore.QEntity', and a class 'QEntity' of another module
    may be made beside it. It is
    asked as the body binds '__qualname__', which Python does right after
    '__module__' and before any line of the body, so that a second class
    statement at a waited name is refused before its body runs; what it
    has then is the class statement line, the module and the qualified
    name.

    Parameters
    ----------

    name_ : str
      The name of the class statement.

    module_ : str
      The module of the class, as the body binds it at '__module__'.

    qualname_ : str
      The qualified name of the class, as the body binds it at
      '__qualname__'.

    **kwargs
      The keywords of the class statement. An override calling its
      parameter 'name' refuses a class keyword of that name.

    Returns
    -------

    str
      The name the class goes by: the name of the statement.
    """
    return name_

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

  def getWaitingAt(cls, name: str) -> tuple[str, ...]:
    """
    A call may meet an overloaded name whose signatures still wait for
    classes not made yet, and a library making its classes on demand
    needs to know which, to make them and try the call again, as from
    the fallback of the name. The answer must be what the dispatcher of
    the class holds at the name, the inherited signatures included,
    since an inherited signature waiting for a class takes no call
    either.

    Implementation
    --------------

    Called on a class, as 'SomeClass.getWaitingAt('take')'. The
    namespace that built the class gathers the concrete, flexible and
    variadic signatures of the name as for its dispatcher, the body's
    own first, and the placeholders among their entries, the inner
    class of an 'ARGS' included, give their names as each 'WAIT' wrote
    them, each once. A name the body defines plainly, or that the class
    does not overload, waits for nothing.

    Parameters
    ----------

    name : str
      The overloaded name.

    Returns
    -------

    tuple[str, ...]
      The names waited for, as the 'WAIT' of each wrote it.

    Raises
    ------

    TypeException
      'name' is not text.
    """
    if not isinstance(name, str):
      raise TypeException('name', name, str)
    space = type.__getattribute__(cls, '__namespace__')
    return _LateRegistry.waitingAt(space, name)
