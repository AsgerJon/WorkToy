"""
TestCastTables tests the converters a dispatcher looks up for two
builtin classes.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from itertools import product
from unittest import mock

from worktoy.dispatch import overload, _dispatcher
from worktoy.dispatch._dispatcher import _castWidening
from worktoy.dispatch._dispatcher import _WIDENING, _CASTING
from worktoy.mcls import BaseObject
from worktoy.utilities import typeCast
from worktoy.waitaminute.dispatch import DispatchException
from . import DispatchTest

#  No bytes stand for a lone surrogate, so this text refuses to encode.
LONE = chr(0xD800)

VALUES = {
  bool: (True, False),
  int: (0, 1, -7, 2 ** 53 + 1, 10 ** 400),
  float: (0., 1., 2.5, 1e300, float('inf'), float('nan')),
  complex: (0j, 1 + 0j, 2.5 + 0j, 1j, complex('nan')),
  str: ('', 'text', LONE),
  bytes: (b'', b'text', bytes([255])),
  bytearray: (bytearray(b'text'), bytearray([255])),
}


class Whole(int):
  """A number of a class of its own."""


class Widget(BaseObject):
  """Overloads a name for a text and for a number."""

  @overload(str)
  def put(self, value: str) -> tuple:
    return 'text', value

  @overload(float)
  def put(self, value: float) -> tuple:
    return 'number', value

  @overload(str, float, float)
  def put(self, *args) -> tuple:
    return args

  @overload(int, bool)
  def put(self, *args) -> tuple:
    return args


class TestCastTables(DispatchTest):
  """
  Whether a value converts is decided by 'typeCast' alone. For two
  builtin classes the dispatcher looks its converter up, and passes over
  a pair that never converts, so the tables must agree with it for every
  value of every pair.
  """

  def _tell(self, convert, *args) -> tuple:
    try:
      out = convert(*args)
    except (TypeError, ValueError) as exception:
      return 'refused', type(exception)
    return type(out), repr(out)

  def test_tables_agree_with_the_casts(self) -> None:
    pairs = [(t, s) for t, s in product(VALUES, VALUES) if t is not s]
    for table, cast in ((_WIDENING, _castWidening), (_CASTING, typeCast)):
      self.assertEqual({*table}, {(id(t), id(s)) for t, s in pairs})
      for target, source in pairs:
        if issubclass(source, target):
          #  A 'bool' is an 'int' and is never cast to one.
          continue
        convert = table[id(target), id(source)]
        for value in VALUES[source]:
          with self.subTest(target=target, value=value, cast=cast):
            expected = self._tell(cast, target, value)
            if convert is None:
              self.assertEqual(expected[0], 'refused')
            else:
              self.assertEqual(self._tell(convert, value), expected)

  def test_what_never_converts(self) -> None:
    numbers, texts = [*VALUES][:4], [*VALUES][4:]
    for number, text in product(numbers, texts):
      for table in (_WIDENING, _CASTING):
        self.assertIsNone(table[id(number), id(text)])
        self.assertIsNone(table[id(text), id(number)])
    for wide, narrow in ((float, int), (complex, float), (complex, bool)):
      self.assertIsNone(_WIDENING[id(narrow), id(wide)])
      self.assertIsNotNone(_WIDENING[id(wide), id(narrow)])
      self.assertIsNotNone(_CASTING[id(narrow), id(wide)])

  def test_calls_ask_no_cast(self) -> None:
    asked = []

    def watch(name: str) -> object:
      cast = getattr(_dispatcher, name)

      def watched(*args) -> object:
        asked.append((name, *args))
        return cast(*args)

      return mock.patch.object(_dispatcher, name, watched)

    widget = Widget()
    with watch('_castWidening'), watch('typeCast'):
      self.assertEqual(widget.put(7), ('number', 7.))
      self.assertIs(type(widget.put(7)[1]), float)
      self.assertEqual(widget.put(b'text'), ('text', 'text'))
      self.assertEqual(widget.put('a', 1, 2.5), ('a', 1., 2.5))
      self.assertEqual(widget.put(2., 1.), (2, True))
      self.assertIs(type(widget.put(2., 1.)[0]), int)
      self.assertEqual(asked, [])
      with self.assertRaises(DispatchException) as context:
        widget.put(2 ** 53 + 1)
      self.assertEqual(asked, [])
      #  A number of another class is asked about, one signature at a time.
      self.assertEqual(widget.put(Whole(3)), ('number', 3.))
      self.assertEqual(asked, [
        ('_castWidening', str, 3), ('typeCast', str, 3),
        ('_castWidening', float, 3), ('typeCast', float, 3),
      ])
    self.assertIs(context.exception.dispatch, Widget.__dict__['put'])
    self.assertEqual(context.exception.posArgs, (2 ** 53 + 1,))
    self.assertEqual(context.exception.keyArgs, {})
    self.assertIn('put', str(context.exception))

  def test_any_other_class_asks_the_cast(self) -> None:
    class Label:
      """Converts from a number."""

      @classmethod
      def __cast_as__(cls, value: object) -> object:
        return cls() if isinstance(value, int) else NotImplemented

    class Holder(BaseObject):
      @overload(float)
      def put(self, value: float) -> tuple:
        return 'number', value

      @overload(Label, str)
      def put(self, label: Label, text: str) -> tuple:
        return type(label), text

    holder = Holder()
    self.assertEqual(holder.put(Whole(3)), ('number', 3.))
    self.assertEqual(holder.put(5, 'a'), (Label, 'a'))
    self.assertEqual(holder.put(5, b'a'), (Label, 'a'))
