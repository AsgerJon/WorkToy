"""
TestFieldPlainAccess tests the accesses through a 'Field' with no callback.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from typing import Any

from worktoy.desc import Field
from worktoy.mcls import BaseObject
from worktoy.waitaminute.desc import SharedDescriptor
from . import DescTest


class CountingField(Field):
  """A 'Field' counting the read phases that run."""

  phases = 0

  def _runReadHook(self, *args) -> None:
    object.__setattr__(self, 'phases', self.phases + 1)
    Field._runReadHook(self, *args)


class Circle(BaseObject):
  """Computes its area and takes writes of it."""

  area = CountingField()

  @area.GET
  def _getArea(self) -> Any:
    return self.__dict__.get('held', 'area'), type(self).area.instance

  @area.SET
  def _setArea(self, value: Any) -> None:
    self.__dict__['held'] = value, type(self).area.instance is self


class TestFieldPlainAccess(DescTest):
  """
  A computed attribute mostly has no callback, and its read must not pay
  for the phases of one. The accessor is found on the class of the
  instance at every access, by whatever kind of method the class holds,
  and an entry of the instance under its name is not one.
  """

  def setUp(self) -> None:
    super().setUp()
    object.__setattr__(Circle.area, 'phases', 0)

  def test_no_phase_without_a_callback(self) -> None:
    circle = Circle()
    self.assertEqual(circle.area, ('area', circle))
    circle.area = 3
    self.assertEqual(circle.area, ((3, True), circle))
    self.assertEqual(Circle.area.phases, 0)
    self.assertIs(Circle.area._watchesReads(), False)
    self.assertIs(Circle.area._watchesWrites(), False)

  def test_callback_registered_after_reads(self) -> None:
    seen = []

    class Watched(BaseObject):
      n = CountingField()

      @n.GET
      def _getN(self) -> int:
        return 5

    watched = Watched()
    self.assertEqual(watched.n, 5)
    self.assertEqual(Watched.n.phases, 0)

    def _late(self: Any, value: int) -> None:
      seen.append((self, value))

    Watched._late = Watched.n.onGet(_late)
    self.assertEqual(watched.n, 5)
    self.assertEqual(Watched.n.phases, 2)
    self.assertEqual(seen, [(watched, 5)])

  def test_either_hook_of_a_subclass(self) -> None:
    for hook in ('hookPreGet', 'hookOnGet', 'hookPreSet', 'hookOnSet'):
      with self.subTest(hook=hook):
        ran = []

        def note(self, instance: Any, *args, **kwargs) -> None:
          ran.append((instance, *args))

        Hooked = type(Field)('Hooked', (Field,), {hook: note})

        class Owner(BaseObject):
          n = Hooked()

          @n.GET
          def _getN(self) -> int:
            return 5

          @n.SET
          def _setN(self, value: int) -> None:
            """Takes any value and keeps none."""

        owner = Owner()
        self.assertEqual(owner.n, 5)
        owner.n = 6
        expected = {
          'hookPreGet': (owner,),
          'hookOnGet': (owner, 5),
          'hookPreSet': (owner, 6),
          'hookOnSet': (owner, 6),
        }
        self.assertEqual(ran, [expected[hook]])

  def test_overridden_accessor(self) -> None:
    class Plain(Circle):
      def _getArea(self) -> str:
        return 'plain'

    class OfClass(Circle):
      @classmethod
      def _getArea(cls) -> type:
        return cls

    class Static(Circle):
      @staticmethod
      def _getArea() -> str:
        return 'static'

    self.assertEqual(Plain().area, 'plain')
    self.assertIs(OfClass().area, OfClass)
    self.assertEqual(Static().area, 'static')

    Plain._getArea = lambda self: 'replaced'
    self.assertEqual(Plain().area, 'replaced')

  def test_entry_of_the_instance_is_no_accessor(self) -> None:
    circle = Circle()
    circle.__dict__['_getArea'] = lambda: 'from the instance'
    circle.__dict__['_setArea'] = lambda value: None
    circle.area = 4
    self.assertEqual(circle.area, ((4, True), circle))

  def test_attribute_hook_of_the_class_is_not_asked(self) -> None:
    class Curious(Circle):
      def __getattribute__(self, key: str) -> Any:
        if key == '_getArea':
          return lambda: 'from the hook'
        return object.__getattribute__(self, key)

    curious = Curious()
    self.assertEqual(curious._getArea(), 'from the hook')
    self.assertEqual(curious.area, ('area', curious))

  def test_instance_without_a_dictionary(self) -> None:
    class Slim:
      __slots__ = ('held',)
      n = Field()

      @n.GET
      def _getN(self) -> int:
        return self.held

      @n.SET
      def _setN(self, value: int) -> None:
        self.held = value

    slim = Slim()
    slim.n = 6
    self.assertEqual(slim.n, 6)

  def test_field_of_a_metaclass(self) -> None:
    class Meta(type):
      title = Field()

      @title.GET
      def _getTitle(cls) -> str:
        return cls.__name__.lower()

    class Book(metaclass=Meta):
      def _getTitle(self) -> str:
        return 'of an instance'

    class Novel(Book):
      pass

    self.assertEqual(Book.title, 'book')
    self.assertEqual(Novel.title, 'novel')
    self.assertEqual(Book()._getTitle(), 'of an instance')

  def test_owner_other_than_the_class_of_the_instance(self) -> None:
    class Small(Circle):
      def _getArea(self) -> str:
        return 'small'

    small = Small()
    self.assertEqual(small.area, 'small')
    self.assertEqual(Circle.area.__get__(small, Circle), ('area', small))
    self.assertEqual(super(Small, small).area, 'small')

  def test_classes_told_apart_by_identity(self) -> None:
    class YesMeta(type):
      """Its classes answer every question of equality with 'True'."""

      def __eq__(cls, other: object) -> bool:
        return True

      __hash__ = type.__hash__

    class Base(metaclass=YesMeta):
      n = Field()

      @n.GET
      def _getN(self) -> str:
        return 'base'

    class Sub(Base):
      def _getN(self) -> str:
        return 'sub'

    self.assertTrue(Base == Sub)
    self.assertEqual(Sub().n, 'sub')
    self.assertEqual(Base.n.__get__(Sub(), Base), 'base')
    with self.assertRaises(SharedDescriptor) as context:
      Base.n.__set_name__(Sub, 'n')
    self.assertIs(context.exception.desc, Base.n)
    self.assertIs(context.exception.owner, Base)
    self.assertIs(context.exception.newOwner, Sub)
    self.assertEqual(context.exception.fieldName, 'n')
    self.assertEqual(context.exception.newName, 'n')
    self.assertIn("'Sub.n'", str(context.exception))

  def test_accessor_taken_off_the_class(self) -> None:
    class Bare(BaseObject):
      n = Field()

      @n.GET
      def _getN(self) -> int:
        return 5

    self.assertEqual(Bare().n, 5)
    del Bare._getN
    with self.assertRaises(AttributeError) as context:
      _ = Bare().n
    self.assertIn('_getN', str(context.exception))
