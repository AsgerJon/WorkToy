"""
BaseObject is the standard entry point for using the worktoy library.
"""
#  Apache-2.0 license
#  Copyright (c) 2025-2026 Asger Jon Vistisen
from __future__ import annotations

from . import BaseMeta
from ..core import Object
from ..utilities import textFmt


class BaseObject(Object, metaclass=BaseMeta):
  """
  A class built with worktoy needs a base that gives it everything at
  once: overloads declared with '@overload', a class body checked for
  misspelled dunders and rebound reserved names, the class-level hooks
  of 'AbstractMetaclass', and the descriptor protocol of 'Object' for
  when an instance is placed in another class body. Arguments given to
  a class that has no initializer must still fail, as they do for a
  plain class, and a base listed after it, such as 'threading.Thread',
  must be initialized as in a plain class. Arguments must never be lost
  without a word, as those of an exception or a 'dict' would be, which
  is left empty when it is initialized without any.

  Implementation
  --------------

  'BaseObject' is an 'Object' built by 'BaseMeta'. Its '__init__' passes
  the arguments to 'Object.__init__', which keeps them and calls the next
  '__init__' along the resolution order without them. A base whose
  '__init__' requires arguments is therefore listed before 'BaseObject'.
  Arguments given to a class that has no '__init__' ahead of 'BaseObject'
  are refused with 'TypeError' in two cases. Where no class along the
  resolution order writes '__new__', nothing has taken them, and the words
  are Python's own, 'Point() takes no arguments'. Where a base listed
  after 'BaseObject' has both a '__new__' that took them and an '__init__'
  that would be called without them, as 'Exception', 'dict' and 'list'
  have, the words name that base. A base with no '__init__' of its own, as
  'int' or 'str', has taken them in '__new__' and keeps them.

  Like every class built by 'AbstractMetaclass', a subclass is reported
  by 'collections.abc' as an 'Iterable', 'Iterator', 'Sized',
  'Container' and 'Collection', whether or not it defines
  '__class_iter__' or '__class_len__'. That report is wrong, and the
  fault is with 'collections.abc', whose checks look only at the
  metaclass and leave a class no way to answer for itself; see
  'AbstractMetaclass'. 'iter(cls)' and 'len(cls)' are the reliable
  tests.
  """

  def __init__(self, *args, **kwargs) -> None:
    if args or kwargs:
      #  Most objects are made without arguments, and none can then be lost.
      cls = type(self)
      ownInit = cls.__init__ is not BaseObject.__init__
      ownNew = cls.__new__ is not object.__new__
      if not (ownInit or ownNew):
        infoSpec = """%s() takes no arguments"""
        raise TypeError(infoSpec % cls.__name__)
      if not ownInit:
        self._refuseVanishing()
    Object.__init__(self, *args, **kwargs)

  def _refuseVanishing(self) -> None:
    """
    The arguments of a class writing no '__init__' may have been taken by
    the '__new__' of a base listed after 'BaseObject'. Such a base is
    left empty when its '__init__' is called without any, and the author
    of the class must then be told to list it first.

    Implementation
    --------------

    A class ahead of 'BaseObject' writing '__new__' takes the arguments
    itself, and nothing is refused. Otherwise the first class behind
    'Object' is named that has both a '__new__' and an '__init__' other
    than those of 'object', which is the base as the class statement
    writes it, 'Exception' rather than the 'BaseException' it inherits
    from. A class that has an '__init__' alone, as a mixin or
    'threading.Thread', never took the arguments, and is passed over.

    Raises
    ------

    TypeError
      A base behind 'Object' would be initialized without the arguments.
    """
    cls = type(self)
    order = cls.__mro__
    for base in order[:order.index(BaseObject)]:
      if '__new__' in base.__dict__:
        return
    for base in order[order.index(Object):]:
      if base.__new__ is object.__new__:
        #  This branch is reached by the following:
        #  - 'Object' itself, and every base that takes no arguments as
        #    its object is made
        continue
      if base.__init__ is not object.__init__:
        infoSpec = """%s() takes no arguments: its base '%s' is listed
        after 'BaseObject' and would be initialized without them. List
        '%s' before 'BaseObject', and it receives them."""
        names = (cls.__name__, base.__name__, base.__name__)
        raise TypeError(textFmt(infoSpec % names))
