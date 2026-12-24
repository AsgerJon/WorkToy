"""
RefusedBaseObject holds the refusals that belong with
'design.promises.mcls.promise_base_object'.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

import abc
from unittest import TestCase

from worktoy.dispatch import overload
from worktoy.mcls import BaseObject, BaseMeta


class RefusedBaseObject(TestCase):
  """
  Each of the following is refused, and the exception named is the one raised
  as of 1.3.0. A class defining no initializer refuses constructor arguments
  with Python's own 'TypeError', as a plain class does. Where a base listed
  after 'BaseObject' would lose the arguments, as an exception, a 'dict', a
  'list' or a 'set' does, they are refused with a 'TypeError' naming that
  base; listed before 'BaseObject', it receives them. Source: the docstrings
  of 'BaseObject', 'BaseMeta' and the 'mcls' package.
  """

  def test_no_initializer(self) -> None:
    class Point(BaseObject):
      pass

    with self.assertRaises(Exception) as refused:
      Point(1)
    self.assertIsInstance(refused.exception, TypeError)

  def test_arguments_a_later_base_would_lose(self) -> None:
    cases = (
      (Exception, 'disk full'), (dict, {'a': 1}), (list, [1]), (set, {1}),
    )
    for base, argument in cases:
      with self.subTest(base=base.__name__):
        class Late(BaseObject, base):
          pass

        with self.assertRaises(Exception) as refused:
          Late(argument)
        self.assertIsInstance(refused.exception, TypeError)

  def test_abc_1(self) -> None:
    with self.assertRaises(Exception) as refused:
      class Conflict(BaseObject, abc.ABC):
        pass
    self.assertIsInstance(refused.exception, TypeError)

  def test_abc_2(self) -> None:
    class ABCBaseMeta(BaseMeta, abc.ABCMeta):
      pass

    class Shape(BaseObject, metaclass=ABCBaseMeta):
      @abc.abstractmethod
      def area(self) -> float:
        pass

      @overload(int)
      def scale(self, factor: int) -> int:
        return factor

    with self.assertRaises(Exception) as refused:
      Shape()
    self.assertIsInstance(refused.exception, TypeError)
