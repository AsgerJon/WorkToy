"""
TestOverloadsClaimingToEqual tests two callables of one signature that
claim to be equal.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from typing import Any

from worktoy.dispatch import Dispatcher, TypeSig, overload
from worktoy.mcls import BaseObject
from worktoy.waitaminute.dispatch import DuplicateSignature
from . import MclsTest


class Answer:
  """A callable that claims to equal whatever it is compared with."""

  def __init__(self, text: str) -> None:
    self.text = text

  def __call__(self, *args) -> str:
    return self.text

  def __eq__(self, other: object) -> bool:
    return True

  __hash__ = object.__hash__


class Echo(Answer):
  """An 'Answer' that gives back what it is called with."""

  def __call__(self, *args) -> tuple:
    return (self.text, *args)


class TestOverloadsClaimingToEqual(MclsTest):
  """
  One declaration reached twice is harmless, and two at one signature leave
  dispatch undecided. Which it is goes by the callables themselves, whatever
  they claim, in a class body and in a dispatcher filled by hand.
  """

  FOUR = (int, str, bytes, float)

  def _refused(self, declare: Any, first: Answer, second: Answer) -> None:
    with self.assertRaises(DuplicateSignature) as context:
      declare(first, second)
    self.assertIs(context.exception.existing, first)
    self.assertIs(context.exception.duplicate, second)
    self.assertEqual({*context.exception.sig}, {*self.FOUR})
    self.assertIn('int', str(context.exception))

  def test_in_a_class_body(self) -> None:
    def twice(first: Answer, second: Answer) -> type:
      class Twice(BaseObject):
        take = overload(*self.FOUR)(first)
        take = overload(*self.FOUR)(second)

      return Twice

    def flexible(first: Answer, second: Answer) -> type:
      class Flexible(BaseObject):
        take = overload.flex(*self.FOUR)(first)
        take = overload(*self.FOUR)(second)

      return Flexible

    first, second = Answer('first'), Answer('second')
    self.assertTrue(first == second)
    for declare in (twice, flexible):
      with self.subTest(declare=declare.__name__):
        self._refused(declare, first, second)
        self.assertEqual(declare(first, first)().take(1, 'a', b'b', 2.),
                         'first')

  def test_in_a_dispatcher_filled_by_hand(self) -> None:
    def concrete(first: Answer, second: Answer) -> None:
      dispatcher = Dispatcher()
      dispatcher.addFlexSigFunc(TypeSig(*self.FOUR), first)
      dispatcher.addSigFunc(TypeSig(*self.FOUR), second)

    def flexible(first: Answer, second: Answer) -> None:
      dispatcher = Dispatcher()
      dispatcher.addSigFunc(TypeSig(*self.FOUR), first)
      dispatcher.addFlexSigFunc(TypeSig(*self.FOUR), second)

    first, second = Answer('first'), Answer('second')
    for declare in (concrete, flexible):
      with self.subTest(declare=declare.__name__):
        self._refused(declare, first, second)
        self.assertIsNone(declare(first, first))

  def test_each_called_as_its_own_kind(self) -> None:
    ofClass, ofInstance = Echo('class'), Echo('instance')

    class Mixed(BaseObject):
      take = classmethod(overload(int)(ofClass))
      take = overload(str)(ofInstance)

    mixed = Mixed()
    self.assertTrue(ofClass == ofInstance)
    self.assertEqual(mixed.take(1), ('class', Mixed, 1))
    self.assertEqual(mixed.take('a'), ('instance', mixed, 'a'))
    self.assertEqual(Mixed.take(1), ('class', Mixed, 1))
