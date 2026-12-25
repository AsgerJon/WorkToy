"""
TestAttriBoxPlainWrite tests the write of a value of the field type
through an 'AttriBox' from 'worktoy.desc' that has no write hook to run.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from typing import Any

from worktoy.core.sentinels import THIS
from worktoy.desc import AttriBox, FixBox
from worktoy.mcls import BaseObject
from worktoy.waitaminute import MissingVariable, TypeException
from worktoy.waitaminute.desc import MissingInstanceDict, WriteOnceError
from . import DescTest, Part, CountingBox


class TestAttriBoxPlainWrite(DescTest):
  """
  A box with no write callback registered and no write hook overridden
  stores a value whose class is the field type itself without a frame,
  since no code of the builder runs in such a write. Every other write
  goes the full way, a value of a subclass and one to be cast included.
  The tests count the frames a 'CountingBox' pushes to tell the two
  apart, and hold every write to what it stored and refused before.
  """

  def test_value_of_the_field_type_pushes_no_frame(self) -> None:
    class Owner:
      part = CountingBox[Part](1)

    owner, other = Owner(), Owner()
    first, second = Part(1), Part(2)
    owner.part = first
    self.assertIs(owner.part, first)
    owner.part = second
    self.assertIs(owner.part, second)
    self.assertEqual(Owner.part.frames, 0)
    self.assertIsNot(other.part, second)
    self.assertEqual(Owner.part.frames, 1)
    self.assertNotIn('__field_box__', vars(second))

  def test_other_values_go_the_full_way(self) -> None:
    class SpecialPart(Part):
      """A value of the field type that is of a class of its own."""

    class Owner:
      part = CountingBox[Part]()
      ratio = CountingBox[float](0.)
      n = CountingBox[int](0)

    owner = Owner()
    special = SpecialPart()
    owner.part = special
    self.assertIs(owner.part, special)
    self.assertEqual(Owner.part.frames, 1)
    owner.ratio = 2
    self.assertEqual(owner.ratio, 2.)
    self.assertIs(type(owner.ratio), float)
    self.assertEqual(Owner.ratio.frames, 1)
    owner.n = True
    self.assertIs(owner.n, True)
    self.assertEqual(Owner.n.frames, 1)
    with self.assertRaises(TypeException) as context:
      owner.n = 'five'
    self.assertEqual(context.exception.varName, 'n')
    self.assertEqual(context.exception.actualObject, 'five')
    self.assertIs(context.exception.actualType, str)
    self.assertEqual(context.exception.expectedTypes, (int,))
    self.assertIn("'five'", str(context.exception))
    self.assertIs(owner.n, True)
    self.assertEqual(Owner.n.frames, 2)

  def test_write_callbacks_go_the_full_way(self) -> None:
    seen = []

    class Owner:
      early = CountingBox[int](1)
      late = CountingBox[int](2)

      @early.preSet
      def _early(self, value: int) -> None:
        seen.append((Owner.early.instance, self, value))

      @late.onSet
      def _late(self, value: int) -> None:
        seen.append((Owner.late.instance, self, value))

    owner = Owner()
    for value in (5, 6):
      owner.early = value
      owner.late = value
    self.assertEqual(seen, [(owner, owner, n) for n in (5, 5, 6, 6)])
    self.assertEqual((owner.early, owner.late), (6, 6))
    del seen[:]
    self.assertEqual((Owner.early.frames, Owner.late.frames), (2, 2))

  def test_read_callback_is_no_write_callback(self) -> None:
    seen = []

    class Owner:
      n = CountingBox[int](1)

      @n.onGet
      def _saw(self, value: int) -> None:
        seen.append(value)

    owner = Owner()
    owner.n = 5
    self.assertEqual((seen, Owner.n.frames), ([], 0))
    self.assertEqual(owner.n, 5)
    self.assertEqual((seen, Owner.n.frames), ([5], 1))

  def test_callback_registered_after_writes(self) -> None:
    seen = []

    class Owner:
      n = CountingBox[int](1)

    owner = Owner()
    owner.n = 5
    self.assertEqual(Owner.n.frames, 0)

    class Child(Owner):
      @Owner.n.onSet
      def _saw(self, value: int) -> None:
        seen.append((Owner.n.instance, value))

    child = Child()
    child.n = 6
    self.assertEqual(seen, [(child, 6)])
    self.assertEqual(child.n, 6)
    self.assertEqual(Owner.n.frames, 1)

  def test_overridden_hooks_go_the_full_way(self) -> None:
    calls = []

    class Before(CountingBox):
      def hookPreSet(self, instance: Any, value: Any, **kwargs) -> None:
        calls.append((self.instance, value, kwargs))

    class After(CountingBox):
      def hookOnSet(self, instance: Any, value: Any, **kwargs) -> None:
        calls.append((self.instance, value, kwargs))

    class Store(CountingBox):
      def __instance_set__(self, instance: Any, value: Any, **kw) -> Any:
        calls.append((self.instance, value, kw))
        return AttriBox.__instance_set__(self, instance, value, **kw)

    class Owner:
      before = Before[int](1)
      after = After[int](2)
      store = Store[int](3)

    owner = Owner()
    for name in ('before', 'after', 'store'):
      with self.subTest(name=name):
        box = getattr(Owner, name)
        setattr(owner, name, 7)
        box.__set__(owner, 8, note='by hand')
        self.assertEqual(calls, [
          (owner, 7, {}),
          (owner, 8, dict(note='by hand')),
        ])
        self.assertEqual(getattr(owner, name), 8)
        #  The two writes; the value is read without one.
        self.assertEqual(box.frames, 2)
        del calls[:]

  def test_hook_put_on_the_class_after_writes(self) -> None:
    calls = []

    class Late(CountingBox):
      """Has no hook of its own until one is put on it."""

    class Owner:
      n = Late[int](1)

    def hookOnSet(self, instance: Any, value: Any, **kwargs) -> None:
      calls.append((instance, value))

    owner = Owner()
    owner.n = 5
    self.assertEqual((calls, Owner.n.frames), ([], 0))
    Late.hookOnSet = hookOnSet
    owner.n = 6
    self.assertEqual((calls, Owner.n.frames), ([(owner, 6)], 1))

  def test_field_type_given_by_a_subclass(self) -> None:
    class Wide(CountingBox):
      """Declared with 'int', and answers that it holds 'float'."""

      def getFieldType(self) -> type:
        return float

    class Owner:
      n = Wide[int](1)

    owner = Owner()
    owner.n = 5
    self.assertIs(type(owner.n), float)
    self.assertEqual((owner.n, Owner.n.frames), (5., 1))
    owner.n = 2.5
    self.assertEqual((owner.n, Owner.n.frames), (2.5, 1))

  def test_write_once_box(self) -> None:
    class Owner:
      port = FixBox[int](8080)

    owner = Owner()
    owner.port = 9000
    with self.assertRaises(WriteOnceError) as context:
      owner.port = 9001
    self.assertIs(context.exception.desc, Owner.port)
    self.assertEqual(context.exception.oldValue, 9000)
    self.assertEqual(context.exception.newValue, 9001)
    self.assertIn("'Owner.port'", str(context.exception))
    self.assertEqual(owner.port, 9000)

  def test_box_of_the_class_declaring_it(self) -> None:
    class Node(BaseObject):
      after = CountingBox[THIS]()

    first, second = Node(), Node()
    first.after = second
    self.assertIs(first.after, second)
    self.assertEqual(Node.after.frames, 0)

  def test_deleted_value_written_anew(self) -> None:
    class Owner:
      n = CountingBox[int](1)

    owner = Owner()
    owner.n = 5
    del owner.n
    frames = Owner.n.frames
    owner.n = 6
    self.assertEqual((owner.n, Owner.n.frames), (6, frames))

  def test_guarded_attributes(self) -> None:
    class Guarded:
      n = CountingBox[int](1)

      def __setattr__(self, name: str, value: Any) -> None:
        if name != 'n':
          raise AttributeError('%s is guarded' % name)
        object.__setattr__(self, name, value)

    guarded = Guarded()
    guarded.n = 5
    self.assertEqual((guarded.n, Guarded.n.frames), (5, 0))
    with self.assertRaises(AttributeError) as context:
      guarded.m = 5
    self.assertEqual(str(context.exception), 'm is guarded')

  def test_instance_without_a_dictionary(self) -> None:
    class Slotted:
      __slots__ = ()

    class Owner:
      n = CountingBox[int](0)

    slotted = Slotted()
    with self.assertRaises(MissingInstanceDict) as context:
      Owner.n.__set__(slotted, 1)
    self.assertIs(context.exception.instance, slotted)
    self.assertEqual(context.exception.fieldName, 'n')
    self.assertEqual(context.exception.ownerName, 'Slotted')
    self.assertIn("'Slotted.n'", str(context.exception))

  def test_box_installed_later(self) -> None:
    class Owner:
      """Receives its boxes once it is made."""

    Owner.n = AttriBox[int](1)
    Owner.bare = AttriBox()
    owner = Owner()
    for name, expected in (('n', '__field_name__'),
                           ('bare', '__field_type__')):
      with self.subTest(name=name):
        with self.assertRaises(MissingVariable) as context:
          setattr(owner, name, 5)
        self.assertIs(context.exception.instance, getattr(Owner, name))
        self.assertEqual(context.exception.varName, expected)
        types = dict(n=(str,), bare=(type,))[name]
        self.assertEqual(context.exception.expectedTypes, types)
        self.assertIn(expected, str(context.exception))
        self.assertEqual(vars(owner), {})

  def test_object_passing_for_the_field_type(self) -> None:
    class Mask:
      """Answers that it is an 'int', as a proxy of one does."""

      __class__ = property(lambda self: int)

    class Owner:
      n = CountingBox[int](1)

    owner, mask = Owner(), Mask()
    self.assertIsInstance(mask, int)
    owner.n = mask
    self.assertIs(owner.n, mask)
    self.assertEqual(Owner.n.frames, 1)

  def test_field_types_told_apart_by_identity(self) -> None:
    class YesMeta(type):
      """Its classes answer every question of equality with 'True'."""

      def __eq__(cls, other: object) -> bool:
        return True

      __hash__ = type.__hash__

    class Coin(metaclass=YesMeta):
      """The field type."""

    class Stone(metaclass=YesMeta):
      """No 'Coin', whatever its class says."""

    class Owner:
      coin = AttriBox[Coin]()

    self.assertTrue(Coin == Stone)
    stone = Stone()
    with self.assertRaises(TypeException) as context:
      Owner().coin = stone
    self.assertEqual(context.exception.varName, 'coin')
    self.assertIs(context.exception.actualObject, stone)
    self.assertIs(context.exception.actualType, Stone)
    self.assertIs(context.exception.expectedTypes[0], Coin)
    self.assertIn("'coin'", str(context.exception))

  def test_write_inside_a_read_of_the_box(self) -> None:
    seen = []

    class Owner:
      n = CountingBox[int](1)

      @n.onGet
      def _fill(self, value: int) -> None:
        other = Owner()
        other.n = value + 1
        seen.append((Owner.n.instance, vars(other)))

    owner = Owner()
    self.assertEqual(owner.n, 1)
    key = Owner.n._getStorageName()
    self.assertEqual(seen, [(owner, {key: 2})])
    self.assertEqual(Owner.n.frames, 1)

  def test_random_writes(self) -> None:
    class Owner:
      n = CountingBox[int](0)

    owner = Owner()
    for value in self.randomInteger.row:
      owner.n = value
      with self.subTest(value=value):
        self.assertEqual(owner.n, value)
    self.assertEqual(Owner.n.frames, 0)
