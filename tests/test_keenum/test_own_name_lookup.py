"""
TestOwnNameLookup tests an enumeration that finds its members by name in a
way of its own.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from typing import Any

from worktoy.keenum import Kee, KeeBox, KeeMeta, KeeNum
from worktoy.mcls import BaseObject
from worktoy.waitaminute.keenum import KeeResolveError
from . import KeenumTest, WeekDay


class Text(str):
  """A text of a class of its own."""


class ExactMeta(KeeMeta):
  """A metaclass whose enumerations take a name as it is written."""

  def _resolveFromName(cls, identifier: str) -> Any:
    for member in cls:
      if member.name == identifier:
        return member
    return NotImplemented


class Key(ExactMeta.keeNum, strictCase=False):
  """An enumeration of that metaclass."""

  Dead_a = Kee[int](101)
  Tab = Kee[int](102)


class Color(KeeNum):
  """An enumeration that writes the lookup itself, and knows French."""

  RED = Kee[str]('#f00')
  BLUE = Kee[str]('#00f')

  @classmethod
  def _resolveFromName(cls, identifier: str) -> Any:
    names = dict(rouge=cls.RED, bleu=cls.BLUE)
    if identifier in names:
      return names[identifier]
    return NotImplemented


class Shade(Color):
  """An enumeration based on it."""

  GREEN = Kee[str]('#0f0')


class Coin(KeeNum):
  """An enumeration whose lookup is a staticmethod."""

  CENT = Kee[int](1)

  @staticmethod
  def _resolveFromName(identifier: str) -> Any:
    return Coin.CENT if identifier == 'penny' else NotImplemented


class TestOwnNameLookup(KeenumTest):
  """
  A plain text is looked up in the table of names straight away, unless a
  metaclass or an enumeration writes '_resolveFromName' anew. Its own
  lookup is then asked for every text, by a call, by a subscript and by a
  box alike, and what it answers with 'NotImplemented' goes on to the
  further steps. An own lookup passed over without a word would give one
  answer here and another there.
  """

  def assertUnknown(self, cls: type, identifier: str) -> None:
    for resolve in (cls, cls.__getitem__):
      with self.assertRaises(KeeResolveError) as context:
        resolve(identifier)
      self.assertIs(context.exception.keeNum, cls)
      self.assertEqual(context.exception.identifier, identifier)
      self.assertIn(identifier, str(context.exception))

  def test_on_the_metaclass(self) -> None:
    for name in ('Dead_a', Text('Dead_a')):
      self.assertIs(Key(name), Key.Dead_a)
      self.assertIs(Key[name], Key.Dead_a)
    for name in ('DEAD_A', 'dead_a', 'tab'):
      with self.subTest(name=name):
        self.assertUnknown(Key, name)

  def test_on_the_enumeration(self) -> None:
    for name in ('rouge', Text('rouge')):
      self.assertIs(Color(name), Color.RED)
      self.assertIs(Color[name], Color.RED)
    for name in ('RED', 'red'):
      with self.subTest(name=name):
        self.assertUnknown(Color, name)

  def test_the_further_steps(self) -> None:
    self.assertIs(Color('#00f'), Color.BLUE)
    self.assertIs(Color[1], Color.BLUE)
    self.assertIs(Key(102), Key.Tab)
    self.assertIs(Color(Color.RED), Color.RED)

  def test_inherited(self) -> None:
    self.assertIs(Shade['bleu'], Shade.BLUE)
    self.assertIs(Shade('#0f0'), Shade.GREEN)
    self.assertUnknown(Shade, 'GREEN')

  def test_staticmethod(self) -> None:
    self.assertIs(Coin['penny'], Coin.CENT)
    self.assertIs(Coin('penny'), Coin.CENT)
    self.assertUnknown(Coin, 'CENT')

  def test_box_agrees(self) -> None:
    class Car(BaseObject):
      first = KeeBox[Color]('rouge')
      second = KeeBox[Color]('rouge')

    car = Car()
    self.assertIs(car.first, Color.RED)
    car.second = 'bleu'
    self.assertIs(car.second, Color.BLUE)

  def test_asked_only_where_written(self) -> None:
    self.assertFalse(WeekDay.__custom_names__)
    self.assertFalse(KeeNum.__custom_names__)
    for cls in (Key, Color, Shade, Coin):
      with self.subTest(cls=cls.__name__):
        self.assertTrue(cls.__custom_names__)

  def test_taken_back(self) -> None:
    class Plain(Color):
      _resolveFromName = classmethod(KeeMeta._resolveFromName)

    self.assertFalse(Plain.__custom_names__)
    self.assertIs(Plain['red'], Plain.RED)
    self.assertUnknown(Plain, 'rouge')
