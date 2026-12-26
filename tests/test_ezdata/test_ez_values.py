"""
TestEZValues tests how the generated methods of 'EZData' read the values.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from typing import Any, Iterator
from unittest import mock

from worktoy.ezdata import EZData, EZField, EZHook, EZMeta, EZSpace
from worktoy.ezdata._ez_hook import _UNCHANGING
from worktoy.waitaminute import TypeException
from . import EzdataTest, Point2D


class TestEZValues(EzdataTest):
  """
  Comparing, ordering and hashing a dataclass reads its values, and each
  must read them in one step and not through the iteration of the
  instance, unless a project wrote an iteration of its own, which the
  three follow. A default that no code can change is handed out as it is,
  and any other is built for each instance.
  """

  def test_values_in_order(self) -> None:
    class Empty(EZData):
      pass

    class Lone(EZData):
      a = 1

    self.assertEqual(Empty.__ez_values__(Empty()), ())
    self.assertEqual(Lone.__ez_values__(Lone(5)), (5,))
    self.assertEqual(Point2D.__ez_values__(Point2D(3, 4)),
                     (*Point2D(3, 4),))
    dotted = type(EZData)('Dotted', (EZData,), {'a.b': 1, 'c': 2})
    self.assertEqual(dotted.__ez_values__(dotted()), (1, 2))
    self.assertEqual(dotted(), dotted(1, 2))

  def test_iteration_left_out(self) -> None:
    class Loud(EZData, frozen=True, ordered=True):
      a = 1
      b = 'x'

    first, second = Loud(1, 'x'), Loud(2, 'x')

    def fails(self: Any) -> Iterator:
      raise AssertionError('iterated')

    with mock.patch.object(Loud, '__iter__', fails):
      self.assertEqual(first, Loud(1, 'x'))
      self.assertNotEqual(first, second)
      self.assertEqual(hash(first), hash((1, 'x')))
      self.assertLess(first, second)
      self.assertGreaterEqual(second, first)
      with self.assertRaises(AssertionError) as context:
        _ = (*first,)
      self.assertEqual(str(context.exception), 'iterated')

  def test_iteration_of_a_project_followed(self) -> None:
    class FirstOnly(EZHook):
      @classmethod
      def iterFactory(cls) -> Any:
        def __iter__(self: Any) -> Iterator:
          yield getattr(self, next(iter(self.__ez_fields__)))

        return __iter__

    class FirstSpace(EZSpace):
      firstHook = FirstOnly()

    class FirstMeta(EZMeta):
      @classmethod
      def __prepare__(mcls, name_: str, bases_: tuple, **kw) -> EZSpace:
        return FirstSpace(mcls, name_, bases_, **kw)

    class Entry(EZData, metaclass=FirstMeta, frozen=True, ordered=True):
      key = 1
      note = 'none'

    one, other = Entry(1, 'a'), Entry(1, 'b')
    self.assertEqual([*one], [1])
    self.assertEqual(one, other)
    self.assertEqual(hash(one), hash((1,)))
    self.assertFalse(one < other)
    self.assertLess(one, Entry(2, 'a'))

  def test_factories_called_as_before(self) -> None:
    #  A project replaces a method by writing its factory, which takes
    #  nothing but the operator of an ordering.
    self.assertEqual(EZHook.eqFactory().__name__, '__eq__')
    self.assertEqual(EZHook.hashFactory().__name__, '__hash__')
    first, second = Point2D(1, 2), Point2D(1, 2)
    self.assertIs(EZHook.eqFactory()(first, second), True)
    self.assertEqual(EZHook.hashFactory()(first), hash((1, 2)))

  def test_values_of_the_class_of_the_instance(self) -> None:
    class Base(EZData):
      a = 1

    class Sub(Base):
      b = 2

    self.assertTrue(Base.__eq__(Sub(1, 2), Sub(1, 2)))
    self.assertFalse(Base.__eq__(Sub(1, 2), Sub(1, 3)))

  def test_default_that_cannot_change(self) -> None:
    built = []
    construct = EZField._construct

    def counting(fieldType: type, name: str, *args) -> Any:
      built.append(name)
      return construct(fieldType, name, *args)

    with mock.patch.object(EZField, '_construct', staticmethod(counting)):
      class Row(EZData):
        flag = EZField[bool](True)
        n = EZField[int](10 ** 30)
        x = EZField[float](0.5)
        z = EZField[complex](1j)
        text = EZField[str]('text')
        raw = EZField[bytes](b'raw')
        cast = EZField[float](1)
        wide = EZField[int](True)
        blank = EZField[str]()
        two = EZField[complex](1, 2)
        named = EZField[complex](real=1)
        items = EZField[list]([1])

    first, second = Row(), Row()
    names = ['cast', 'wide', 'blank', 'two', 'named', 'items']
    self.assertEqual(built, names * 2)
    self.assertEqual(first, second)
    self.assertEqual((first.n, first.text, first.raw),
                     (10 ** 30, 'text', b'raw'))
    self.assertIs(type(first.cast), float)
    self.assertIs(first.wide, True)
    self.assertEqual((first.two, first.named), (1 + 2j, 1 + 0j))
    self.assertIsNot(first.items, second.items)
    self.assertEqual(len(_UNCHANGING), 6)

  def test_default_of_any_other_class_apart(self) -> None:
    class YesMeta(type):
      """Its classes answer every question of equality with 'True'."""

      def __eq__(cls, other: object) -> bool:
        return True

      __hash__ = type.__hash__

    class Coin(metaclass=YesMeta):
      """A value that can change."""

    class Purse(EZData):
      coin = EZField[Coin](Coin())

    class Count(EZData, ordered=True):
      n = 1

    class Wrong(EZData):
      n = EZField[int](Coin())

    self.assertTrue(Coin == int)
    self.assertIsNot(Purse().coin, Purse().coin)
    with self.assertRaises(TypeException) as context:
      Purse(coin=5)
    self.assertEqual(context.exception.varName, 'coin')
    self.assertEqual(context.exception.actualObject, 5)
    self.assertIs(context.exception.actualType, int)
    self.assertIs(context.exception.expectedTypes[0], Coin)
    self.assertIn("'coin'", str(context.exception))
    with self.assertRaises(TypeException) as context:
      Wrong()
    self.assertEqual(context.exception.varName, 'n')
    self.assertIs(context.exception.actualType, Coin)
    self.assertIsInstance(context.exception.actualObject, Coin)
    self.assertEqual(context.exception.expectedTypes, (int,))
    self.assertIn("'n'", str(context.exception))
    #  Neither is taken for an instance of the class of the other.
    self.assertFalse(Count(1) == Coin())
    with self.assertRaises(TypeError) as context:
      _ = Count(1) < Coin()
    self.assertIn("'<' not supported", str(context.exception))

  def test_default_of_several_arguments_built(self) -> None:
    class Wrong(EZData):
      text = EZField[str]('text', 'utf-8')

    with self.assertRaises(TypeError) as context:
      Wrong()
    self.assertIn("default of the field 'text' could not be built",
                  str(context.exception))

  def test_every_field_given(self) -> None:
    built = []

    def makeOne(*args) -> list:
      built.append(args)
      return []

    with mock.patch.object(EZField, '_construct', staticmethod(makeOne)):
      class Pair(EZData):
        a = EZField[list]()
        b = EZField[list]()

    self.assertEqual((*Pair([1], [2]),), ([1], [2]))
    self.assertEqual(built, [])
    self.assertEqual((*Pair([1]),), ([1], []))
    self.assertEqual((*Pair(b=[2]),), ([], [2]))
    self.assertEqual([name for _, name, *__ in built], ['b', 'a'])
