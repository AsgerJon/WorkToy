"""
_CallMemory remembers which function of a dispatcher takes a call, by the
classes of its arguments.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

import weakref
from types import FunctionType
from typing import TYPE_CHECKING

from ..core.sentinels import METACALL

if TYPE_CHECKING:  # pragma: no cover, no mutate
  from typing import Any, Callable, Optional, Union

  Key = Union[int, tuple]


class _CallMemory:
  """
  A call passing exactly the classes a signature declares is found by one
  lookup. A call passing a subclass of one, as most calls of a library of
  many classes do, has to be searched for through 'isinstance', and the
  search ends the same way for every object of that class. Its answer must
  be worked out once and then found by a lookup too. It may be remembered
  only where the classes of the arguments alone decide it, and must be
  forgotten when a class changes what it is based on.

  Implementation
  --------------

  'known' maps the classes of a call to the function taking it. It begins
  with the exact signatures, 'exact', and 'noteHit' adds what a search
  found. 'missed' holds the classes of the calls no function takes without
  a cast, so that such a call goes to the casts at once, which look at the
  value each time. A class is known by its 'id', which hashes faster than
  a worktoy class. An 'id' is unique only while its class is alive, so a
  weak reference to each remembered class empties the memory as the class
  goes; the classes of the exact signatures are held by the signatures.

  Nothing is remembered where a declared class has an instance check of
  its own, as a base class of Python's 'abc', an enumeration or a class
  writing '__class_instancecheck__' has, nor for an argument whose class
  answers '__class__' with another class, as a proxy does. 'forgetAll'
  empties every memory; 'AbstractMetaclass' calls it when the bases or the
  instance check of one of its classes are written anew. A plain Python
  class given other bases while the program runs is not noticed, as
  'functools.singledispatch' does not notice it.

  Attributes
  ----------

  known : dict
    From the classes of a call to the function taking it. Changed in
    place, since the dispatch function holds it.

  missed : set
    The classes of the calls that no function takes without a cast.

  room : int
    How many calls are remembered of either sort beyond the exact ones,
    so a program making classes without end does not fill the memory.
  """

  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
  #  NAMESPACE  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #

  #  Class Variables
  __memories__ = weakref.WeakSet()
  room: int = 512

  #  Private Variables
  #  Whether the classes of the arguments alone decide, once asked
  __plain_checks__: Optional[bool] = None

  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
  #  STATIC METHODS   # # # # # # # # # # # # # # # # # # # # # # # # # # # #
  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #

  @staticmethod
  def keyOf(types: tuple) -> Key:
    """
    Most calls pass one argument, and its class alone makes the fastest
    key.

    Parameters
    ----------

    types : tuple
      The classes of the arguments of a call, the receiver left out.

    Returns
    -------

    int or tuple
      The 'id' of a lone class, else the tuple of the 'id' of each.
    """
    if len(types) == 1:
      return id(types[0])
    return (*map(id, types),)

  @staticmethod
  def _checksPlainly(declared: type) -> bool:
    """
    'isinstance' asks the class of an object alone, unless the metaclass of
    the declared class writes '__instancecheck__'.

    Implementation
    --------------

    Every '__instancecheck__' along the resolution order of the metaclass
    must be that of 'type' or that of 'AbstractMetaclass', known by its
    marker, since this package loads before the one that holds it. The
    latter hands on to 'type' while '__class_instancecheck__' of the class
    is 'METACALL'.

    Parameters
    ----------

    declared : type
      A class of a signature.

    Returns
    -------

    bool
      Whether the class of an object alone decides.
    """
    for klass in type(declared).__mro__:
      if klass is type or '__instancecheck__' not in klass.__dict__:
        continue
      if '__abstract_metaclass__' not in klass.__dict__:
        return False
      if declared.__class_instancecheck__ is not METACALL:
        return False
    return True

  @staticmethod
  def _answersPlainly(arg: Any) -> bool:
    """
    'isinstance' also believes what an object answers at '__class__', by
    which a proxy passes for the object behind it. Such an answer may
    differ between two objects of one class.

    Parameters
    ----------

    arg : Any
      An argument of a call.

    Returns
    -------

    bool
      Whether '__class__' gives the class of every object of this class.
    """
    type_ = type(arg)
    #  'object' is last in every order, and answers plainly.
    for klass in type_.__mro__[:-1]:
      held = klass.__dict__
      if '__class__' in held:
        return False
      if '__getattribute__' in held:
        if isinstance(held['__getattribute__'], FunctionType):
          return False
    #  A type written in C, as a proxy of 'weakref', may answer for another
    #  object with nothing in its dictionary to tell.
    return True if arg.__class__ is type_ else False

  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
  #  GETTERS  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #

  def _mayRemember(self, args: tuple) -> bool:
    if self.__plain_checks__ is None:
      checks = [self._checksPlainly(type_) for type_ in self.declared]
      self.__plain_checks__ = all(checks)
    if not self.__plain_checks__:
      return False
    return all([self._answersPlainly(arg) for arg in args])

  def isMissed(self, args: tuple) -> bool:
    if not self.missed:
      return False
    return self.keyOf((*map(type, args),)) in self.missed

  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
  #  SETTERS  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #

  def _watch(self, args: tuple) -> Key:
    types = (*map(type, args),)
    for type_ in types:
      self.watched.append(weakref.ref(type_, self.forget))
    return self.keyOf(types)

  def noteHit(self, args: tuple, func: Callable) -> None:
    """
    A search found the function taking the call of 'args' as they are.

    Parameters
    ----------

    args : tuple
      The arguments of the call, the receiver left out.

    func : Callable
      The function taking them.
    """
    if len(self.known) - len(self.exact) >= self.room:
      return
    if self._mayRemember(args):
      self.known[self._watch(args)] = func

  def noteMiss(self, args: tuple) -> None:
    """
    A search found no function taking the call of 'args' without a cast.

    Parameters
    ----------

    args : tuple
      The arguments of the call, the receiver left out.
    """
    if len(self.missed) >= self.room:
      return
    if self._mayRemember(args):
      self.missed.add(self._watch(args))

  def forget(self, _: Any = None) -> None:
    """
    Everything but the exact signatures is forgotten, and worked out anew
    at the next calls. Called as well as a remembered class goes, with the
    weak reference to it.
    """
    self.known.clear()
    self.missed.clear()
    del self.watched[:]
    self.__plain_checks__ = None
    self.known.update(self.exact)

  @classmethod
  def forgetAll(cls) -> None:
    for memory in [*cls.__memories__]:
      memory.forget()

  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
  #  CONSTRUCTORS   # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #

  def __init__(self, exact: dict, declared: tuple) -> None:
    """
    Parameters
    ----------

    exact : dict
      From the classes of each exact signature, as a tuple, to the
      function taking such a call.

    declared : tuple
      Every class a signature of the dispatcher names.
    """
    self.exact = {self.keyOf(key): func for key, func in exact.items()}
    self.declared = declared
    self.known = {**self.exact}
    self.missed = set()
    self.watched = []
    self.__memories__.add(self)
