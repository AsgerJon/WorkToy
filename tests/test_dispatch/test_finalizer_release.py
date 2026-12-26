"""
TestFinalizerRelease tests that an overloaded call which raises keeps
nothing alive once its exception is caught.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

import gc
import weakref
from typing import Callable

from worktoy.dispatch import overload
from worktoy.mcls import BaseObject
from worktoy.waitaminute.dispatch import DispatchException
from . import DispatchTest


class Held:
  """An object of the caller, whose end is watched."""


class Gate(BaseObject):
  """Refuses a negative number. Its finalizer raises nothing."""

  @overload(int)
  def enter(self, number: int) -> int:
    if number < 0:
      raise ValueError('negative')
    return number

  @overload.finalize
  def enter(self, *args) -> None:
    pass


class Latch(BaseObject):
  """Refuses a negative number, and its finalizer raises every time."""

  @overload(int)
  def enter(self, number: int) -> int:
    if number < 0:
      raise ValueError('negative')
    return number

  @overload.finalize
  def enter(self, *args) -> None:
    raise KeyError('final')


class Fence(BaseObject):
  """Refuses every number, and has no finalizer."""

  @overload(int)
  def enter(self, number: int) -> int:
    raise ValueError('closed')


class TestFinalizerRelease(DispatchTest):
  """
  Python lets go of an exception as the 'except' clause catching it ends,
  and with it of everything the functions on the way held. An overloaded
  name with a finalizer has to keep the exception of the call until the
  finalizer has run, so that one the finalizer raises is chained from it,
  and has to let go of it then. Otherwise the exception and the frame hold
  each other, and an object that does something as it ends, as a file that
  is closed, waits for the garbage collector.
  """

  def setUp(self) -> None:
    super().setUp()
    gc.disable()
    self.addCleanup(gc.enable)

  @staticmethod
  def _callBeside(call: Callable) -> tuple:
    """Hold an object while 'call' raises, and give a weak reference to it,
    with the classes of the exception and of what it is chained from."""
    held = Held()
    kinds = None
    try:
      call()
    except Exception as exception:
      kinds = type(exception), type(exception.__cause__)
    return weakref.ref(held), kinds

  def test_call_raises(self) -> None:
    ref, kinds = self._callBeside(lambda: Gate().enter(-1))
    self.assertEqual(kinds, (ValueError, type(None)))
    self.assertIsNone(ref())

  def test_call_refused(self) -> None:
    ref, kinds = self._callBeside(lambda: Gate().enter('one'))
    self.assertEqual(kinds, (DispatchException, type(None)))
    self.assertIsNone(ref())

  def test_finalizer_raises(self) -> None:
    ref, kinds = self._callBeside(lambda: Latch().enter(1))
    self.assertEqual(kinds, (KeyError, type(None)))
    self.assertIsNone(ref())

  def test_both_raise(self) -> None:
    ref, kinds = self._callBeside(lambda: Latch().enter(-1))
    self.assertEqual(kinds, (KeyError, ValueError))
    self.assertIsNone(ref())

  def test_no_finalizer(self) -> None:
    ref, kinds = self._callBeside(lambda: Fence().enter(1))
    self.assertEqual(kinds, (ValueError, type(None)))
    self.assertIsNone(ref())

  def test_nothing_raised(self) -> None:
    ref, kinds = self._callBeside(lambda: Gate().enter(1))
    self.assertIsNone(kinds)
    self.assertIsNone(ref())
