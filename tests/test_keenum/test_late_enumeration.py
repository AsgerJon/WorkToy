"""
TestLateEnumeration tests an enumeration at a name some 'WAIT' of
'BaseMeta' names, whose class statement is refused at first.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from worktoy.dispatch import overload
from worktoy.keenum import Kee, KeeFlags, KeeNum
from worktoy.mcls import BaseMeta, BaseObject
from worktoy.waitaminute.keenum import KeeTypeException
from . import KeenumTest


class TestLateEnumeration(KeenumTest):
  """
  A signature may name an enumeration made later. The members of an
  enumeration are built once its class exists, and by then the class has
  taken the place of what waited for it. When a member is declared wrongly
  the class statement fails, and there is no such enumeration: what waited
  must wait again, and the corrected statement must be free to take the
  name.
  """

  @staticmethod
  def _makeWaiter(name: str) -> type:
    class Waiter(BaseObject):
      @overload(BaseMeta.WAIT[name])
      def take(self, member: object) -> str:
        return 'taken'

    return Waiter

  def test_member_without_parentheses(self) -> None:
    Waiter = self._makeWaiter('LateSize')
    with self.assertRaises(TypeError) as context:
      class LateSize(KeeNum):
        SMALL = Kee[int]
    self.assertIn('is declared without parentheses', str(context.exception))
    self.assertEqual(Waiter.getWaitingAt('take'), ('LateSize',))
    self.assertIn('LateSize', BaseMeta.getWaiting())

    class LateSize(KeeNum):
      SMALL = Kee[int](1)

    self.assertEqual(Waiter.getWaitingAt('take'), ())
    self.assertEqual(Waiter().take(LateSize.SMALL), 'taken')

  def test_flags_of_two_types(self) -> None:
    Waiter = self._makeWaiter('LateAccess')
    with self.assertRaises(KeeTypeException) as context:
      class LateAccess(KeeFlags):
        READ = Kee[int](1)
        WRITE = Kee[str]('w')
    self.assertEqual(context.exception.name, 'WRITE')
    self.assertEqual(context.exception.value, 'w')
    self.assertEqual(context.exception.expectedTypes, (int,))
    self.assertIn("Member 'WRITE'", str(context.exception))
    self.assertEqual(Waiter.getWaitingAt('take'), ('LateAccess',))

    class LateAccess(KeeFlags):
      READ = Kee[int](1)
      WRITE = Kee[int](2)

    self.assertEqual(Waiter().take(LateAccess.READ), 'taken')
