"""
RefusedCallbacks holds the refusals that belong with
'design.promises.desc.promise_callbacks'.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from unittest import TestCase

from worktoy.desc import AttriBox, Field
from worktoy.dispatch import abstract
from worktoy.mcls import ABCObject, BaseObject
from worktoy.waitaminute.desc import NamelessCallback
from worktoy.waitaminute.meta import WrongImplementation


class RefusedCallbacks(TestCase):
  """
  Each of the following is refused, and the exception named is the one raised
  as of 1.3.0. A lambda has no name to find and raises 'NamelessCallback'. A
  callback, or an accessor of a 'Field', that the class holds under another
  name than that of its function raises 'NamelessCallback' as the class is
  created, as a decorator that does not keep the name leaves one; before
  Python 3.12 the interpreter wraps it in a 'RuntimeError'. A callback
  declared with '@abstract' and written with fewer parameters raises
  'WrongImplementation'. Source: the 'BaseDescriptor' docstring and its
  example.
  """

  def test_held_under_another_name(self) -> None:
    def forgetful(func):
      def wrapper(*args) -> object:
        return func(*args)

      return wrapper

    for case in ('callback', 'accessor'):
      with self.subTest(case=case):
        with self.assertRaises(Exception) as refused:
          if case == 'callback':
            class Account(BaseObject):
              balance = AttriBox[int](0)

              @balance.onSet
              @forgetful
              def _audit(self, value: int) -> None:
                pass
          else:
            class Circle(BaseObject):
              radius = Field()

              @radius.GET
              @forgetful
              def _getRadius(self) -> float:
                return 1.0
        self.assertIsInstance(
            refused.exception, (NamelessCallback, RuntimeError),
        )

  def test_abstract_with_fewer_parameters(self) -> None:
    class Model(ABCObject):
      size = AttriBox[int](0)

      @size.onSet
      @abstract
      def _resized(self, value: int) -> None: ...

    with self.assertRaises(Exception) as refused:
      class Table(Model):
        def _resized(self) -> None: ...
    self.assertIsInstance(refused.exception, WrongImplementation)

  def test_lambda_refused(self) -> None:
    with self.assertRaises(Exception) as refused:
      class Account(BaseObject):
        balance = AttriBox[int](0)
        balance.onSet(lambda self, value: None)
    self.assertIsInstance(refused.exception, NamelessCallback)
