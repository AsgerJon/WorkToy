"""
TestOverloadsClaimingToEqual tests two callables of one signature that
claim to be equal.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from typing import Any

from worktoy.core.sentinels import ARGS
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

    def flexibleAfter(first: Answer, second: Answer) -> type:
      class FlexibleAfter(BaseObject):
        take = overload(*self.FOUR)(first)
        self.lines.append('first')
        take = overload.flex(*self.FOUR)(second)
        self.lines.append('second')

      return FlexibleAfter

    def flexibleTwice(first: Answer, second: Answer) -> type:
      class FlexibleTwice(BaseObject):
        take = overload.flex(*self.FOUR)(first)
        take = overload.flex(*self.FOUR)(second)

      return FlexibleTwice

    first, second = Answer('first'), Answer('second')
    self.assertTrue(first == second)
    for declare in (twice, flexible, flexibleAfter, flexibleTwice):
      self.lines = []
      with self.subTest(declare=declare.__name__):
        self._refused(declare, first, second)
        self.assertNotIn('second', self.lines)
        self.assertEqual(declare(first, first)().take(1, 'a', b'b', 2.),
                         'first')

  def test_each_role_once(self) -> None:
    def tail(first: Answer, second: Answer) -> type:
      class Tail(BaseObject):
        take = overload(int, ARGS[str])(first)
        take = overload(int, ARGS[str])(second)

      return Tail

    def fallback(first: Answer, second: Answer) -> type:
      class Fallback(BaseObject):
        take = overload.fallback(first)
        take = overload.fallback(second)

      return Fallback

    def finalizer(first: Answer, second: Answer) -> type:
      class Finalizer(BaseObject):
        take = overload(int, str)(first)
        take = overload.finalize(first)
        take = overload.finalize(second)

      return Finalizer

    first, second = Answer('first'), Answer('second')
    roles = {tail: 'int', fallback: 'fallback', finalizer: 'finalizer'}
    for declare, word in roles.items():
      with self.subTest(declare=declare.__name__):
        with self.assertRaises(DuplicateSignature) as context:
          declare(first, second)
        self.assertIs(context.exception.existing, first)
        self.assertIs(context.exception.duplicate, second)
        self.assertIn(word, str(context.exception.sig))
        self.assertIn(word, str(context.exception))
        self.assertEqual(declare(first, first)().take(1, 'a'), 'first')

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

    class OfClass(BaseObject):
      take = classmethod(overload(int)(ofClass))
      take = classmethod(overload(str)(ofInstance))

    self.assertEqual(OfClass().take(1), ('class', OfClass, 1))
    self.assertEqual(OfClass().take('a'), ('instance', OfClass, 'a'))
    self.assertEqual(OfClass.take('a'), ('instance', OfClass, 'a'))
