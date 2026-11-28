"""
TestKeeBaseInt tests what 'int' of a member of an enumeration gives, and
what a member gives when used as an index, from 'worktoy.keenum'.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

import operator
import warnings

from worktoy.keenum import KeeNum, Kee
from worktoy.waitaminute.dispatch import TypeCastException
from . import KeenumTest, WeekDay, Shade, Bag


class Wide(int):
  """A subclass of 'int', for a value that is an 'int' without being
  exactly one."""


class Ratio(KeeNum):
  """An enumeration of floats, one whole and one not."""

  HALF = Kee[float](0.5)
  TWO = Kee[float](2.0)


class Phase(KeeNum):
  """An enumeration of complex numbers, one real and whole, one not."""

  REAL = Kee[complex](3 + 0j)
  TURNED = Kee[complex](3 + 1j)


class Switch(KeeNum):
  """An enumeration of the two truth values."""

  OFF = Kee[bool](False)
  ON = Kee[bool](True)


class Digit(KeeNum):
  """An enumeration whose values are texts that read as numbers."""

  SEVEN = Kee[str]('7')


class Span(KeeNum):
  """An enumeration whose values are instances of a subclass of 'int'."""

  NARROW = Kee[Wide](Wide(2))
  BROAD = Kee[Wide](Wide(7))


class TestKeeBaseInt(KeenumTest):
  """
  'int(member)' gives the value of the member where that value is a
  whole number, and a member whose value is an 'int' serves as an index
  by that value. The position of the member in its class plays no part
  in either, and neither gives a notice. A value that is no whole number
  is refused with 'TypeError', as Python refuses 'int' of an object that
  is no number: nothing is truncated and no text is parsed. The tests
  pin each on the fixtures and on small enumerations of their own, with
  the text of each refusal.
  """

  def assertIntRefused(self, member: KeeNum, typeName: str) -> None:
    """'int(member)' raises the 'TypeError' worded for 'member', chained
    from the refusal of 'typeCast'."""
    with self.assertRaises(TypeError) as context:
      int(member)
    expected = """Enumeration member '%s' converts to no 'int': its value
    of type '%s' is no whole number!""" % (member, typeName)
    self.assertEqual(str(context.exception), str.join(' ', expected.split()))
    self.assertIs(type(context.exception), TypeError)
    cause = context.exception.__cause__
    self.assertIsInstance(cause, TypeCastException)
    self.assertIs(cause.type_, int)
    self.assertIs(cause.arg, member.value)

  def assertIndexRefused(self, member: KeeNum, typeName: str) -> None:
    """'member' used as an index raises the 'TypeError' worded for it."""
    expected = """Enumeration member '%s' serves as no index: its value
    of type '%s' is no 'int'!""" % (member, typeName)
    expected = str.join(' ', expected.split())
    with self.assertRaises(TypeError) as context:
      operator.index(member)
    self.assertEqual(str(context.exception), expected)
    self.assertIs(type(context.exception), TypeError)
    with self.assertRaises(TypeError) as context:
      _ = ['a', 'b', 'c'][member]
    self.assertEqual(str(context.exception), expected)

  def test_int_gives_the_value(self) -> None:
    with warnings.catch_warnings(record=True) as log:
      warnings.simplefilter('always')
      values = [int(member) for member in Shade]
    self.assertEqual(values, [1, 5, 9])
    self.assertEqual(log, [])
    self.assertIs(type(Shade.MID.__int__()), int)

  def test_index_gives_the_value(self) -> None:
    with warnings.catch_warnings(record=True) as log:
      warnings.simplefilter('always')
      letter = 'abcdefghij'[Shade.MID]
      indexes = [operator.index(member) for member in Shade]
      counted = [*range(Shade.LIGHT)]
    self.assertEqual(letter, 'f')
    self.assertEqual(indexes, [1, 5, 9])
    self.assertEqual(counted, [0])
    self.assertEqual(log, [])
    self.assertIs(type(Shade.MID.__index__()), int)

  def test_whole_float_and_complex_convert(self) -> None:
    self.assertEqual(int(Ratio.TWO), 2)
    self.assertIs(type(Ratio.TWO.__int__()), int)
    self.assertEqual(int(Phase.REAL), 3)
    self.assertIs(type(Phase.REAL.__int__()), int)

  def test_int_refuses_what_is_no_whole_number(self) -> None:
    self.assertIntRefused(Ratio.HALF, 'float')
    self.assertIntRefused(Phase.TURNED, 'complex')
    self.assertIntRefused(WeekDay.WEDNESDAY, 'str')
    self.assertIntRefused(Digit.SEVEN, 'str')
    self.assertIntRefused(Bag.FEW, 'list')

  def test_index_refuses_what_is_no_int(self) -> None:
    self.assertIndexRefused(Ratio.TWO, 'float')
    self.assertIndexRefused(Ratio.HALF, 'float')
    self.assertIndexRefused(Phase.REAL, 'complex')
    self.assertIndexRefused(WeekDay.WEDNESDAY, 'str')
    self.assertIndexRefused(Digit.SEVEN, 'str')
    self.assertIndexRefused(Bag.FEW, 'list')

  def test_bool_value_is_its_number(self) -> None:
    with warnings.catch_warnings(record=True) as log:
      warnings.simplefilter('always')
      numbers = [int(member) for member in Switch]
      letter = 'ab'[Switch.ON]
    self.assertEqual(numbers, [0, 1])
    self.assertEqual(letter, 'b')
    self.assertEqual(log, [])
    self.assertIs(type(Switch.ON.__int__()), int)
    self.assertIs(type(Switch.ON.__index__()), int)

  def test_int_subclass_value_gives_a_plain_int(self) -> None:
    self.assertIs(type(Span.BROAD.value), Wide)
    self.assertEqual(int(Span.BROAD), 7)
    self.assertIs(type(Span.BROAD.__int__()), int)
    self.assertEqual('abcdefgh'[Span.BROAD], 'h')
    self.assertIs(type(Span.BROAD.__index__()), int)
