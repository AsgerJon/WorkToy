"""
WaitDesc is the descriptor behind 'WAIT' of 'BaseMeta', which stands in a
class body for a class made later.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from typing import TYPE_CHECKING

from ..waitaminute import TypeException, MissingVariable
from ._late_registry import _LateRegistry

if TYPE_CHECKING:  # pragma: no cover, no mutate
  from typing import Any, Optional, Self


class WaitDesc:
  """
  Classes may name each other: a method of 'QObject' takes a 'QThread',
  and 'QThread' is built on 'QObject', so one of the two is always made
  too soon for the signature of the other. A class body must be able to
  name a class not made yet, and to know which classes may come to stand
  there: those of one metaclass, which notices them being made.

    class QObject(BaseObject):

      @overload(BaseMeta.WAIT['QThread'])
      def moveToThread(self, thread: QThread) -> bool:
        ...

    class QThread(QObject):
      ...

  Implementation
  --------------

  'BaseMeta' holds the descriptor at 'WAIT', and a read gives it bound to
  the metaclass read through: 'BaseMeta' for 'BaseMeta.WAIT', a metaclass
  based on it for its own, and the metaclass of a class for a read through
  that class. A class is known by its module and its late name, the name
  it goes by, and a name in 'WAIT' matches a class when it ends with the
  whole late name, what comes before, if anything, being the module or a
  package holding it, whole or its end at a dot. 'WAIT['graph.Node']' thus
  names what 'from graph import Node' gives, whether 'graph' is a file or
  a package of one class per file. 'WAIT['Node']' matches the 'Node' of
  'graph' and that of 'shapes', 'WAIT['graph.Node']' the first alone, and
  a class going by 'Qt3DInput.Node' neither of the two first. 'WAIT[name]'
  gives the class the name matches, made by that metaclass or one based on
  it, and while there is none, a placeholder, the same for every 'WAIT' of
  the name through that metaclass. A signature naming the placeholder
  takes no call, since nothing is an instance of it; when the class is
  made, it takes the place of the placeholder in every signature naming
  it, in the waiting classes and the classes built on them. A box is
  refused with a placeholder as its field type, since only a signature is
  settled. From the first 'WAIT' on, the name belongs to one class of the
  family, and a second class matching it is refused with
  'DuplicateLateClass', and so is a 'WAIT' at a name that matches two
  classes already. One class body names a class made later one way: writing
  both 'WAIT['Node']' and 'WAIT['graph.Node']' is refused with
  'LateNameConflict' at the line of the second.

  Attributes
  ----------

  __wait_scope__ : type or None
    The metaclass a bound descriptor was read through.
  """

  __wait_scope__: Optional[type] = None

  def __get__(self, instance: Any, owner: type) -> Self:
    """
    The metaclass read through decides which classes may come to stand
    for a name, so it must be bound before the subscript.

    Returns
    -------

    WaitDesc
      A new descriptor bound to 'owner', the metaclass.
    """
    bound = object.__new__(type(self))
    object.__setattr__(bound, '__wait_scope__', owner)
    return bound

  def __getitem__(self, lateName: str) -> type:
    """
    'SomeMeta.WAIT['Late']' gives the class 'Late' of the family of
    'SomeMeta', or the placeholder standing for it until it is made.

    Parameters
    ----------

    lateName : str
      The name the class goes by, its late name, alone or after the file
      or the package it is imported from, as 'graph.Node'; see
      'BaseMeta.getLateName'.

    Returns
    -------

    type
      The class, or its placeholder.

    Raises
    ------

    TypeException
      'lateName' is not text.

    MissingVariable
      The descriptor was not read through a metaclass.

    DuplicateLateClass
      Two classes of the family have the name already.
    """
    if not isinstance(lateName, str):
      raise TypeException('lateName', lateName, str)
    scope = self.__wait_scope__
    if scope is None:
      raise MissingVariable(self, '__wait_scope__', type)
    return _LateRegistry.wait(scope, lateName)
