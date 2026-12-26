"""
TestClassesClaimingToEqual tests overloads of classes whose metaclass says
that they equal any other.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from worktoy.core.sentinels import ARGS
from worktoy.dispatch import overload
from worktoy.mcls import BaseObject
from worktoy.waitaminute.dispatch import DispatchException
from . import DispatchTest


class Agreeable(type):
  """A metaclass whose classes claim to equal whatever they are compared
  with."""

  def __eq__(cls, other: object) -> bool:
    return True

  __hash__ = type.__hash__


class Tea(metaclass=Agreeable):
  """One class."""


class Coffee(metaclass=Agreeable):
  """Another, which is neither based on the first nor its base."""


class TestClassesClaimingToEqual(DispatchTest):
  """
  A signature is held against the classes of a call themselves, whatever
  their metaclass says of their equality. An argument must never pass for
  one of the class a signature names because its own class claims to equal
  that one, and an overload of a subclass must not take a call of the base
  for that reason.
  """

  def test_they_do_claim_it(self) -> None:
    self.assertTrue(Tea == Coffee)
    self.assertIsNot(Tea, Coffee)
    self.assertNotIsInstance(Coffee(), Tea)

  def test_tail_of_two_classes(self) -> None:
    class Tray(BaseObject):
      @overload(ARGS[Tea])
      def carry(self, *cups) -> int:
        return len(cups)

    tray, tea, coffee = Tray(), Tea(), Coffee()
    self.assertEqual(tray.carry(tea, tea), 2)
    with self.assertRaises(DispatchException) as context:
      tray.carry(tea, coffee)
    self.assertIs(context.exception.dispatch, Tray.__dict__['carry'])
    self.assertEqual((*context.exception.posArgs,), (tea, coffee))
    self.assertEqual(context.exception.keyArgs, dict())
    self.assertIn('carry', str(context.exception))

  def test_signature_of_the_base_keeps_its_call(self) -> None:
    class Tray(BaseObject):
      @overload(Coffee, int)
      def carry(self, cup: Coffee, count: int) -> str:
        return 'coffee, count'

      @overload(int, Coffee)
      def carry(self, count: int, cup: Coffee) -> str:
        return 'count, coffee'

    class TeaTray(Tray):
      @overload(Tea, ARGS[int])
      def carry(self, *args) -> str:
        return 'tea, counts'

      @overload(int, ARGS[Tea])
      def carry(self, *args) -> str:
        return 'count, teas'

    tray = TeaTray()
    self.assertEqual(tray.carry(Coffee(), 1), 'coffee, count')
    self.assertEqual(tray.carry(1, Coffee()), 'count, coffee')
    self.assertEqual(tray.carry(Tea(), 1), 'tea, counts')
    self.assertEqual(tray.carry(1, Tea()), 'count, teas')
