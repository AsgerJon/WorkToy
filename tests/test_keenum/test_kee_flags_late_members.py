"""
TestKeeFlagsLateMembers tests when a combination of flags is made.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

import copy
import pickle
from typing import Any

from worktoy.desc import AttriBox
from worktoy.keenum import KeeFlags, Kee
from worktoy.mcls import BaseObject
from worktoy.waitaminute.keenum import KeeMemberNameError, KeeResolveError
from worktoy.waitaminute.keenum import KeeWriteOnceError
from . import KeenumTest


class Window(KeeFlags):
  """Has more flags than its first eight combinations use."""

  FRAME = Kee[str]()
  TITLE = Kee[str]()
  MENU = Kee[str]()
  CLOSE = Kee[str]()
  HELP = Kee[str]()


def makeFlags(name: str, flags: str, **space) -> type:
  """A flags class with a flag for each letter and the rest of its body."""
  body = {flag: Kee[str]() for flag in flags}
  return type(KeeFlags)(name, (KeeFlags,), dict(body, **space))


class TestKeeFlagsLateMembers(KeenumTest):
  """
  The combinations of a flags class double with every flag, and a program
  uses few of them. A class makes its flags and its first eight
  combinations as it is made, which for up to three flags are all it has,
  so that a value that cannot be had for one of them is found at the class
  statement. Any other combination is made when it is first asked for, and
  is then the same one for everyone.
  """

  def _record(self, asked: list, flags: str, fails: str = '') -> type:
    """A class noting each combination its value is asked for."""

    def _getValue(member: Any) -> str:
      asked.append(member.name)
      if member.name == fails:
        raise ValueError('no value for %s' % member.name)
      return member.name.lower()

    return makeFlags('Recorded', flags, _getValue=_getValue)

  def test_all_of_a_small_class(self) -> None:
    asked = []
    self._record(asked, 'ABC')
    self.assertEqual(sorted(asked),
                     ['A', 'A_B', 'A_B_C', 'A_C', 'B', 'B_C', 'C'])

  def test_first_eight_and_every_flag(self) -> None:
    asked = []
    cls = self._record(asked, 'ABCDE')
    first = ['A', 'A_B', 'A_B_C', 'A_C', 'B', 'B_C', 'C', 'D', 'E']
    self.assertEqual(sorted(asked), first)
    del asked[:]
    self.assertEqual((cls.D | cls.E).value, 'd_e')
    self.assertEqual(cls.D_E.value, 'd_e')
    self.assertIs(cls['e_d'], cls.D | cls.E)
    self.assertEqual(asked, ['D_E'])

  def test_value_that_cannot_be_had(self) -> None:
    asked = []
    for fails in ('E', 'A_B', 'A_B_C'):
      with self.subTest(fails=fails):
        with self.assertRaises(ValueError) as context:
          self._record(asked, 'ABCDE', fails)
        self.assertEqual(str(context.exception), 'no value for %s' % fails)
    cls = self._record(asked, 'ABCDE', 'D_E')
    for _ in range(2):
      with self.assertRaises(ValueError) as context:
        _ = cls.D | cls.E
      self.assertEqual(str(context.exception), 'no value for D_E')
    self.assertEqual((cls.A | cls.E).value, 'a_e')

  def test_one_member_for_each_combination(self) -> None:
    ways = (
      lambda: Window.TITLE | Window.CLOSE,
      lambda: Window.CLOSE | Window.TITLE,
      lambda: Window.TITLE_CLOSE,
      lambda: Window['close_title'],
      lambda: Window('TITLE', 'CLOSE'),
      lambda: Window([Window.CLOSE, 'title']),
      lambda: Window[10],
      lambda: [*Window][10],
      lambda: Window.memberList[10],
      lambda: Window.memberDict[frozenset(('CLOSE', 'TITLE'))],
      lambda: (Window.TITLE | Window.CLOSE | Window.HELP) & Window[10],
      lambda: Window.TITLE_CLOSE_HELP ^ Window.HELP,
      lambda: ~(Window.FRAME | Window.MENU | Window.HELP),
      lambda: copy.deepcopy(Window[10]),
      lambda: pickle.loads(pickle.dumps(Window[10])),
    )
    member = Window.TITLE | Window.CLOSE
    for i, way in enumerate(ways):
      with self.subTest(way=i):
        self.assertIs(way(), member)
    self.assertEqual(member.name, 'TITLE_CLOSE')
    self.assertEqual(member.__member_index__, 10)
    self.assertEqual([*member.highs], [Window.TITLE, Window.CLOSE])
    self.assertIs(type(member), Window)
    self.assertEqual(member.owners, (Window,))
    self.assertEqual(str(member), '<Window>.TITLE_CLOSE')
    self.assertIn(member, Window)

  def test_few_made_of_many(self) -> None:
    Many = makeFlags('Many', 'ABCDEFGHIJKL')
    #  The first eight hold three of the twelve flags.
    self.assertEqual(len(Many.__made_members__), 8 + 9)
    self.assertEqual(len(Many), 4096)
    last = Many.A | Many.L
    self.assertIs(last, Many.A_L)
    self.assertIs(Many[2 ** 11 + 1], last)
    self.assertIs(Many('l_a'), last)
    first = iter(Many)
    self.assertEqual([next(first).name for _ in range(4)],
                     ['NULL', 'A', 'B', 'A_B'])
    self.assertIs(~last | last, Many[4095])
    for miss in (4096, -1, 1.5):
      with self.subTest(miss=miss):
        with self.assertRaises(KeeResolveError) as context:
          Many(miss)
        self.assertIs(context.exception.keeNum, Many)
        self.assertEqual(context.exception.identifier, miss)
        self.assertIn('Many', str(context.exception))
    self.assertLess(len(Many.__made_members__), 25)

  def test_names_that_are_none(self) -> None:
    for name in ('CLOSE_TITLE', 'TITLE_TITLE', 'TITLE_NOPE', 'title_close',
                 'TITLE_', 'NULL_TITLE', 'nope'):
      with self.subTest(name=name):
        self.assertFalse(hasattr(Window, name))
    with self.assertRaises(AttributeError) as context:
      _ = Window.CLOSE_TITLE
    self.assertIn('CLOSE_TITLE', str(context.exception))

  def test_combination_never_asked_for_is_guarded(self) -> None:
    Guarded = makeFlags('Guarded', 'ABCDE')
    for name in ('D_E', 'C_D', 'A_B', 'NULL', 'E'):
      with self.subTest(name=name):
        with self.assertRaises(KeeWriteOnceError) as context:
          setattr(Guarded, name, 3)
        self.assertIn(name, str(context.exception))
        with self.assertRaises(KeeWriteOnceError) as context:
          delattr(Guarded, name)
        self.assertIn(name, str(context.exception))
        self.assertEqual(getattr(Guarded, name).name, name)
    Guarded.E_D = 'free'
    self.assertEqual(Guarded.E_D, 'free')
    del Guarded.E_D
    self.assertFalse(hasattr(Guarded, 'E_D'))

  def test_member_of_another_class_in_the_body(self) -> None:
    Dialog = makeFlags('Dialog', 'AB', DEFAULT=Window.TITLE)
    self.assertIs(Dialog.DEFAULT, Window.TITLE)
    with self.assertRaises(KeeWriteOnceError) as context:
      Dialog.DEFAULT = Window.MENU
    self.assertIn('DEFAULT', str(context.exception))
    with self.assertRaises(KeeWriteOnceError) as context:
      del Dialog.DEFAULT
    self.assertIn('DEFAULT', str(context.exception))

  def test_name_of_a_combination_in_the_body(self) -> None:
    with self.assertRaises(KeeMemberNameError) as context:
      makeFlags('Clash', 'ABCDE', D_E=1, B_E=2)
    self.assertIn('B_E', str(context.exception))
    Free = makeFlags('Free', 'ABCDE', E_D=1, x_y=2)
    self.assertEqual((Free.E_D, Free.x_y), (1, 2))

  def test_name_a_base_holds_plainly(self) -> None:
    class Wide(KeeFlags):
      D_E = 'plain'
      D = Kee[str]()

    class Wider(Wide):
      A = Kee[str]()
      B = Kee[str]()
      C = Kee[str]()
      E = Kee[str]()

    self.assertEqual(Wide.D_E, 'plain')
    self.assertIs(Wider.D_E, Wider.D | Wider.E)

  def test_combination_of_two_bases(self) -> None:
    class Left(KeeFlags):
      A = Kee[str]()

    class Right(KeeFlags):
      B = Kee[str]()

    self.assertIs(Left.A.__or__(Right.B), NotImplemented)
    with self.assertRaises(TypeError):
      _ = Left.A | Right.B

    class First(Left, Right):
      C = Kee[str]()
      D = Kee[str]()

    class Side(Right):
      E = Kee[str]()

    class Second(Side, First):
      """Has the flags of 'Right' ahead of those of 'Left'."""

    late = Second.A | Second.D
    self.assertIs(type(late), First)
    self.assertEqual(late.owners, (First, Second))
    self.assertEqual(str(late), '<KeeFlags>.A_D')
    self.assertIs(First.A_D, late)
    self.assertIs(Second.A_D, late)
    self.assertIs(Left.A | Right.B, First.A_B)
    self.assertEqual([f.name for f in Second.flags],
                     ['B', 'E', 'A', 'C', 'D'])
    self.assertIs(Second.B_A, First.A_B)
    self.assertIs(Second.A_B, First.A_B)
    self.assertIn(late, Second)
    self.assertIn(Left.A, Second)
    self.assertNotIn(Second.E, Left)
    self.assertNotIn(late, Window)

  def test_refused_class_leaves_nothing(self) -> None:
    class Left(KeeFlags):
      A = Kee[str]()

    class Right(KeeFlags):
      B = Kee[str]()

    def _getValue(member: Any) -> str:
      raise ValueError('refused')

    with self.assertRaises(ValueError) as context:
      type(KeeFlags)('Both', (Left, Right), dict(_getValue=_getValue))
    self.assertEqual(str(context.exception), 'refused')
    self.assertEqual(Left.A.owners, (Left,))
    self.assertIs(Left.A.__or__(Right.B), NotImplemented)

    class Both(Left, Right):
      pass

    self.assertIs(type(Left.A | Right.B), Both)
    self.assertEqual((Left.A | Right.B).value, 'A_B')

  def test_lookup_by_value(self) -> None:
    class Weighted(KeeFlags):
      A = Kee[str]()
      B = Kee[str]()
      C = Kee[str]()
      D = Kee[str]()

      def _getValue(self) -> float:
        return sum(0.5 * 2 ** 'ABCD'.index(name) for name in self.names)

    self.assertIs(Weighted(6.), Weighted.C_D)
    self.assertIs(Weighted(7.5), Weighted[15])
    with self.assertRaises(KeeResolveError) as context:
      Weighted(9.)
    self.assertIs(context.exception.keeNum, Weighted)
    self.assertEqual(context.exception.identifier, 9.)
    self.assertIn('9.0', str(context.exception))

  def test_lookup_among_values_without_a_hash(self) -> None:
    class Key(bytearray):
      """A 'bytearray' that hashes, as one looked for may."""

      def __hash__(self) -> int:
        return hash(bytes(self))

    class Buffer(KeeFlags):
      OPEN = Kee[str]()
      CLOSE = Kee[str]()

      def _getValue(self) -> bytearray:
        return bytearray(self.name.encode())

    self.assertEqual(hash(Key(b'CLOSE')), hash(b'CLOSE'))
    for value in (bytearray(b'CLOSE'), Key(b'CLOSE')):
      with self.subTest(value=type(value).__name__):
        self.assertIs(Buffer(value), Buffer.CLOSE)

  def test_value_of_a_class_beside(self) -> None:
    class Left(KeeFlags):
      A = Kee[str]()

    class Right(KeeFlags):
      B = Kee[str]()

    class Valued(Left, Right):
      def _getValue(self) -> bytes:
        return self.name.encode()

    class Plain(Left, Right):
      C = Kee[str]()

    self.assertEqual(Plain.A_B.value, b'A_B')
    self.assertEqual(Plain.A_C.value, 'A_C')
    self.assertIs(Plain(b'A_B'), Valued.A_B)

  def test_box_over_a_large_class(self) -> None:
    class Dialog(BaseObject):
      flags = AttriBox[Window](Window.TITLE | Window.HELP)

    dialog = Dialog()
    self.assertIs(dialog.flags, Window.TITLE_HELP)
    dialog.flags = 'close', 'menu'
    self.assertIs(dialog.flags, Window.MENU_CLOSE)

  def test_class_hook_for_missing_names(self) -> None:
    class Hooked(KeeFlags):
      A = Kee[str]()
      B = Kee[str]()

      @classmethod
      def __class_getattr__(cls, name: str) -> str:
        return 'hook for %s' % name

    self.assertEqual(Hooked.nope, 'hook for nope')
    self.assertEqual(Hooked.B_A, 'hook for B_A')
    self.assertEqual(Hooked.A_B.name, 'A_B')
