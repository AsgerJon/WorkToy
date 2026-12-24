"""
TestThisClaimedName tests a reference through 'THIS' to a name whose
binding in the class body a namespace hook claimed.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from worktoy.core.sentinels import THIS
from worktoy.dispatch import overload
from worktoy.waitaminute.desc import ReferenceConflict
from . import CoreTest, Boxed


class TestThisClaimedName(CoreTest):
  """
  'THIS[Parent].x' takes the place of what the class holds at 'x', so a
  body declaring 'x' itself is refused. An '@overload' at 'x' is such a
  declaration too, although the namespace hook claiming it keeps it out of
  the dictionary of the namespace. The tests pin the refusal, the record
  going first as for any refused body, a name bound and deleted again,
  which declares nothing, and overloads at another name, which are no
  conflict.
  """

  def test_overload_refused(self) -> None:
    with self.assertRaises(ReferenceConflict) as context:
      class Bad(Boxed):
        def watch(self, value: int) -> None:
          """Never placed, since the class statement is refused."""

        watch = THIS[Boxed].x.onSet(watch)

        @overload(int)
        def x(self, n: int) -> None:
          """Never placed, since the class statement is refused."""

    self.assertEqual(context.exception.className, 'Bad')
    self.assertEqual(context.exception.fieldName, 'x')
    self.assertEqual(context.exception.holderName, 'Boxed')
    self.assertIn("'Bad' declares 'x' itself", str(context.exception))
    self.assertIn("'THIS[Boxed].x'", str(context.exception))
    self.assertNotIn('__new_descriptors__', Boxed.__dict__)

    class Next(Boxed):
      pass

    self.assertNotIn('x', Next.__dict__)

  def test_name_deleted_again_declares_nothing(self) -> None:
    reference = THIS[Boxed].x

    class Child(Boxed):
      x = 5
      del x

    self.assertIs(Child.__dict__['x'], reference.getNewDescriptor())
    self.assertEqual(Child().x, 1)

  def test_clone_bound_at_the_name(self) -> None:
    reference = THIS[Boxed].x

    class Child(Boxed):
      x = THIS[Boxed].x.getNewDescriptor()

    self.assertIs(Child.__dict__['x'], reference.getNewDescriptor())

  def test_overload_at_another_name(self) -> None:
    reference = THIS[Boxed].x

    class Child(Boxed):
      @overload(int)
      def y(self, n: int) -> int:
        return n

    self.assertIs(Child.__dict__['x'], reference.getNewDescriptor())
    self.assertEqual(Child().y(3), 3)
