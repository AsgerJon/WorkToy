"""
_WaitingMeta builds the placeholder 'WAIT' gives for a class not made
yet.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from typing import TYPE_CHECKING

from ..core import MetaType
from ..waitaminute.meta import IllegalInstantiation

if TYPE_CHECKING:  # pragma: no cover, no mutate
  from typing import Any, Never, Optional, Self


class _WaitingMeta(MetaType, metaclass=MetaType):
  """
  'SomeMeta.WAIT['Late']', read while no class of that name is made,
  must give something a signature of '@overload' takes as a class, so
  that the signature, and an abstract requirement at it, is on record
  from the moment the class body ends. Until the class is made nothing
  can be an instance of it, so the stand-in must match nothing; and it
  must be one object for every 'WAIT' of the name, so that a subclass
  writing the same 'WAIT' writes the same signature.

  Implementation
  --------------

  The placeholder is a class of this metaclass, named as the class it
  stands for, the last part of a dotted name, so the label of a
  requirement at it reads as the real one will. It refuses to be called
  with 'IllegalInstantiation', no object is an instance of it, and no
  class but itself a subclass. It keeps the name as the 'WAIT' wrote it,
  the metaclass the 'WAIT' was read through, the class once it is made,
  and the classes whose signatures name it.

  Attributes
  ----------

  __stands_in__ : bool
    'True'. 'TypeSig.validateTypes' reads it off the class of a declared
    type and refuses the placeholder as the field type of a box, which
    nothing would put the class into.

  __late_name__ : str
    The name of the class waited for, as the 'WAIT' wrote it.

  __late_scope__ : type
    The metaclass the 'WAIT' was read through.

  __late_class__ : type or None
    The class, once it is made.

  __waiting_classes__ : list
    Weak references to the classes whose own signatures name the
    placeholder.

  __waiting_signatures__ : list
    Weak references to those signatures, which name it again when the
    class is refused after all.
  """

  #  Class Variables
  __stands_in__: bool = True

  #  Private Variables
  __late_name__: Optional[str] = None
  __late_scope__: Optional[type] = None
  __late_class__: Optional[type] = None
  __waiting_classes__: Optional[list] = None
  __waiting_signatures__: Optional[list] = None

  @classmethod
  def makePlaceholder(mcls, lateName: str, scope: type) -> Self:
    """
    The placeholder of one name, read through one metaclass.

    Parameters
    ----------

    lateName : str
      The name of the class waited for.

    scope : type
      The metaclass the 'WAIT' was read through.

    Returns
    -------

    _WaitingMeta
      A new placeholder class.
    """
    shortName = lateName.rpartition('.')[2]
    space = {'__module__': scope.__module__, '__qualname__': shortName}
    placeholder = mcls(shortName, (), space)
    type.__setattr__(placeholder, '__late_name__', lateName)
    type.__setattr__(placeholder, '__late_scope__', scope)
    type.__setattr__(placeholder, '__waiting_classes__', [])
    type.__setattr__(placeholder, '__waiting_signatures__', [])
    return placeholder

  def __call__(cls, *args, **kwargs) -> Never:
    """
    The placeholder stands for a class not made yet, of which there can
    be no object.

    Raises
    ------

    IllegalInstantiation
      Always.
    """
    raise IllegalInstantiation(cls)

  def __instancecheck__(cls, obj: Any) -> bool:
    return False

  def __subclasscheck__(cls, subclass: type) -> bool:
    return True if subclass is cls else False

  def __str__(cls) -> str:
    scopeName = cls.__late_scope__.__name__
    return """%s.WAIT['%s']""" % (scopeName, cls.__late_name__)

  __repr__ = __str__
