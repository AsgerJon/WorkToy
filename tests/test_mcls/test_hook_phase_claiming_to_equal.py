"""
TestHookPhaseClaimingToEqual tests a phase set on a hook that claims to
equal whatever it is compared with.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from typing import Any

from worktoy.mcls import BaseMeta, BaseSpace
from worktoy.mcls.space_hooks import AbstractSpaceHook
from . import MclsTest


class Phase:
  """A 'setItemPhase' noting each name, equal to anything by its word."""

  def __init__(self) -> None:
    self.names = []

  def __call__(self, key: str, val: Any, old: Any = None) -> bool:
    self.names.append(key)
    return False

  def __eq__(self, other: object) -> bool:
    return True

  __hash__ = object.__hash__


class TestHookPhaseClaimingToEqual(MclsTest):
  """
  A namespace runs a hook in the phases it takes part in, and leaves out
  one whose phase is that of 'AbstractSpaceHook', which does nothing. A
  phase set on the hook object takes part, and must be told from the one
  that does nothing by what it is and not by what it claims.
  """

  def test_phase_runs(self) -> None:
    phase = Phase()
    self.assertTrue(phase == AbstractSpaceHook.setItemPhase)
    noting = AbstractSpaceHook()
    noting.setItemPhase = phase

    class NotingSpace(BaseSpace):
      notingHook = noting

    class NotingMeta(BaseMeta):
      @classmethod
      def __prepare__(mcls, name_: str, bases_: tuple, **kwargs) -> Any:
        return NotingSpace(mcls, name_, bases_, **kwargs)

    class Car(metaclass=NotingMeta):
      seats = 5

    self.assertEqual(Car.seats, 5)
    self.assertIn('seats', phase.names)
