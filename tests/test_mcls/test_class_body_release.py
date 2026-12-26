"""
TestClassBodyRelease tests that a class statement keeps nothing alive of
the function it runs in.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

import gc
import weakref

from worktoy.mcls import BaseObject
from . import MclsTest

SEATS = 5


class Held:
  """An object of the function, whose end is watched."""


class TestClassBodyRelease(MclsTest):
  """
  A name the class body did not bind is looked up in its namespace first,
  which answers with a 'KeyError', and Python then finds it among the
  global names. Every class body reads one, '__name__', for its
  '__module__'. The namespace has to let go of that 'KeyError', since the
  exception holds the frames it passed through, and with them everything
  the function around the class statement holds.
  """

  def setUp(self) -> None:
    super().setUp()
    gc.disable()
    self.addCleanup(gc.enable)

  def test_global_name_read(self) -> None:
    def make() -> tuple:
      held = Held()

      class Car(BaseObject):
        seats = SEATS

      return weakref.ref(held), Car.seats

    ref, seats = make()
    self.assertEqual(seats, 5)
    self.assertIsNone(ref())

  def test_no_name_read(self) -> None:
    def make() -> weakref.ref:
      held = Held()

      class Car(BaseObject):
        """A body reading '__name__' alone."""

      return weakref.ref(held)

    self.assertIsNone(make()())

  def test_name_nobody_has(self) -> None:
    def make() -> tuple:
      held = Held()
      text = None
      try:
        class Car(BaseObject):
          seats = nobodyHasThis  # NOQA
      except NameError as nameError:
        text = str(nameError)
      return weakref.ref(held), text

    ref, text = make()
    self.assertIn('nobodyHasThis', text)
    self.assertIsNone(ref())

  def test_bound_key_error_read(self) -> None:
    error = KeyError('a value like any other')

    class Car(BaseObject):
      first = error
      second = first

    self.assertIs(Car.second, error)
