"""
RefusedParseKwargs holds the refusals that belong with
'design.promises.core.promise_parse_kwargs'.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from typing import Callable, Union
from unittest import TestCase

from worktoy.core import Object
from worktoy.waitaminute import TypeException


class RefusedParseKwargs(TestCase):
  """
  Each of the following is refused, and the exception named is the one raised
  as of 1.3.0. A value of no accepted type raises 'TypeException'. An
  accepted type that is no class, as 'typing.Callable' or a union, raises it
  as well when no class is given beside it, since the value would go
  unchecked; several types are given as several arguments. Source: the
  'parseKwargs' docstring.
  """

  def test_bool_passes_as_int(self) -> None:
    value, _ = Object.parseKwargs('count', int, count=True)
    with self.assertRaises(Exception) as refused:
      Object.parseKwargs('flag', bool, flag=1)
    self.assertIsInstance(refused.exception, TypeException)

  def test_wrong_type(self) -> None:
    with self.assertRaises(Exception) as refused:
      Object.parseKwargs('scale', float, scale='2')
    self.assertIsInstance(refused.exception, TypeException)

  def test_type_that_is_no_class(self) -> None:
    for accepted in (Callable, Union[int, str]):
      with self.subTest(accepted=str(accepted)):
        with self.assertRaises(Exception) as refused:
          Object.parseKwargs('key', accepted, key=len)
        self.assertIsInstance(refused.exception, TypeException)
