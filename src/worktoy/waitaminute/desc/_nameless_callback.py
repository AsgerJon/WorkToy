"""
NamelessCallback is raised when a callback decorator of a descriptor
receives a function without a name of its own, or one the class holds under
another name.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from typing import TYPE_CHECKING

from ...utilities import textFmt
from .. import WorkToyException

if TYPE_CHECKING:  # pragma: no cover, no mutate
  from typing import Any


class NamelessCallback(WorkToyException, SyntaxError):
  """
  NamelessCallback is raised when a callback decorator of a descriptor,
  one of the notification decorators of 'BaseDescriptor' or the accessor
  decorators of 'Field', receives a function without a name of its own:
  a lambda, whose name is '<lambda>', also under '@classmethod' or
  '@staticmethod'. A callable with no function to look up by name at
  all, such as a 'functools.partial', is refused before its name is read,
  with 'TypeException'. The descriptor records only the
  name, and looks the callback up by it on the class of the instance at
  each access, so a subclass can override it by redefining the name. A
  nameless function could never be found that way, and the first access
  used to fail with 'MissingVariable' naming '<lambda>'. The class body
  fails at the decorator instead. A private function, its name starting
  with two underscores, is refused the same way when its qualified name
  names no class to mangle the name with, as for one made inside another
  function.

  A name may be lost on the way as well: a decorator written below the
  callback decorator that does not keep the name of its function, as one
  without 'functools.wraps', hands on a function going by the name of its
  own wrapper. The class holds the callback under the name of the body, and
  nothing at that of the wrapper, so it is refused as the descriptor is
  placed. It subclasses 'SyntaxError', as the other
  refusals of a class-body line do.

  Attributes
  ----------
  desc : Any
    The descriptor whose decorator refused the callback.
  role : str
    The name of the decorator, such as 'onSet' or 'GET'.
  callback : Any
    The callback that was refused, or, for one the class holds under
    another name, the name recorded, a 'str'.
  """

  __slots__ = ('desc', 'role', 'callback')

  def __init__(self, desc: Any, role: str, callback: Any) -> None:
    self.desc = desc
    self.role = role
    self.callback = callback
    SyntaxError.__init__(self, )
    #  The traceback of a 'SyntaxError' shows 'msg' rather than 'str()'.
    self.msg = str(self)

  def __str__(self) -> str:
    descName = type(self.desc).__name__
    if isinstance(self.callback, str):
      #  This branch is reached by the following:
      #  - The descriptor is placed on a class that holds the callback
      #    under another name than the one its decorator recorded
      owner = getattr(self.desc, '__field_owner__', None)
      ownerName = getattr(owner, '__name__', 'object')
      fieldName = getattr(self.desc, '__field_name__', None) or 'object'
      spec = """The '%s' decorator of the '%s' at '%s.%s' recorded its
      callback under the name '%s', which '%s' does not hold. A callback is
      looked up by name on the class of the instance."""
      rule = """A decorator written below '%s' that does not keep the name
      of its function, as one without 'functools.wraps', leaves such a
      name."""
      names = (
        self.role, descName, ownerName, fieldName, self.callback, ownerName,
      )
      return textFmt(spec % names, rule % self.role)
    spec = """The '%s' decorator of the '%s' descriptor received '%s',
    which has no name of its own. A callback is looked up by name on the
    class of the instance, so it must be defined with 'def' under the
    name it is to be found by."""
    callbackName = getattr(self.callback, '__name__', None)
    callbackStr = callbackName or repr(self.callback)
    return textFmt(spec % (self.role, descName, callbackStr))

  __repr__ = __str__
