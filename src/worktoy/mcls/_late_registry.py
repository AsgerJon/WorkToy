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

from ..core.sentinels import ARGS, THIS
from ..dispatch import Dispatcher
from ..waitaminute.meta import DuplicateLateClass
from ._waiting_meta import _WaitingMeta

if TYPE_CHECKING:  # pragma: no cover, no mutate
  from typing import Any

  from ..dispatch import TypeSig, overload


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
  its module or a package holding it, whole or its end at a dot, as an
  import would name it. So a class 'Node' of the file 'pkg/graph.py', and
  one of 'pkg/graph/_node.py', match 'Node', 'graph.Node' and
  'pkg.graph.Node', and not 'apes.Node'; and 'QMouseEvent' matches the
  class of 'QtGui' going by that name, never the one going by
  'Qt3DInput.QMouseEvent'. Which package hands a class on is not known
  yet as it is made, so two classes of one name in one package both match
  the name of the package, and the second is refused.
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
      module_: str,
      name_: str,
      qualname_: str,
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
      return name_
    return getLateName(name_, module_, qualname_, **kwargs)

  @staticmethod
  def _lastOf(lateName: str) -> str:
    return lateName.rpartition('.')[2]

  @staticmethod
  def _matches(module: str, lateName: str, name: str) -> bool:
    """
    Whether the name of a 'WAIT' matches the class of 'module' going by
    'lateName': the name is the late name, or ends with it after a dot,
    what comes before being the module, a package holding it, or the end
    of either after a dot. A class is imported from any of those, and
    which package hands it on is not known yet as the class is made.
    """
    if name == lateName:
      return True
    tail = '.%s' % lateName
    if not name.endswith(tail):
      return False
    prefix = name[:len(name) - len(tail)]
    return True if '.%s.' % prefix in '.%s.' % module else False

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
    metaclass with a plain dictionary without it. It is refused as well
    if it would leave a class body with two functions at one signature;
    see '_refuseTwins'. Otherwise it is noted with its module and late
    name; each placeholder its own signatures name takes note of it, and
    one whose class was made while the body of this one ran gives way to
    that class at once; and each placeholder whose name matches it, read
    through a metaclass of its family, gives way to it.

    Raises
    ------

    DuplicateLateClass
      Another class matching a waited name was made while this one was.

    DuplicateSignature
      A body declares two functions at what is now one signature.
    """
    with cls.__lock__:
      cls.guard(type(newClass), module, lateName)
      last = cls._lastOf(lateName)
      coming = []
      for placeholder in cls.__placeholders__.get(last, ()):
        if placeholder.__late_class__ is not None:
          continue
        if not isinstance(newClass, placeholder.__late_scope__):
          continue
        if cls._matches(module, lateName, placeholder.__late_name__):
          coming.append(placeholder)
      #  Before anything is noted, so a refusal leaves no trace.
      cls._refuseTwins(space, coming, newClass)
      if len(coming) > 1:
        #  This branch is reached by the following:
        #  - Two spellings name the new class, and a class made before may
        #    have declared a function at each
        for placeholder in coming:
          for ref in placeholder.__waiting_classes__:
            waiting = ref()
            if waiting is not None:
              waitingSpace = waiting.__dict__['__namespace__']
              cls._refuseTwins(waitingSpace, coming, newClass)
      for sig in cls._signaturesIn(space):
        for entry in cls._entriesOf(sig):
          if isinstance(entry, _WaitingMeta):
            entry.__waiting_signatures__.append(weakref.ref(sig))
      for placeholder in cls._placeholdersIn(space):
        placeholder.__waiting_classes__.append(weakref.ref(newClass))
        late = placeholder.__late_class__
        if late is not None:
          #  This branch is reached by the following:
          #  - The class waited for was made while the body of this one
          #    ran, after the body wrote the signature
          cls._swapFor(newClass, placeholder, late)
      made = cls.__made_classes__.setdefault(last, [])
      made.append((weakref.ref(newClass), module, lateName))
      for placeholder in coming:
        cls._settle(placeholder, newClass)

  @classmethod
  def withdraw(cls, failed: type) -> None:
    """
    A class statement may still fail once its class is noted, as when
    '__class_init__' of the class or '__subclasshook__' of a base raises.
    There is then no such class: its name must be free, and what waited
    for it must wait again.

    Implementation
    --------------

    The class leaves the table of the classes made, and each placeholder
    that gave way to it takes its place back in the signatures that named
    it. A body may name the class by two spellings, so every placeholder
    is back in its own signatures before the waiting classes are asked,
    which then finds nothing left to swap and has their dispatchers
    compiled again.
    """
    with cls.__lock__:
      for made in cls.__made_classes__.values():
        made[:] = [entry for entry in made if entry[0]() is not failed]
      returned = []
      for placeholders in cls.__placeholders__.values():
        for placeholder in placeholders:
          if placeholder.__late_class__ is failed:
            returned.append(placeholder)
      for placeholder in returned:
        type.__setattr__(placeholder, '__late_class__', None)
        for ref in placeholder.__waiting_signatures__:
          sig = ref()
          if sig is not None:
            sig.swapType(failed, placeholder)
      for placeholder in returned:
        cls._swapWaiting(placeholder, failed, placeholder)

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

  @classmethod
  def settled(cls, sig: TypeSig, space: Any) -> TypeSig:
    """
    Two signatures may name one class in two ways: by the class and by the
    placeholder it took the place of, where it was made while the body of
    'space' ran, or by 'THIS' and by the placeholder of the class of that
    body itself. The body and the bases of its class must be compared as
    their signatures will read once the class is made, or a signature the
    body writes anew counts as one more, and an abstract one as not
    written.

    Implementation
    --------------

    A signature naming no placeholder is returned as it is, and otherwise
    a copy: with the class in the place of a placeholder whose class is
    made, and with 'THIS' in the place of one standing for the class whose
    body 'space' holds. Nothing registered changes, so a class refused
    later leaves no trace.

    Parameters
    ----------

    sig : TypeSig
      A signature of the body, or of a base of its class.

    space : Any
      The namespace of the body.

    Returns
    -------

    TypeSig
      The signature to compare, not to register.
    """
    entries = cls._entriesOf(sig)
    waiting = [entry for entry in entries if isinstance(entry, _WaitingMeta)]
    if not waiting:
      return sig
    out = sig()
    for placeholder in waiting:
      late = placeholder.__late_class__
      if late is not None:
        out.swapType(placeholder, late)
      elif cls._standsFor(placeholder, space):
        out.swapType(placeholder, THIS)
    return out

  @classmethod
  def _standsFor(cls, placeholder: type, space: Any) -> bool:
    """
    Whether the class whose body 'space' holds will take the place of the
    placeholder as it is made, by the rule 'noteClass' applies then.
    """
    mcls, name = space.getMetaclass(), space.getClassName()
    if not issubclass(mcls, placeholder.__late_scope__):
      return False
    try:
      module = dict.__getitem__(space, '__module__')
      qualname = dict.__getitem__(space, '__qualname__')
    except KeyError:
      #  This branch is reached by the following:
      #  - The body has not begun, as where 'ABCSpace' gathers what the
      #    bases declare abstract at the binding of '__module__'
      #  - A namespace filled by hand, holding one of the two or neither
      return False
    kwargs = space.getKwargs()
    lateName = cls.lateNameOf(mcls, module, name, qualname, **kwargs)
    return cls._matches(module, lateName, placeholder.__late_name__)

  @staticmethod
  def _entriesOf(sig: TypeSig) -> list:
    out = []
    for entry in sig.getRawTypes():
      if isinstance(entry, ARGS):
        out.append(entry.__inner_type__)
      else:
        out.append(entry)
    return out

  @staticmethod
  def _signaturesIn(space: Any) -> list:
    out = []
    registries = (
      space.getOverloads(),
      space.getFlexes(),
      space.getVariadics(),
    )
    for registry in registries:
      for sigFuncs in registry.values():
        out.extend(sig for sig, _ in sigFuncs)
    return out

  @classmethod
  def awaitedBy(cls, record: overload) -> list:
    """
    The placeholders the signatures of a record of '@overload' name, whose
    class is not made. One read before its class was made and written after
    gives way to the class as it is registered, and names nothing by then.
    """
    out = []
    sigFuncs = (*record, *record.getFlexes(), *record.getVariadics())
    for sig, _ in sigFuncs:
      for entry in cls._entriesOf(sig):
        if not isinstance(entry, _WaitingMeta) or entry in out:
          continue
        if entry.__late_class__ is None:
          out.append(entry)
    return out

  @classmethod
  def _placeholdersIn(cls, space: Any) -> list:
    out = []
    for sig in cls._signaturesIn(space):
      for entry in cls._entriesOf(sig):
        if isinstance(entry, _WaitingMeta) and entry not in out:
          out.append(entry)
    return out

  @classmethod
  def _refuseTwins(cls, space: Any, coming: list, newClass: type) -> None:
    """
    Two functions of one body at one signature are refused at the line of
    the second, but two placeholders tell only in the end that they stand
    for one class, as 'WAIT['graph.Node']' and 'WAIT['_node.Node']' may.
    Where one of the names is the end of the other, 'LoadSpaceHook' has
    refused the body already; see 'BaseSpace.addLateName'. The
    class made must be refused then, or which of the two functions a call
    reaches would depend on whether its argument is of the class itself or
    of a subclass.

    Implementation
    --------------

    The signatures the body of 'space' declared are copied, the copies
    given the classes in the place of the placeholders, 'newClass' for
    those in 'coming', and declared again through 'BaseSpace' in a
    namespace of no class, which applies the rule of a body to them.

    Raises
    ------

    DuplicateSignature
      The body declares two functions at what is now one signature.
    """
    #  Local import: 'BaseSpace' loads after the hooks that import this.
    from . import BaseSpace
    swaps = []
    for placeholder in cls._placeholdersIn(space):
      if placeholder in coming:
        swaps.append((placeholder, newClass))
      elif placeholder.__late_class__ is not None:
        swaps.append((placeholder, placeholder.__late_class__))
    if not swaps:
      return
    trial = dict.__new__(BaseSpace)
    trial.__function_kinds__ = space.getFunctionKinds()
    roles = (
      (space.getOverloads(), trial.addOverload),
      (space.getFlexes(), trial.addFlex),
      (space.getVariadics(), trial.addVariadic),
    )
    for registry, declare in roles:
      for name, sigFuncs in registry.items():
        for sig, func in sigFuncs:
          settled = sig()
          for placeholder, late in swaps:
            settled.swapType(placeholder, late)
          declare(name, settled, func)

  @classmethod
  def _settle(cls, placeholder: type, late: type) -> None:
    type.__setattr__(placeholder, '__late_class__', late)
    cls._swapWaiting(placeholder, placeholder, late)

  @classmethod
  def _swapWaiting(
      cls,
      placeholder: type,
      oldType: type,
      newType: type,
  ) -> None:
    for ref in placeholder.__waiting_classes__:
      waiting = ref()
      if waiting is not None:
        cls._swapFor(waiting, oldType, newType)

  @classmethod
  def _swapFor(cls, waiting: type, oldType: type, newType: type) -> None:
    """
    The class takes the place of the placeholder in the signatures a
    waiting class declared, or the placeholder that of a class withdrawn.
    The dispatchers of the waiting class and those of the classes
    built on it share the signatures, and every one of those dispatchers
    is compiled again at its next call.
    """
    space = waiting.__dict__['__namespace__']
    space.swapType(oldType, newType)
    family = [waiting]
    for member in family:
      for value in [*vars(member).values()]:
        if isinstance(value, Dispatcher):
          value.followSwap(oldType, newType)
      for subclass in type.__subclasses__(member):
        if subclass not in family:
          family.append(subclass)
