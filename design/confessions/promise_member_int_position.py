"""
ConfessedMemberIntPosition confesses that 'int' of a member of an
enumeration, and such a member used as an index, do not give its
position.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from unittest import TestCase, skip

from ..promises.keenum._week_day import WeekDay


class ConfessedMemberIntPosition(TestCase):
  """
  Promised in 1.2.0: 'int(member)' and a member used as an index give
  the position of the member in its class through 1.x. The changelog of
  1.2.0 deprecated both together with 'index' on a member, saying of
  each that it works as it did through the 1.x releases, and the notice
  each gave said that it stays promised until the next major update.

  Taken back in 1.3.0. 'int' asks a member for a number, and a member
  stands for its value, wherever it lives: the position belongs to the
  class. A member holding 5 that answers 1 answers another question
  than the one asked, so the word given in 1.2.0 was given for a
  conversion that was wrong to begin with. It was broken one minor
  release later and without a notice of its own, which the changelog of
  1.3.0 apologizes for. The 'index' of a member is still owed through
  1.x, in 'design/promises/deprecations/promise_member_index.py', and
  the class still answers a position, in
  'design/promises/keenum/promise_resolution.py'.
  """

  @skip('Confessed in 1.3.0: int of a member is not its position.')
  def test_int_is_the_position(self) -> None:
    self.assertEqual(int(WeekDay.WEDNESDAY), 2)

  @skip('Confessed in 1.3.0: a member as an index is not its position.')
  def test_index_is_the_position(self) -> None:
    self.assertEqual(['a', 'b', 'c'][WeekDay.WEDNESDAY], 'c')
