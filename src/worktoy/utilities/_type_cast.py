"""
The 'typeCast' function casts a value to a target type, refusing every
lossy or implicit conversion.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:  # pragma: no cover, no mutate
  from typing import Any, Callable, Optional


def _exc(target: type, arg: Any) -> Exception:
  """Build a 'TypeCastException'.

  The import is deferred so 'utilities' does not pull in
  'waitaminute' at module load time.
  """
  from worktoy.waitaminute.dispatch import TypeCastException
  return TypeCastException(target, arg)


def _castStr(arg: Any) -> str:
  if isinstance(arg, (bytes, bytearray)):
    try:
      return arg.decode('utf-8')
    except Exception as exception:
      raise _exc(str, arg) from exception
  raise _exc(str, arg)


def _encodeText(target: type, arg: str) -> bytes:
  try:
    return arg.encode('utf-8')
  except UnicodeEncodeError as exception:
    raise _exc(target, arg) from exception


def _castBytes(arg: Any) -> bytes:
  if isinstance(arg, bytearray):
    return bytes(arg)
  if isinstance(arg, str):
    return _encodeText(bytes, arg)
  raise _exc(bytes, arg)


def _castByteArray(arg: Any) -> bytearray:
  if isinstance(arg, bytes):
    return bytearray(arg)
  if isinstance(arg, str):
    return bytearray(_encodeText(bytearray, arg))
  raise _exc(bytearray, arg)


def _castBool(arg: Any) -> bool:
  """Only a number of the family is compared with 0 and 1. Comparing
  anything else would ask its own '__eq__', which may answer 'True' to
  anything or raise, and a number of no family, such as a 'Decimal',
  converts to no builtin."""
  if isinstance(arg, _NUMBERS) and arg in (True, False, 0, 1):
    return bool(arg)
  raise _exc(bool, arg)


def _castInt(arg: Any) -> int:
  if isinstance(arg, float):
    if arg.is_integer():
      return int(arg)
    raise _exc(int, arg)
  if isinstance(arg, complex):
    if arg.imag == 0 and arg.real.is_integer():
      return int(arg.real)
    raise _exc(int, arg)
  raise _exc(int, arg)


def _castFloat(arg: Any) -> float:
  if isinstance(arg, int):
    try:
      out = float(arg)
    except OverflowError as overflowError:
      raise _exc(float, arg) from overflowError
    if int(out) != arg:
      raise _exc(float, arg)
    return out
  if isinstance(arg, complex):
    if arg.imag == 0:
      return float(arg.real)
    raise _exc(float, arg)
  raise _exc(float, arg)


def _castComplex(arg: Any) -> complex:
  if isinstance(arg, int):
    try:
      out = float(arg)
    except OverflowError as overflowError:
      raise _exc(complex, arg) from overflowError
    if int(out) != arg:
      raise _exc(complex, arg)
    return out + 0j
  if isinstance(arg, float):
    return arg + 0j
  raise _exc(complex, arg)


#  The two closed families. Within each, the builtins convert among
#  themselves without loss; outside them, only '__cast_as__' converts.
_NUMBERS = (bool, int, float, complex)
_TEXT = (str, bytes, bytearray)
_FAMILIES = (*_NUMBERS, *_TEXT)
_HANDLERS = (
  (str, _castStr),
  (bytes, _castBytes),
  (bytearray, _castByteArray),
  (bool, _castBool),
  (int, _castInt),
  (float, _castFloat),
  (complex, _castComplex),
)


#  By 'id', since a builtin lives as long as the program, and neither the
#  hash nor the equality of a class is asked.
_HANDLER_IDS = {id(builtin): handler for builtin, handler in _HANDLERS}


def _familyHandler(target: type) -> Optional[Callable[[Any], Any]]:
  """The converter of 'target' when it is one of the family builtins
  itself, else None. Compared by identity: a subclass of a builtin is
  not the builtin, and casts only through '__cast_as__'."""
  key = id(target)
  if key in _HANDLER_IDS:
    return _HANDLER_IDS[key]
  return None


def familyConverters(widening: bool) -> dict:
  """
  An overloaded call may try many casts before one succeeds, nearly all of
  them between two builtin classes. Which function converts one to the
  other, and that none does, as for a number and a text, is known from the
  two classes alone, and must be found without a call that is refused by
  raising.

  Implementation
  --------------

  Every ordered pair of two different family builtins is a key. Its value
  is the converter 'typeCast' uses, which still refuses a value it would
  lose something of, or 'None' where the two are of different families. A
  'bool' is an 'int' and never reaches the converter of one.

  Parameters
  ----------

  widening : bool
    Whether a number is converted to a wider one alone, 'int' to 'float'
    to 'complex', and any narrowing pair is 'None'.

  Returns
  -------

  dict
    From '(id(target), id(source))' to the converter or 'None'.
  """
  out = dict()
  for target, handler in _HANDLERS:
    for source, _ in _HANDLERS:
      if source is target:
        continue
      convert = handler
      if (target in _NUMBERS) is not (source in _NUMBERS):
        convert = None
      elif widening and target in _NUMBERS:
        if _NUMBERS.index(source) > _NUMBERS.index(target):
          convert = None
      out[id(target), id(source)] = convert
  return out


def _bindOverloadedHook(hook: Any, target: type) -> Callable[[Any], Any]:
  """An overloaded '__cast_as__' bound to 'target'. A value none of its
  overloads accepts is one the hook does not convert, so the dispatch
  failure of the hook itself is answered with 'NotImplemented', as a
  hook written by hand answers. A dispatch failure raised from inside
  an overload belongs to another overloaded call, and propagates as any
  error of a hook does."""
  bound = hook.__get__(None, target)

  def castAs(arg: Any) -> Any:
    from worktoy.waitaminute.dispatch import DispatchException
    try:
      return bound(arg)
    except DispatchException as dispatchException:
      if dispatchException.dispatch is hook:
        return NotImplemented
      raise dispatchException

  return castAs


def _findCastHook(target: type) -> Optional[Callable[[Any], Any]]:
  """The '__cast_as__' of 'target' bound to it, or None when no class
  along its resolution order defines one. The hook must be a classmethod,
  plain or overloaded, since it is called on the class to make an
  instance; one defined as a plain function or a staticmethod, overloaded
  or not, raises 'UnboundCastHook' here, where it would otherwise run
  with the value bound as 'self' or fail one frame deeper with a
  misleading 'TypeError'."""
  for klass in getattr(target, '__mro__', ()):
    held = klass.__dict__
    if '__cast_as__' not in held:
      continue
    hook = held['__cast_as__']
    if hook is None:
      continue
    if isinstance(hook, classmethod):
      return hook.__get__(None, target)
    #  An overloaded hook is a 'Dispatcher' in the class. 'utilities'
    #  loads before 'dispatch' and does not import it, so the dispatcher
    #  is known by 'getMethodKind', which says what it stands for.
    getMethodKind = getattr(hook, 'getMethodKind', None)
    if getMethodKind is not None:
      if getMethodKind() is classmethod:
        return _bindOverloadedHook(hook, target)
    from worktoy.waitaminute.dispatch import UnboundCastHook
    raise UnboundCastHook(klass.__name__, target.__name__)
  return None


def hasCastRule(target: type) -> bool:
  """
  The 'hasCastRule' function reports whether 'typeCast' decides for
  'target': a family builtin, a subclass of one, which is refused until it
  declares '__cast_as__', or any class declaring '__cast_as__'.

  Parameters
  ----------
  target : type
      The type a value would be cast to.

  Returns
  -------
  bool
      Whether 'typeCast' has a rule for 'target'.

  Raises
  ------
  UnboundCastHook
      If 'target' defines '__cast_as__' without '@classmethod', unless
      'target' is a subclass of a family builtin: for such a class the
      answer is True before the hook is looked at, and 'typeCast' raises
      the exception when asked to cast.
  """
  if _familyHandler(target) is not None:
    return True
  if isinstance(target, type) and issubclass(target, _FAMILIES):
    return True
  return _findCastHook(target) is not None


def typeCast(target: type, arg: Any) -> Any:
  """
  Cast 'arg' to 'target', or raise 'TypeCastException'. This is the one
  authority on conversion in 'worktoy': the boxes, the overload dispatch
  and the rest of the library ask it the same way.

  A value already an instance of 'target' is returned as it is, a 'bool'
  for an 'int' target included, unless it is an instance of a strict
  subclass of a target that defines '__cast_as__': that hook is asked,
  so an enumeration resolves a member of a related class to its own
  member as its call does. Otherwise two closed families of builtins
  convert within themselves without loss, and nothing else converts
  unless the target itself says how:

  - Numbers: 'bool', 'int', 'float' and 'complex'. An 'int' is cast from
    an integral 'float' or a real integral 'complex'; a 'float' from an
    'int' it represents exactly or from a real 'complex'; a 'complex'
    from an 'int' a float holds exactly or from a 'float'; a 'bool' from
    a number of these four equal to 0 or 1, without asking the '__eq__'
    of anything else. An 'int' too large for a 'float' is refused
    with the 'OverflowError' chained. No string is ever parsed.
  - Text: 'str', 'bytes' and 'bytearray' convert among the three as
    UTF-8, with undecodable bytes and unencodable text refused. Nothing
    else becomes text, since 'str(x)' never fails and 'bytes(5)' is five
    zero bytes.
  - Any other class, a subclass of a family builtin included, converts
    only through a classmethod '__cast_as__(cls, value)' of its own,
    consulted when 'value' is not an instance of 'cls' itself, an
    instance of a strict subclass included. It returns an
    instance of 'cls', or 'NotImplemented' to refuse; any other result
    is refused here, so a field or an overload never receives a foreign
    object. A hook may lean on the families:

        class Count(int):
          @classmethod
          def __cast_as__(cls, value):
            return cls(typeCast(int, value))

    Bound to 'cls', the hook builds a subclass when looked up on one. A
    '__cast_as__' that is not a classmethod raises 'UnboundCastHook'.
    The classmethod may be overloaded, one definition for each type it
    converts from; a value none of the overloads accepts is refused, as
    one answered with 'NotImplemented' is.

  No constructor is ever called on 'arg'. Containers, 'slice', 'type' and
  every class without the hook accept their own instances and nothing
  else.

  Parameters
  ----------
  target : type
      The desired result type.
  arg : Any
      The value to cast.

  Returns
  -------
  Any
      'arg' itself, or an instance of 'target' made from it.

  Raises
  ------
  TypeCastException
      If 'arg' is no instance of 'target' and no rule converts it.
  UnboundCastHook
      If 'target' defines '__cast_as__' without '@classmethod'.

  Examples
  --------
  >>> typeCast(int, 3.0)
  3
  >>> typeCast(str, b'hello')
  'hello'
  >>> typeCast(int, True)
  True
  """
  if isinstance(arg, target):
    if type(arg) is target or _findCastHook(target) is None:
      return arg
  handler = _familyHandler(target)
  if handler is not None:
    return handler(arg)
  hook = _findCastHook(target)
  if hook is None:
    raise _exc(target, arg)
  out = hook(arg)
  if out is NotImplemented or not isinstance(out, target):
    raise _exc(target, arg)
  return out
