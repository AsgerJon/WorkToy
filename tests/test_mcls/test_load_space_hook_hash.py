"""
TestLoadSpaceHookHash tests what 'LoadSpaceHook' from
'worktoy.mcls.space_hooks' does for the hash of a class that inherits an
overloaded '__eq__'.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from typing import TYPE_CHECKING

from worktoy.core.sentinels import THIS
from worktoy.dispatch import abstract, overload, Dispatcher
from worktoy.mcls import ABCObject, BaseObject
from . import MclsTest

if TYPE_CHECKING:  # pragma: no cover, no mutate
  from typing import Any


class TestLoadSpaceHookHash(MclsTest):
  """
  Python takes a class body holding '__eq__' and no '__hash__' for one
  that gave up its hash. Every class has a dispatcher of its own for each
  overloaded name it inherits, so a subclass that wrote neither must still
  hash as Python would have it inherit. The tests pin that beside plain
  Python: for a subclass and a deeper chain, a mixin listed first, a base
  that is unhashable itself, an overloaded '__hash__', and a class that
  may be abstract. A body writing '__eq__' itself gives up its hash, as in
  Python.
  """

  def _assertUnhashable(self, cls: type) -> None:
    """Asserts that the objects of 'cls' have no hash."""
    self.assertIsNone(cls.__hash__)
    with self.assertRaises(TypeError):
      hash(cls())

  def test_subclass_hashes_as_its_base(self) -> None:
    class PlainPoint:
      def __init__(self, x: int) -> None:
        self.x = x

      def __eq__(self, other: Any) -> bool:
        return True if self.x == other.x else False

      def __hash__(self) -> int:
        return hash(self.x)

    class PlainPixel(PlainPoint):
      """Writes neither."""

    class Point(BaseObject):
      def __init__(self, x: int) -> None:
        self.x = x

      @overload(THIS)
      def __eq__(self, other: Any) -> bool:
        return True if self.x == other.x else False

      def __hash__(self) -> int:
        return hash(self.x)

    class Pixel(Point):
      """Writes neither."""

    for base, cls in ((PlainPoint, PlainPixel), (Point, Pixel)):
      with self.subTest(cls=cls.__name__):
        self.assertIs(cls.__hash__, base.__hash__)
        self.assertEqual(hash(cls(7)), hash(7))
        self.assertEqual(len({cls(7), cls(7), cls(8)}), 2)
        self.assertEqual({cls(7): 'seven'}[cls(7)], 'seven')

  def test_deeper_chain(self) -> None:
    class Base(BaseObject):
      @overload(THIS)
      def __eq__(self, other: Any) -> bool:
        """Never asked."""

      def __hash__(self) -> int:
        return 1

    class Middle(Base):
      """Writes neither."""

    class Leaf(Middle):
      """Writes neither."""

    class Own(Middle):
      def __hash__(self) -> int:
        return 2

    class Last(Own):
      """Writes neither."""

    hashes = [hash(cls()) for cls in (Base, Middle, Leaf, Own, Last)]
    self.assertEqual(hashes, [1, 1, 1, 2, 2])

  def test_nearest_class_along_the_order(self) -> None:
    class Salted:
      def __hash__(self) -> int:
        return 3

    class PlainBase:
      def __eq__(self, other: Any) -> bool:
        """Never asked."""

      def __hash__(self) -> int:
        return 1

    class Base(BaseObject):
      @overload(int)
      def __eq__(self, other: int) -> bool:
        """Never asked."""

      def __hash__(self) -> int:
        return 1

    for base in (PlainBase, Base):
      with self.subTest(base=base.__name__):
        class First(Salted, base):
          """The mixin is ahead."""

        class Second(base, Salted):
          """The mixin is behind."""

        self.assertEqual((hash(First()), hash(Second())), (3, 1))

  def test_diamond_past_an_empty_class(self) -> None:
    class PlainTop:
      def __eq__(self, other: Any) -> bool:
        """Never asked."""

      def __hash__(self) -> int:
        return 1

    class Top(BaseObject):
      @overload(int)
      def __eq__(self, other: int) -> bool:
        """Never asked."""

      def __hash__(self) -> int:
        return 1

    for top in (PlainTop, Top):
      with self.subTest(top=top.__name__):
        class Empty(top):
          """Writes neither, and hashes as the top does."""

        class Own(top):
          def __hash__(self) -> int:
            return 5

        class Bottom(Empty, Own):
          """Finds the hash of 'Own' ahead of that of the top."""

        class Below(Bottom):
          """One step further."""

        hashes = [hash(cls()) for cls in (Empty, Own, Bottom, Below)]
        self.assertEqual(hashes, [1, 5, 5, 5])

  def test_unhashable_base(self) -> None:
    class PlainLoose:
      def __eq__(self, other: Any) -> bool:
        """Never asked."""

    class PlainTight(PlainLoose):
      """Writes neither."""

    class Loose(BaseObject):
      @overload(int)
      def __eq__(self, other: int) -> bool:
        """Never asked."""

    class Tight(Loose):
      """Writes neither."""

    for cls in (PlainLoose, PlainTight, Loose, Tight):
      with self.subTest(cls=cls.__name__):
        self._assertUnhashable(cls)

  def test_body_writing_eq_gives_up_the_hash(self) -> None:
    class Base(BaseObject):
      @overload(int)
      def __eq__(self, other: int) -> bool:
        """Never asked."""

      def __hash__(self) -> int:
        return 1

    class Overloading(Base):
      @overload(str)
      def __eq__(self, other: str) -> bool:
        """Never asked."""

    class FallingBack(Base):
      @overload.fallback
      def __eq__(self, other: Any) -> bool:
        """Never asked."""

    class Plainly(Base):
      def __eq__(self, other: Any) -> bool:
        """Never asked."""

    class Below(Overloading):
      """Writes neither."""

    class Both(Overloading):
      @overload(bytes)
      def __eq__(self, other: bytes) -> bool:
        """Never asked."""

      def __hash__(self) -> int:
        return 4

    for cls in (Overloading, FallingBack, Plainly, Below):
      with self.subTest(cls=cls.__name__):
        self._assertUnhashable(cls)
    self.assertEqual((hash(Base()), hash(Both())), (1, 4))

  def test_overloaded_hash(self) -> None:
    class Base(BaseObject):
      @overload(int)
      def __eq__(self, other: int) -> bool:
        """Never asked."""

      @overload()
      def __hash__(self) -> int:
        return 5

    class Sub(Base):
      """Writes neither."""

    self.assertIsInstance(Sub.__dict__['__hash__'], Dispatcher)
    self.assertIsNot(Sub.__dict__['__hash__'], Base.__dict__['__hash__'])
    self.assertEqual((hash(Base()), hash(Sub())), (5, 5))

  def test_abstract_class(self) -> None:
    class Model(ABCObject):
      @overload(THIS)
      def __eq__(self, other: Any) -> bool:
        """Never asked."""

      def __hash__(self) -> int:
        return 6

      @abstract
      def rowCount(self) -> int: ...

    class Names(Model):
      def rowCount(self) -> int:
        return 3

    self.assertEqual(Names().rowCount(), 3)
    self.assertEqual(hash(Names()), 6)

  def test_abstract_hash(self) -> None:
    class Model(ABCObject):
      @overload(THIS)
      def __eq__(self, other: Any) -> bool:
        """Never asked."""

      @abstract
      def __hash__(self) -> int: ...

    class Below(Model):
      """Writes neither."""

    record = Below.__dict__['__hash__']
    self.assertIs(record, Model.__dict__['__hash__'])
    self.assertIs(record.__declaring_class__, Model)
    self.assertEqual(Below.__missing_implementations__, ('__hash__',))

  def test_without_eq_nothing_is_written(self) -> None:
    class Base(BaseObject):
      @overload(int)
      def size(self, n: int) -> int:
        return n

      def __hash__(self) -> int:
        return 7

    class Sub(Base):
      """Inherits an overloaded name that is not '__eq__'."""

    self.assertEqual(Sub().size(2), 2)
    self.assertNotIn('__hash__', Sub.__dict__)
    self.assertEqual(hash(Sub()), 7)
