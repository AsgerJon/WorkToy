"""
_LateRegistry keeps, for the whole process, which names 'WAIT' waits
for and which classes of 'BaseMeta' have them.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

import threading
import weakref
from typing import TYPE_CHECKING

from ..core.sentinels import ARGS
from ..dispatch import Dispatcher
from ..waitaminute.meta import DuplicateLateClass
from ._waiting_meta import _WaitingMeta

if TYPE_CHECKING:  # pragma: no cover, no mutate
  from typing import Any

  from ..dispatch import TypeSig


class _LateRegistry:
  """
  A 'WAIT' read in one class body is settled by a class made later,
  perhaps in another file and in another thread, so what is waited for
  and what is made must be known to the whole process, not to one
  namespace or one thread. Every step that reads and changes it must be
  whole: two class statements at one waited name running at once must
  give one class and one refusal. Two packages may each have a class of
  one name, and a 'WAIT' must be able to tell them apart.

  Implementation
  --------------

  A class is known by its module and its late name, the name it goes
  by, which may itself be dotted, as 'Qt3DInput.QMouseEvent' for a
  class of a C++ namespace. A name in 'WAIT' matches a class when it
  ends with the whole late name, and what comes before, if anything, is
  the end of the module at a dot. So for a class 'Node' of the module
  'pkg.graph', 'Node', 'graph.Node' and 'pkg.graph.Node' match, and
  'apes.Node' does not; and 'QMouseEvent' matches the class of 'QtGui'
  going by that name, never the one going by 'Qt3DInput.QMouseEvent'.
  Class-level tables, read and changed under one re-entrant lock, each
  keyed by the last part of a name: the classes made by a metaclass
  based on 'BaseMeta', held by weak reference with their modules and
  late names; the names waited for, each with the metaclass its 'WAIT'
  was read through; and the placeholders, one for each name and
  metaclass while no class of the name is made. A class belongs to the
  family of a metaclass when it is an instance of it, which covers the
  metaclasses based on it.
  """

  __lock__ = threading.RLock()
  __made_classes__: dict = dict()
  __waiting_names__: dict = dict()
  __placeholders__: dict = dict()

  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
  #  GETTERS  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #

  @staticmethod
  def lateNameOf(
      mcls: type,
      module: str,
      name: str,
      qualname: str,
      **kwargs,
  ) -> str:
    """
    The late name of a class, the name it goes by: what its metaclass
    says from the name, the module, the qualified name and the class
    keywords, or the name of the statement for a metaclass that says
    nothing, as one not based on 'BaseMeta'.
    """
    try:
      getLateName = type.__getattribute__(mcls, 'getLateName')
    except AttributeError:
      #  This branch is reached by the following:
      #  - A namespace of 'BaseSpace' made for a metaclass not based on
      #    'BaseMeta', by hand
      return name
    return getLateName(name, module, qualname, **kwargs)

  @staticmethod
  def _lastOf(lateName: str) -> str:
    return lateName.rpartition('.')[2]

  @staticmethod
  def _matches(module: str, lateName: str, name: str) -> bool:
    """
    Whether the name of a 'WAIT' matches the class of 'module' going by
    'lateName': the name is the late name, or ends with it after a dot,
    what comes before being the module or the end of it after a dot.
    """
    if name == lateName:
      return True
    tail = '.%s' % lateName
    if not name.endswith(tail):
      return False
    prefix = name[:len(name) - len(tail)]
    if module == prefix:
      return True
    return True if module.endswith('.%s' % prefix) else False

  @classmethod
  def _madeIn(cls, scope: type, name: str) -> tuple:
    out = []
    made = cls.__made_classes__.get(cls._lastOf(name), ())
    for ref, module, lateName in made:
      newClass = ref()
      if newClass is None or not isinstance(newClass, scope):
        continue
      if cls._matches(module, lateName, name):
        out.append(newClass)
    return (*out,)

  @classmethod
  def getWaiting(cls, scope: type) -> tuple:
    """
    The names waited for, through 'scope' or a metaclass based on it,
    whose class is not made, each as its 'WAIT' wrote it.
    """
    out = []
    with cls.__lock__:
      for placeholders in cls.__placeholders__.values():
        for placeholder in placeholders:
          if placeholder.__late_class__ is not None:
            continue
          if not issubclass(placeholder.__late_scope__, scope):
            continue
          if placeholder.__late_name__ not in out:
            out.append(placeholder.__late_name__)
    return (*out,)

  @classmethod
  def getLates(cls, scope: type) -> tuple:
    """
    The classes that were waited for, through 'scope' or a metaclass
    based on it, and are made.
    """
    out = []
    with cls.__lock__:
      for placeholders in cls.__placeholders__.values():
        for placeholder in placeholders:
          late = placeholder.__late_class__
          if late is None or late in out:
            continue
          if issubclass(placeholder.__late_scope__, scope):
            out.append(late)
    return (*out,)

  @classmethod
  def waitingAt(cls, space: Any, name: str) -> tuple:
    """
    The names the signatures of 'name' still wait for, in the class whose
    body 'space' holds, as its dispatcher answers the name: its own
    signatures and the inherited ones, none where the body defines the
    name plainly. A signature whose class is made holds the class, and
    no placeholder, by then.
    """
    if dict.__contains__(space, name):
      #  This branch is reached by the following:
      #  - The body defines the name plainly, which hides the inherited
      #    overloads, as 'LoadSpaceHook' builds no dispatcher there
      return ()
    gathered = (
      *space.collectOverloads(name),
      *space.collectFlexes(name),
      *space.collectVariadics(name),
    )
    out = []
    with cls.__lock__:
      for sig, _, __ in gathered:
        for entry in cls._entriesOf(sig):
          if not isinstance(entry, _WaitingMeta):
            continue
          if entry.__late_name__ not in out:
            out.append(entry.__late_name__)
    return (*out,)

  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
  #  DOMAIN SPECIFIC  # # # # # # # # # # # # # # # # # # # # # # # # # # # #
  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #

  @classmethod
  def wait(cls, scope: type, lateName: str) -> type:
    """
    'scope.WAIT[lateName]': the class of the family of 'scope' the name
    matches, or else the placeholder of the name, which the class takes
    the place of once it is made. The name is waited for from now on.

    Raises
    ------

    DuplicateLateClass
      The name matches two classes of the family already.
    """
    last = cls._lastOf(lateName)
    with cls.__lock__:
      found = cls._madeIn(scope, lateName)
      if len(found) > 1:
        raise DuplicateLateClass(lateName, scope, *found)
      waiting = cls.__waiting_names__.setdefault(last, [])
      for heldScope, heldName in waiting:
        if heldScope is scope and heldName == lateName:
          break
      else:
        waiting.append((scope, lateName))
      if found:
        return found[0]
      placeholders = cls.__placeholders__.setdefault(last, [])
      for placeholder in placeholders:
        if placeholder.__late_scope__ is not scope:
          continue
        if placeholder.__late_name__ == lateName:
          return placeholder
      placeholder = _WaitingMeta.makePlaceholder(lateName, scope)
      placeholders.append(placeholder)
      return placeholder

  @classmethod
  def guard(cls, mcls: type, module: str, lateName: str) -> None:
    """
    A class statement of 'mcls', of a class of 'module' going by
    'lateName', is refused when a 'WAIT' read through 'mcls' or a
    metaclass it is based on names a name that matches the class, and
    the family of that metaclass has a class matching the name already.

    Raises
    ------

    DuplicateLateClass
      The name is taken.
    """
    with cls.__lock__:
      waited = cls.__waiting_names__.get(cls._lastOf(lateName), ())
      for scope, name in waited:
        if not issubclass(mcls, scope):
          continue
        if not cls._matches(module, lateName, name):
          continue
        found = cls._madeIn(scope, name)
        if found:
          raise DuplicateLateClass(name, scope, *found)

  @classmethod
  def noteClass(
      cls,
      newClass: type,
      module: str,
      lateName: str,
      space: Any,
  ) -> None:
    """
    A class of 'BaseMeta' has just been made, of 'module', going by
    'lateName'. It is refused if the guard of its statement was passed
    by another class matching a waited name made since, in another
    thread. The same check serves a class whose namespace bound no
    '__module__' for the guard to read, as one made by calling the
    metaclass with a plain dictionary without it. Otherwise it is noted
    with its module and late name; each placeholder its own signatures
    name takes note of it; and each placeholder whose name matches it,
    read through a metaclass of its family, gives way to it.

    Raises
    ------

    DuplicateLateClass
      Another class matching a waited name was made while this one was.
    """
    with cls.__lock__:
      cls.guard(type(newClass), module, lateName)
      #  A placeholder whose class is made gave way to it already, as
      #  'LoadSpaceHook' registered the signature; see 'resolve'.
      for placeholder in cls._placeholdersIn(space):
        placeholder.__waiting_classes__.append(weakref.ref(newClass))
      last = cls._lastOf(lateName)
      made = cls.__made_classes__.setdefault(last, [])
      made.append((weakref.ref(newClass), module, lateName))
      for placeholder in cls.__placeholders__.get(last, ()):
        if placeholder.__late_class__ is not None:
          continue
        if not isinstance(newClass, placeholder.__late_scope__):
          continue
        if cls._matches(module, lateName, placeholder.__late_name__):
          cls._settle(placeholder, newClass)

  @classmethod
  def resolve(cls, sig: TypeSig) -> TypeSig:
    """
    A placeholder read before its class was made may be written in a
    class body after: the signature must hold the class from the start.
    """
    for entry in cls._entriesOf(sig):
      if isinstance(entry, _WaitingMeta):
        late = entry.__late_class__
        if late is not None:
          sig.swapType(entry, late)
    return sig

  @staticmethod
  def _entriesOf(sig: TypeSig) -> list:
    out = []
    for entry in sig.getRawTypes():
      if isinstance(entry, ARGS):
        out.append(entry.__inner_type__)
      else:
        out.append(entry)
    return out

  @classmethod
  def _placeholdersIn(cls, space: Any) -> list:
    out = []
    registries = (
      space.getOverloads(),
      space.getFlexes(),
      space.getVariadics(),
    )
    for registry in registries:
      for sigFuncs in registry.values():
        for sig, _ in sigFuncs:
          for entry in cls._entriesOf(sig):
            if isinstance(entry, _WaitingMeta) and entry not in out:
              out.append(entry)
    return out

  @classmethod
  def _settle(cls, placeholder: type, late: type) -> None:
    type.__setattr__(placeholder, '__late_class__', late)
    for ref in placeholder.__waiting_classes__:
      waiting = ref()
      if waiting is not None:
        cls._swapFor(waiting, placeholder, late)

  @classmethod
  def _swapFor(cls, waiting: type, placeholder: type, late: type) -> None:
    """
    The class takes the place of the placeholder in the signatures a
    waiting class declared, which its dispatchers and those of the classes
    built on it share, and every one of those dispatchers is compiled
    again at its next call.
    """
    space = waiting.__dict__['__namespace__']
    space.swapType(placeholder, late)
    family = [waiting]
    for member in family:
      for value in [*vars(member).values()]:
        if isinstance(value, Dispatcher):
          value.swapType(placeholder, late)
      for subclass in type.__subclasses__(member):
        if subclass not in family:
          family.append(subclass)
