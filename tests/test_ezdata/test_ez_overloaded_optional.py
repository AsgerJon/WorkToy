"""
TestEZOverloadedOptional tests an optional method of 'EZData' a base
overloads.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from worktoy.dispatch import overload
from worktoy.ezdata import EZData, EZField
from worktoy.waitaminute.dispatch import DispatchException
from . import EzdataTest


class TestEZOverloadedOptional(EzdataTest):
  """
  'EZData' writes the methods a class does without, as 'asDict', and
  hands on one a base wrote by hand. A base may overload such a method.
  The dispatcher then belongs to that base, and a class based on it must
  not take it away.
  """

  def test_dispatcher_stays_with_its_class(self) -> None:
    class Row(EZData):
      x = EZField[int](0)

      @overload(int)
      def asDict(self, n: int) -> tuple:
        return 'int', type(self)

      @overload()
      def asDict(self) -> tuple:
        return 'none', type(self)

    class Wide(Row):
      y = EZField[int](0)

    class Other(EZData):
      z = EZField[int](0)

    class Both(Other, Row):
      pass

    self.assertEqual(Wide.__match_args__, ('x', 'y'))
    self.assertEqual(Wide(1, 2).asTuple(), (1, 2))
    self.assertEqual(Wide(1, 2).replace(x=3), Wide(3, 2))
    for cls in (Row, Wide, Both):
      with self.subTest(cls=cls.__name__):
        dispatcher = cls.__dict__['asDict']
        self.assertIs(dispatcher.getFieldOwner(), cls)
        self.assertEqual(cls.asDict.__name__, 'asDict')
        self.assertTrue(cls.asDict.__qualname__.endswith('asDict'))
        self.assertEqual(cls().asDict(1), ('int', cls))
        self.assertEqual(cls().asDict(), ('none', cls))
        with self.assertRaises(DispatchException) as context:
          cls().asDict('s')
        self.assertIs(context.exception.dispatch, dispatcher)
        self.assertEqual(context.exception.posArgs, ('s',))
        self.assertEqual(context.exception.keyArgs, {})
        self.assertIn("'%s.asDict'" % cls.__name__, str(context.exception))
