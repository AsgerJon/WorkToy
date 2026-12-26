"""
RefusedLateClasses holds the refusals that belong with
'design.promises.mcls.promise_late_classes'.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from unittest import TestCase

from worktoy.desc import AttriBox
from worktoy.dispatch import overload
from worktoy.mcls import BaseMeta, BaseObject
from worktoy.waitaminute import TypeException
from worktoy.waitaminute.dispatch import DispatchException
from worktoy.waitaminute.dispatch import DuplicateSignature
from worktoy.waitaminute.meta import DuplicateLateClass, LateNameConflict


class RefusedLateClasses(TestCase):
  """
  Each of the following is refused, and the exception named is the one
  raised as of 1.3.0. A second class at a name some 'WAIT' names raises
  'DuplicateLateClass' before its body runs, and so does a 'WAIT' at a name
  two classes have already; the file or the package before the name tells
  them apart. A call whose signature still waits raises
  'DispatchException'. A class body writing both 'WAIT['Node']' and
  'WAIT['graph.Node']', at one method or at two, may mean one class or two,
  and raises 'LateNameConflict' at the line of the second while no such
  class is made. Two functions declared at two names of one class of which
  neither is the end of the other, as 'WAIT['graph.Node']' and
  'WAIT['_node.Node']', show only once that class is made, and the
  statement making it raises 'DuplicateSignature'. A 'WAIT' whose class is
  not made is no field type, so a box of one raises 'TypeError' at the
  subscript. A name that is no text raises 'TypeException'. Source: the
  docstrings of 'WaitDesc' and 'BaseMeta'.
  """

  def test_second_class_of_the_name(self) -> None:
    _ = BaseMeta.WAIT['TakenName']

    class TakenName(BaseObject):
      pass

    ran = []
    with self.assertRaises(Exception) as refused:
      class TakenName(BaseObject):
        ran.append('the body')
    self.assertIsInstance(refused.exception, DuplicateLateClass)
    self.assertEqual(ran, [])

  def test_name_of_two_classes(self) -> None:
    #  Kept, since a class nobody holds is gone once Python cleans up.
    made = [
      BaseMeta('SharedName', (BaseObject,), {'__module__': module})
      for module in ('left', 'right')
    ]
    with self.assertRaises(Exception) as refused:
      _ = BaseMeta.WAIT['SharedName']
    self.assertIsInstance(refused.exception, DuplicateLateClass)
    self.assertEqual(len(made), 2)

  def test_call_before_the_class(self) -> None:
    class Early(BaseObject):
      @overload(BaseMeta.WAIT['NeverMade'])
      def take(self, item: object) -> None:
        pass

    with self.assertRaises(Exception) as refused:
      Early().take(3)
    self.assertIsInstance(refused.exception, DispatchException)

  def test_two_names_in_one_body(self) -> None:
    lines = []
    with self.assertRaises(Exception) as refused:
      class Garage(BaseObject):
        @overload(BaseMeta.WAIT['NamedTwice'])
        def park(self, car: object) -> None:
          pass

        lines.append('park')

        @overload(BaseMeta.WAIT['cars.NamedTwice'])
        def wash(self, car: object) -> None:
          pass

        lines.append('wash')
    self.assertIsInstance(refused.exception, LateNameConflict)
    self.assertEqual(lines, ['park'])

  def test_two_spellings_of_one_class(self) -> None:
    class Holder(BaseObject):
      @overload(BaseMeta.WAIT['shapes.SpeltTwice'])
      def take(self, item: object) -> None:
        pass

      @overload(BaseMeta.WAIT['_files.SpeltTwice'])
      def take(self, item: object) -> None:
        pass

    with self.assertRaises(Exception) as refused:
      BaseMeta('SpeltTwice', (BaseObject,), {'__module__': 'shapes._files'})
    self.assertIsInstance(refused.exception, DuplicateSignature)

  def test_field_type_of_a_box(self) -> None:
    with self.assertRaises(Exception) as refused:
      class Holder(BaseObject):
        peer = AttriBox[BaseMeta.WAIT['NotMadeYet']]()
    self.assertIsInstance(refused.exception, TypeError)

  def test_name_that_is_no_text(self) -> None:
    with self.assertRaises(Exception) as refused:
      _ = BaseMeta.WAIT[3]
    self.assertIsInstance(refused.exception, TypeException)
