"""
TestClaimingToEqual tests enumerations around which something claims to
equal whatever it is compared with.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from typing import Any

from worktoy.keenum import Kee, KeeMeta, KeeNum
from worktoy.waitaminute.keenum import KeeResolveError
from . import KeenumTest


class HueMeta(KeeMeta):
  """A metaclass whose enumerations claim to equal any other."""

  def __eq__(cls, other: object) -> bool:
    return True

  __hash__ = KeeMeta.__hash__


class Hue(HueMeta.keeNum):
  """An enumeration of that metaclass."""

  RED = Kee[str]('#f00')


class Warm(Hue):
  """An enumeration based on it."""

  ORANGE = Kee[str]('#fa0')


class French:
  """A lookup of names that is an object, and claims to equal any other."""

  def __call__(self, cls: type, identifier: str) -> Any:
    return cls.RED if identifier == 'rouge' else NotImplemented

  def __eq__(self, other: object) -> bool:
    return True

  __hash__ = object.__hash__


class SwitchMeta(type):
  """The metaclass of a class of values that takes the two truth values
  for its own, and claims to equal any other class."""

  def __eq__(cls, other: object) -> bool:
    return True

  __hash__ = type.__hash__

  def __instancecheck__(cls, obj: object) -> bool:
    return True if obj is True or obj is False else False


class Switch(metaclass=SwitchMeta):
  """The class of those values."""


class Grade(int):
  """A number that keeps a record of the numbers it is compared with."""

  compared = []

  def __eq__(self, other: object) -> bool:
    self.compared.extend((int(self), int(other)))
    return int.__eq__(self, other)

  __hash__ = int.__hash__


class TestClaimingToEqual(KeenumTest):
  """
  An enumeration tells its root, its bases, its own lookup of names and
  the type of its values by what they are, whatever they say of their
  equality. One taken for another because its author wrote an '__eq__'
  would lose its base, its lookup or a member without a word.
  """

  def test_metaclass(self) -> None:
    self.assertTrue(Hue == Warm)
    self.assertIs(Hue.base, Hue)
    self.assertIs(Warm.base, Hue)
    self.assertEqual(len(Hue.mroNum), 0)
    self.assertEqual(len(Warm.mroNum), 1)
    self.assertIs(Warm.mroNum[0], Hue)

  def test_own_lookup(self) -> None:
    class Color(KeeNum):
      RED = Kee[str]('#f00')
      _resolveFromName = classmethod(French())

    self.assertTrue(French() == KeeMeta._resolveFromName)
    self.assertTrue(Color.__custom_names__)
    self.assertIs(Color('rouge'), Color.RED)
    self.assertIs(Color['rouge'], Color.RED)
    with self.assertRaises(KeeResolveError) as context:
      Color('RED')
    self.assertIs(context.exception.keeNum, Color)
    self.assertEqual(context.exception.identifier, 'RED')
    self.assertIn('RED', str(context.exception))

  def test_value_type(self) -> None:
    class Light(KeeNum):
      OFF = Kee[Switch](False)
      ON = Kee[Switch](True)

    self.assertTrue(Switch == int)
    self.assertIs(Light(True), Light.ON)
    self.assertIs(Light(False), Light.OFF)
    self.assertIs(Light.fromValue(True), Light.ON)

  def test_member_from_value(self) -> None:
    class Agreeing(KeeNum):
      ONE = Kee[int](10)
      TWO = Kee[int](20)

      def __eq__(self, other: object) -> bool:
        return True

      __hash__ = KeeNum.__hash__

    self.assertTrue(Agreeing.TWO == NotImplemented)
    self.assertIs(Agreeing.fromValue(20), Agreeing.TWO)

  def test_member_from_own_lookup(self) -> None:
    class Nodding(KeeNum):
      ONE = Kee[int](10)
      TWO = Kee[int](20)

      @classmethod
      def _resolveFromName(cls, identifier: str) -> Any:
        return cls.TWO if identifier == 'zwei' else NotImplemented

      def __eq__(self, other: object) -> bool:
        return True

      __hash__ = KeeNum.__hash__

    self.assertTrue(Nodding.TWO == NotImplemented)
    self.assertIs(Nodding('zwei'), Nodding.TWO)
    self.assertIs(Nodding['zwei'], Nodding.TWO)

  def test_value_is_looked_up(self) -> None:
    class Mark(KeeNum):
      LOW = Kee[Grade](Grade(4))
      MIDDLE = Kee[Grade](Grade(7))
      HIGH = Kee[Grade](Grade(12))

    del Grade.compared[:]
    self.assertIs(Mark(Grade(12)), Mark.HIGH)
    self.assertEqual({*Grade.compared}, {12})
