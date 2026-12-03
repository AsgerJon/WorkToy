"""
PromiseBodyChecks promises the checks the namespace of a worktoy class
runs on its body, from 'worktoy.mcls'.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from unittest import TestCase

from worktoy.mcls import BaseObject


class PromiseBodyChecks(TestCase):
  """
  A worktoy class checks its body as it runs, and what it refuses there
  is in 'design/refusals/mcls/promise_body_checks.py'. One of those
  checks has a way through: a class that does mean to define '__del__'
  is declared with the class keyword 'trustMeBro=True', and keeps its
  '__del__'. Source: the 'NamespaceHook' docstring.
  """

  def test_finalizer(self) -> None:
    class Trusted(BaseObject, trustMeBro=True):
      def __del__(self) -> None:
        pass

    self.assertTrue(callable(Trusted.__del__))
