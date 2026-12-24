"""
TestDispatcherExactTails tests the calls whose arguments match a
signature ending in an 'ARGS' by their exact classes.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from worktoy.core.sentinels import ARGS
from worktoy.dispatch import overload
from worktoy.mcls import BaseObject
from . import DispatchTest


class TestDispatcherExactTails(DispatchTest):
  """
  A call is matched by the exact classes of its arguments before it is
  matched as instances, and a signature ending in an 'ARGS' takes part in
  that first step: it takes a call matching it exactly although a
  signature written before it accepts the arguments as instances. Each
  class here declares such a signature first, which would answer if the
  step were passed over.
  """

  def test_tail(self) -> None:
    class Tail(BaseObject):
      @overload(object)
      def f(self, item: object) -> str:
        return 'object'

      @overload(ARGS[int])
      def f(self, *numbers: int) -> str:
        return 'numbers'

    self.assertEqual(Tail().f(1), 'numbers')
    self.assertEqual(Tail().f(True), 'object')
    self.assertEqual(Tail().f('a'), 'object')

  def test_tail_left_empty(self) -> None:
    class Prefix(BaseObject):
      @overload(object)
      def f(self, item: object) -> str:
        return 'object'

      @overload(int, ARGS[str])
      def f(self, number: int, *words: str) -> str:
        return 'number'

    self.assertEqual(Prefix().f(1), 'number')
    self.assertEqual(Prefix().f(True), 'object')

  def test_two_lengths_of_prefix(self) -> None:
    class LongLast(BaseObject):
      @overload(int, object)
      def f(self, number: int, item: object) -> str:
        return 'object'

      @overload(ARGS[int])
      def f(self, *numbers: int) -> str:
        return 'short'

      @overload(int, ARGS[int])
      def f(self, number: int, *numbers: int) -> str:
        return 'long'

    class ShortLast(BaseObject):
      @overload(int, object)
      def f(self, number: int, item: object) -> str:
        return 'object'

      @overload(int, ARGS[int])
      def f(self, number: int, *numbers: int) -> str:
        """The one below takes every call this one would."""

      @overload(ARGS[int])
      def f(self, *numbers: int) -> str:
        return 'short'

    self.assertEqual(LongLast().f(), 'short')
    self.assertEqual(LongLast().f(1, 2), 'long')
    self.assertEqual(ShortLast().f(1, 2), 'short')
    for cls in (LongLast, ShortLast):
      with self.subTest(cls=cls.__name__):
        self.assertEqual(cls().f(1, True), 'object')

  def test_beside_a_flexible_one(self) -> None:
    class Both(BaseObject):
      @overload(object, object, object, object)
      def f(self, *items: object) -> str:
        return 'object'

      @overload(int, str, float, ARGS[bytes])
      def f(self, *items: object) -> str:
        return 'tail'

      @overload.flex(int, str, float, bytes)
      def f(self, *items: object) -> str:
        return 'flexible'

    self.assertEqual(Both().f(1, 'a', 0.5, b'b'), 'flexible')
    self.assertEqual(Both().f(b'b', 1, 'a', 0.5), 'flexible')
    self.assertEqual(Both().f(1, 'a', 0.5, b'b', b'c'), 'tail')
    self.assertEqual(Both().f(True, 'a', 0.5, b'b'), 'object')

  def test_nearer_than_a_flexible_one(self) -> None:
    class Far(BaseObject):
      @overload.flex(int, str, float, bytes)
      def f(self, *items: object) -> str:
        return 'flexible'

    class Near(Far):
      @overload(object, object, object, object)
      def f(self, *items: object) -> str:
        return 'object'

      @overload(int, str, float, ARGS[bytes])
      def f(self, *items: object) -> str:
        return 'tail'

    self.assertEqual(Far().f(1, 'a', 0.5, b'b'), 'flexible')
    self.assertEqual(Near().f(1, 'a', 0.5, b'b'), 'tail')
    self.assertEqual(Near().f(b'b', 1, 'a', 0.5), 'object')

  def test_farther_than_a_flexible_one(self) -> None:
    class Far(BaseObject):
      @overload(int, str, float, ARGS[bytes])
      def f(self, *items: object) -> str:
        return 'tail'

    class Near(Far):
      @overload(object, object, object, object)
      def f(self, *items: object) -> str:
        return 'object'

      @overload.flex(int, str, float, bytes)
      def f(self, *items: object) -> str:
        return 'flexible'

    self.assertEqual(Far().f(1, 'a', 0.5, b'b'), 'tail')
    self.assertEqual(Near().f(1, 'a', 0.5, b'b'), 'flexible')
    self.assertEqual(Near().f(True, 'a', 0.5, b'b'), 'object')
