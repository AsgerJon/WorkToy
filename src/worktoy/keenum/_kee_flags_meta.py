"""KeeFlagsMeta provides the metaclass for KeeFlags."""
#  Apache-2.0 license
#  Copyright (c) 2025-2026 Asger Jon Vistisen
from __future__ import annotations

from types import MappingProxyType
from typing import TYPE_CHECKING

from ..desc import AttriBox
from ..mcls import BaseMeta
from ..mcls._late_registry import _LateRegistry
from ..utilities import textFmt, joinWords, maybe
from ..waitaminute.keenum import KeeResolveError, KeeWriteOnceError
from ..waitaminute.keenum import KeeMemberNameError, KeeTypeException
from . import Kee
from . import KeeFlagsSpace as KFSpace

if TYPE_CHECKING:  # pragma: no cover, no mutate
  from typing import TypeAlias, Self, Any, Iterator, Iterable, Union
  from typing import Optional

  from . import KeeFlags, KeeFlagsMeta

  Bases: TypeAlias = tuple[type, ...]
  KFMeta: TypeAlias = Union[KeeFlagsMeta, BaseMeta]

#  The tables of a class before '__new__' gives it its own.
_EMPTY: MappingProxyType = MappingProxyType({})

#  One member for each set of flags, in the whole process: the set of the
#  flag members a member combines, to that member. Every class holding
#  those flags holds that member. The strong references are deliberate.
_COMBINATIONS: dict = {}

#  How many combinations a class makes with itself: all of them for up to
#  three flags.
_FIRST_MEMBERS: int = 8


class KeeFlagsMeta(BaseMeta):
  """
  KeeFlagsMeta is the metaclass driving every 'KeeFlags' bitmask-flag
  enumeration. Every member of a flags class is a combination of its
  flags: a flag is the combination of itself, and 'NULL', the member of
  the root 'KeeFlags', combines none.

  During '__new__' it gives the class its flags: those of its bases
  first, in the order of the bases, a flag reached through two bases
  once, then one flag member for each declaration of the body, built by
  'type.__call__', the declaration placed on the class first. Then it
  gives the class one member per combination of those flags, 2 ** N for
  N flags, in the order of their bit masks over the flags of the class.
  They double with every flag and a program uses few of them, so only the
  first eight are made with the class, which are all of a class of up to
  three flags. Any other is made when it is first asked for, by its name,
  its mask, an operator or in turn; see '_combinationOf'. One member
  stands for each set of flags in the whole process: a combination made
  already, 'NULL' and the members of every base among them, is that very
  member, and one not made yet belongs to the class that was the first to
  have all its flags, and is built by it through 'type.__call__'. Each
  member is found at the name that joins its flags in the order of the
  class. 'memberList' holds the members by mask, 'memberDict' by the names
  of their flags, both making every one of them, and 'flags' the flags of
  the class.

  The value of a member comes from the '_getValue' of the class that
  built it, read once, as the member is made. A flag declared
  with a 'Kee' is valued as the 'Kee' is; every other member by its
  name. 'valueType' is the type of the value of the first flag, and no
  combination may contain a member whose value is not an instance of
  it, which a class breaking it is refused for with 'KeeTypeException'.
  Every flag is the combination of itself, so the rule holds every
  flag, inherited ones included, to the type; the value of a
  combination itself is free, and 'NULL', containing no member, cannot
  break it.

  'cls(...)' and 'cls[...]' route through '_resolveMember': nothing
  gives 'NULL'; a member the class holds, or one of a subclass, is
  itself; several identifiers, or a tuple, list or set of them, give the
  member having every flag any of them has; an 'int' other than a
  'bool' is a bit mask of the class; a 'str' is a name in any case and
  flag order; anything else is a value, compared only with values of a
  type it is an instance of. A miss raises 'KeeResolveError', as a miss
  on a 'KeeNum' does. 'in' and 'isinstance' answer by identity: an
  object belongs to the class when it is one of its members, or a member
  of a subclass of it. Calling, length, iteration, membership, the
  instance check, subscripting and attribute assignment and deletion
  are the metaclass's own, so a flags class body binding the class hook
  for one of them, such as '__class_len__', is refused with
  'ShadowedClassHook'; the hooks for the other operations, such as
  '__class_str__', '__class_hash__' or '__class_subclasscheck__', work
  as on any class. So does '__class_getattr__', which is asked for a name
  that is no combination.

  Attributes
  ----------

  __flag_bits__ : dict
    From the name of each flag of the class to its bit.

  __made_members__ : dict
    From a mask to the member there, for the members made so far.
  """

  __chained_hooks__: tuple = ('__class_getattr__',)

  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
  #  NAMESPACE  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #

  #  Class Variables
  __kee_class__ = None

  #  Private Variables
  __allow_instantiation__ = None
  __flag_order__: tuple = ()
  __flag_bits__ = _EMPTY
  __made_members__ = _EMPTY
  __valued_members__: Optional[dict] = None
  __value_scan__: bool = False

  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
  #  GETTERS  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #

  def _getFlags(cls) -> list[KeeFlags]:
    """
    The 'flags' getter gives the flags of the class, the flag members
    themselves, in a new list: those of the bases first, then those the
    body declared.
    """
    return [*cls.__flag_order__]

  def _getValueType(cls) -> type:
    """
    The 'valueType' getter gives the type of the value of the first flag
    of the class. A class without flags has no value type and raises
    'TypeError', as an enumeration without members does.
    """
    flags = cls.__flag_order__
    if not flags:
      infoSpec = """Flags class '%s' has no flags, so it has no
      'valueType'."""
      raise TypeError(textFmt(infoSpec % cls.__name__))
    return type(flags[0].value)

  def _getMemberList(cls) -> list[KeeFlags]:
    return [*cls]

  def _getMemberDict(cls) -> dict[frozenset[str], KeeFlags]:
    return {member.names: member for member in cls}

  flags = property(_getFlags)
  memberList = property(_getMemberList)
  memberDict = property(_getMemberDict)
  valueType = property(_getValueType)

  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
  #  Python API   # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #

  @classmethod
  def __prepare__(mcls, name_: str, bases_: Bases, **kw) -> KFSpace:
    """
    The '__prepare__' method returns a 'KeeFlagsSpace' as the class-body
    namespace, in place of the plain 'BaseSpace'.
    """
    return KFSpace(mcls, name_, bases_, **kw)

  def __new__(
      mcls,
      name_: str,
      bases_: Bases,
      space_: KFSpace,
      **kw,
  ) -> Self:
    """
    The '__new__' method builds the class, records it as the root when
    declared with the class keyword '_root', then gives it its flags
    and its first members. Where one of them is refused
    there is no such class, and '_LateRegistry.withdraw' has what waited
    for it wait again.
    """
    #  The root is marked by the '_root' keyword, never by its name.
    isRoot = True if kw.get('_root', False) else False
    cls: KFMeta = BaseMeta.__new__(mcls, name_, bases_, space_, **kw)
    if isRoot:
      setattr(mcls, '__kee_class__', cls)
    type.__setattr__(cls, '__allow_instantiation__', True)
    try:
      cls._createFlags()
      cls._createMembers()
    except BaseException:
      _LateRegistry.withdraw(cls)
      raise
    type.__setattr__(cls, '__allow_instantiation__', False)
    return cls

  def __setattr__(cls, name: str, value: Any) -> None:
    """
    Rebinding a name that currently holds an enumeration member raises
    'KeeWriteOnceError': the members of an enumeration are write-once
    constants, and 'memberList' and 'memberDict' would keep serving the
    original member anyway. So does binding the name of a combination that
    nothing asked for yet.
    """
    cls._guardCombination(name)
    try:
      existing = cls.__dict__[name]
    except KeyError:
      pass
    else:
      keeClass = type(cls).__kee_class__
      if keeClass is not None and isinstance(existing, keeClass):
        raise KeeWriteOnceError(existing, name)
    BaseMeta.__setattr__(cls, name, value)

  def __delattr__(cls, name: str) -> None:
    """
    Deleting a name that currently holds an enumeration member raises
    'KeeWriteOnceError' unconditionally: no stage of class construction
    deletes a member, so no window exists.
    """
    cls._guardCombination(name)
    try:
      existing = cls.__dict__[name]
    except KeyError:
      pass
    else:
      keeClass = type(cls).__kee_class__
      if keeClass is not None and isinstance(existing, keeClass):
        raise KeeWriteOnceError(existing, name)
    BaseMeta.__delattr__(cls, name)

  def __getattr__(cls, name: str) -> Any:
    """
    The name of a combination nothing asked for yet must read as that of
    any other member does. A name that is no combination is missing, as on
    any class.

    Implementation
    --------------

    Python calls this method for a name neither the class nor a base holds.
    The classes along the resolution order are asked in turn, since a base
    with its flags in another order has names of its own, and the member is
    bound at its name there. 'AbstractMetaclass' answers for any other
    name, through '__class_getattr__' where the class defines it.
    """
    for klass in cls.__mro__:
      if isinstance(klass, KeeFlagsMeta):
        mask = cls._maskIn(klass.__flag_bits__, name)
        if mask is not None:
          member = klass._memberAt(mask)
          type.__setattr__(klass, name, member)
          return member
    return BaseMeta.__getattr__(cls, name)

  def __call__(cls, *args, **kwargs) -> Any:
    """
    Calling the class resolves the member combining the flags of the
    positional identifiers, or the empty member for none. A keyword has
    no meaning here and raises Python's 'TypeError', as a function given
    an unexpected keyword does. The members are built past this method,
    by '_createFlags' and '_createMembers'.
    """
    if kwargs:
      keys = joinWords(*["""'%s'""" % key for key in kwargs])
      infoSpec = """%s() takes no keyword arguments, but received %s."""
      raise TypeError(textFmt(infoSpec % (cls.__name__, keys)))
    return cls._resolveMember(*args)

  def __len__(cls) -> int:
    return cls._countMembers()

  def __iter__(cls, ) -> Iterator[KeeFlags]:
    for mask in range(cls._countMembers()):
      yield cls._memberAt(mask)

  def __contains__(cls, identifier: Any) -> bool:
    """
    The '__contains__' method reports membership by identity, as the
    instance check does: 'x in cls' is True when 'x' is one of the
    members of the class, or a member of a subclass of it. It is False
    for a name, a mask or a value, however it would resolve, and the
    '__eq__' of 'x' is never asked.
    """
    return cls._holds(identifier)

  def __instancecheck__(cls, instance: Any) -> bool:
    """
    The '__instancecheck__' method treats 'instance' as a member when it
    is one of the members of the class, or a member of a subclass of it;
    a member the class shares with a base is an instance of both.
    """
    return cls._holds(instance)

  def __getitem__(cls, identifier: Any) -> KeeFlags:
    return cls._resolveMember(identifier)

  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
  #  DOMAIN SPECIFIC  # # # # # # # # # # # # # # # # # # # # # # # # # # # #
  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #

  @staticmethod
  def _ownersOf(flags: Iterable) -> list[type]:
    """
    The classes holding every one of the flags, in the order they were
    made. Each flag knows the classes holding it.
    """
    owners = None
    for flag in flags:
      if owners is None:
        owners = [*flag.__member_owners__]
      else:
        held = flag.__member_owners__
        owners = [cls for cls in owners if cls in held]
    return maybe(owners, [])

  @classmethod
  def _combinationOf(mcls, flags: frozenset) -> Any:
    """
    One member stands for a set of flags in the whole process, whoever asks
    for it first and in whatever way. It is made when it is first asked
    for, by the class that was the first to have all the flags, as if it
    had been made with that class.

    Implementation
    --------------

    A combination made already is found in the table of the process. Two
    threads may make one at once; the table keeps the first it is given,
    and both receive that one.

    Parameters
    ----------

    flags : frozenset
      The flag members to combine.

    Returns
    -------

    KeeFlags
      The member, or 'NotImplemented' where no class holds all the flags,
      so an operator on members no class combines refuses.
    """
    try:
      return _COMBINATIONS[flags]
    except KeyError:
      owners = mcls._ownersOf(flags)
    if not owners:
      return NotImplemented
    member = owners[0]._makeCombination(flags)
    return _COMBINATIONS.setdefault(flags, member)

  def _makeCombination(cls, flags: frozenset) -> KeeFlags:
    highs, mask = [], 0
    for bit, flag in enumerate(cls.__flag_order__):
      if flag in flags:
        highs.append(flag)
        mask |= 1 << bit
    member = type.__call__(cls, (*highs,), mask)
    member._settleValue()
    return member

  def _countMembers(cls) -> int:
    return 1 << len(cls.__flag_order__)

  def _flagsAt(cls, mask: int) -> frozenset:
    flags = enumerate(cls.__flag_order__)
    return frozenset(flag for bit, flag in flags if mask & (1 << bit))

  def _memberAt(cls, mask: int) -> KeeFlags:
    """
    The member of a bit mask over the flags of the class, made when nothing
    asked for it before.
    """
    made = cls.__made_members__
    if mask not in made:
      made[mask] = cls._combinationOf(cls._flagsAt(mask))
    return made[mask]

  @staticmethod
  def _maskIn(bits: dict, name: str) -> Optional[int]:
    """
    A name is that of a combination when it joins the names of its flags by
    '_' in the order of the class, or is 'NULL'. No flag has an underscore
    in its name, so the parts of the name tell.

    Parameters
    ----------

    bits : dict
      From the name of each flag to its bit.

    name : str
      The name.

    Returns
    -------

    int or None
      The bit mask of the combination, or 'None' for any other name.
    """
    if name == 'NULL':
      return 0
    mask = 0
    for part in name.split('_'):
      if part not in bits:
        return None
      bit = 1 << bits[part]
      if bit <= mask:
        #  This branch is reached by the following:
        #  - The flags are named out of order, or one of them twice
        return None
      mask |= bit
    return mask

  def _guardCombination(cls, name: str) -> None:
    mask = cls._maskIn(cls.__flag_bits__, name)
    if mask is not None:
      raise KeeWriteOnceError(cls._memberAt(mask), name)

  def _createFlags(cls) -> None:
    """
    The flags of the bases come first, as the namespace gathered them.
    Each declaration of the body is then placed on the class, as a box
    is placed on its class, which refuses a 'Kee' declared without
    parentheses or placed on another class already, and becomes a flag
    member of its own, the next bit. The flags are recorded before any
    value is read, since a '_getValue' may read the low flags. Every
    flag, inherited or new, is then held to the value type of the first
    flag, and only then are the new flags entered among the members of
    the process, so a refused class leaves none behind.

    Raises
    ------

    KeeTypeException
      A flag is valued by something other than an instance of the type
      of the value of the first flag.
    """
    space = type.__getattribute__(cls, '__namespace__')
    order = [*space.getBaseFlags().values()]
    built = []
    for name, declaration in space.getDeclaredFlags().items():
      if isinstance(declaration, Kee):
        AttriBox.__set_name__(declaration, cls, name)
      else:
        #  This branch is reached by the following:
        #  - A flag declared with the deprecated 'KeeFlag'
        declaration.__field_owner__ = cls
        declaration.__member_index__ = len(order)
      flag = type.__call__(cls, (), 1 << len(order), declaration)
      order.append(flag)
      built.append(flag)
    type.__setattr__(cls, '__flag_order__', (*order,))
    for flag in built:
      flag._settleValue()
    for flag in order[1:]:
      if not isinstance(flag.value, type(order[0].value)):
        raise KeeTypeException(flag.name, flag.value, cls.valueType)
    for flag in built:
      _COMBINATIONS[frozenset((flag,))] = flag

  def _refuseMemberNames(cls, bits: dict) -> None:
    """
    A name the class body binds itself may not be that of a member, which
    would replace it without a word. The names of the body are those the
    namespace kept; the namespace argument of '__new__' is a plain
    dictionary with the flag names still in it when the class is built by
    calling the metaclass with one.

    Raises
    ------

    KeeMemberNameError
      The class body binds the name of a member.
    """
    namespace = type.__getattribute__(cls, '__namespace__')
    clashes = []
    for name in dict.keys(namespace):
      mask = cls._maskIn(bits, name)
      if mask is not None:
        clashes.append((mask, name))
    if clashes:
      _, name = min(clashes)
      raise KeeMemberNameError(cls.__name__, name)

  def _firstMasks(cls, bits: dict) -> list[int]:
    """
    A class makes its first eight combinations as it is made, so a value
    that cannot be had for one of them fails at the class statement, and
    every flag. A name some base holds, as a value it bound there itself,
    would be found before the class is asked for its member, so the member
    of such a name must be there from the start as well.

    Parameters
    ----------

    bits : dict
      From the name of each flag of the class to its bit.

    Returns
    -------

    list[int]
      The bit masks of the members to make with the class, ascending.
    """
    out = {*range(min(_FIRST_MEMBERS, cls._countMembers()))}
    out.update(1 << bit for bit in bits.values())
    for base in cls.__mro__[1:]:
      for name in [*vars(base)]:
        mask = cls._maskIn(bits, name)
        if mask is not None:
          out.add(mask)
    return sorted(out)

  def _createMembers(cls) -> None:
    """
    The class receives its first members, each bound at the name joining
    its flags in the order of the class. Nothing is entered anywhere before
    every one of them has its value, so a refused class leaves none behind.

    Raises
    ------

    KeeMemberNameError
      The class body binds the name of a member.
    """
    flags = cls.__flag_order__
    bits = {flag.name: bit for bit, flag in enumerate(flags)}
    cls._refuseMemberNames(bits)
    made, fresh = dict(), dict()
    for mask in cls._firstMasks(bits):
      key = cls._flagsAt(mask)
      member = cls._combinationOf(key)
      if member is NotImplemented:
        #  This branch is reached by the following:
        #  - No class made before holds all of these flags
        member = fresh[key] = cls._makeCombination(key)
      made[mask] = member
    _COMBINATIONS.update(fresh)
    type.__setattr__(cls, '__flag_bits__', bits)
    type.__setattr__(cls, '__made_members__', made)
    type.__setattr__(cls, '__valued_members__', None)
    for member in (made[0], *flags):
      member._addOwner(cls)
    for mask, member in made.items():
      names = [flag.name for bit, flag in enumerate(flags)
               if mask & (1 << bit)]
      type.__setattr__(cls, str.join('_', names) or 'NULL', member)

  def _valuedMembers(cls) -> Iterable:
    """
    A lookup by value compares the values of the members, and must not make
    every combination of a large class for it. A combination is valued by
    its name unless a class says otherwise, as 'NULL' is, and a name is
    looked up as one, so only the flags are left to compare then.

    Implementation
    --------------

    A class says otherwise by writing '_getValue', and a combination may
    belong to any class holding one of the flags, so each of those is
    looked at. Where one does, every member of the class is given.

    Returns
    -------

    Iterable
      The members whose values a lookup compares, in the order of their
      masks.
    """
    default = KeeFlagsMeta.__kee_class__._getValue
    for flag in cls.__flag_order__:
      for owner in flag.__member_owners__:
        if owner._getValue is not default:
          return cls
    return cls.__flag_order__

  def _createValued(cls) -> None:
    """
    Each hashable value maps to the lowest-indexed member holding it. A
    single unhashable value raises the flag '__value_scan__', and value
    lookups then go through the members in turn. The first lookup by value
    asks for it.
    """
    valued = dict()
    for member in cls._valuedMembers():
      try:
        hash(member.value)
      except TypeError:
        type.__setattr__(cls, '__value_scan__', True)
        break
      if member.value in valued:
        continue
      valued[member.value] = member
    type.__setattr__(cls, '__valued_members__', valued)

  def _holds(cls, obj: Any) -> bool:
    """
    The members of a class are its own and those it shares with its
    bases, and a member of a subclass belongs to it as well. Only an
    object whose class a 'KeeFlagsMeta' built can be either, so anything
    else is refused first. One member stands for a set of flags, so a
    member whose flags are all among those of the class is its own.
    """
    if not isinstance(type(obj), KeeFlagsMeta):
      return False
    flags = cls.__flag_order__
    for high in obj.__member_flags__:
      if not any(high is flag for flag in flags):
        break
    else:
      return True
    return True if type.__subclasscheck__(cls, type(obj)) else False

  def _resolveIndex(cls, index: int) -> KeeFlags:
    """
    The '_resolveIndex' method resolves a member from its bit mask over
    the flags of the class, its position in 'memberList'. A mask outside
    the range, a negative one included, raises 'KeeResolveError'.
    """
    if 0 <= index < cls._countMembers():
      return cls._memberAt(index)
    raise KeeResolveError(cls, index)

  def _resolveName(cls, name: str) -> KeeFlags:
    """
    The '_resolveName' method resolves a member from a name that matches
    the canonical name of a member ignoring case, as 'null' matches
    'NULL', or that lists the flags of a member separated by '_', in any
    order and any case. The flags of a member are the parts of its
    canonical name, so one lookup by the set of the parts answers both.
    A name matching no member raises 'KeeResolveError'.
    """
    upperName = name.upper()
    if upperName == 'NULL':
      return cls._memberAt(0)
    member = cls._memberNamed(upperName.split('_'))
    if member is None:
      raise KeeResolveError(cls, name)
    return member

  def _memberNamed(cls, names: Iterable) -> Optional[KeeFlags]:
    bits, mask = cls.__flag_bits__, 0
    for name in names:
      if name not in bits:
        return None
      mask |= 1 << bits[name]
    return cls._memberAt(mask)

  def _resolveNames(cls, *identifiers: Any) -> KeeFlags:
    """
    The '_resolveNames' method resolves several identifiers to the member
    having every flag high that any of them has. Each is resolved as a
    single lookup would resolve it, so a member, a name in any case and
    order, a combined name, or a mask all work, and the miss of any one
    raises 'KeeResolveError' for it. Flags beyond those of the class, as
    a member of a subclass brings, combine into no member of the class,
    and raise 'KeeResolveError' for the identifiers.
    """
    names = set()
    for identifier in identifiers:
      names.update(cls._resolveMember(identifier).names)
    member = cls._memberNamed(names)
    if member is None:
      raise KeeResolveError(cls, identifiers)
    return member

  def _resolveValue(cls, value: Any) -> KeeFlags:
    """
    The '_resolveValue' method returns the first member whose value
    equals 'value', raising 'KeeResolveError' when none does. The value is
    compared only with member values of a type it is an instance of,
    since comparing it with any other would hand the decision to its own
    '__eq__', which may raise on a member value or answer 'True' to
    anything. A 'bool' is compared with 'bool' values alone, though it
    is an 'int', as a 'KeeNum' of 'int' values refuses one.
    """
    if isinstance(value, str):
      #  This branch is reached by the following:
      #  - A direct call: '_resolveMember' takes a text for a name. The
      #    combinations are valued by their names, so each is looked at.
      return cls._scanValues(value, cls)
    if cls.__valued_members__ is None:
      cls._createValued()
    if not cls.__value_scan__:
      try:
        hash(value)
      except TypeError:
        pass
      else:
        valued = cls.__valued_members__
        if value not in valued:
          raise KeeResolveError(cls, value)
        member = valued[value]
        if cls._valueMatches(value, member.value):
          return member
    return cls._scanValues(value, cls._valuedMembers())

  def _scanValues(cls, value: Any, members: Iterable) -> KeeFlags:
    for member in members:
      if cls._valueMatches(value, member.value):
        return member
    raise KeeResolveError(cls, value)

  def _valueMatches(cls, value: Any, memberValue: Any) -> bool:
    if not isinstance(value, type(memberValue)):
      return False
    if isinstance(value, bool) and not isinstance(memberValue, bool):
      return False
    return True if memberValue == value else False

  def _resolveMember(cls, *identifier: Any) -> KeeFlags:
    if not identifier:
      return cls._memberAt(0)
    if len(identifier) > 1:
      return cls._resolveNames(*identifier)
    identifier = identifier[0]
    if cls._holds(identifier):
      return identifier
    if isinstance(type(identifier), KeeFlagsMeta):
      #  This branch is reached by the following:
      #  - A member of a flags class this class does not hold
      raise KeeResolveError(cls, identifier)
    if isinstance(identifier, (tuple, list, frozenset, set)):
      return cls._resolveNames(*identifier)
    #  A 'bool' is an 'int', but no mask.
    if isinstance(identifier, int) and not isinstance(identifier, bool):
      return cls._resolveIndex(identifier)
    if isinstance(identifier, str):
      return cls._resolveName(identifier)
    return cls._resolveValue(identifier)
