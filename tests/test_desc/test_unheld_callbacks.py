"""
TestUnheldCallbacks tests that a descriptor of 'worktoy.desc' refuses, as
its class is created, a callback the class holds under another name than
the one it is to be found by.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from typing import Any, Callable
from unittest.mock import ANY

from worktoy.core.sentinels import THIS
from worktoy.desc import AttriBox, Field
from worktoy.dispatch import overload
from worktoy.mcls import BaseObject
from worktoy.waitaminute.desc import NamelessCallback
from . import DescTest


def forgetful(func: Callable) -> Callable:
  """A decorator that does not keep the name of its function."""

  def wrapper(*args) -> Any:
    return func(*args)

  return wrapper


class TestUnheldCallbacks(DescTest):
  """
  A descriptor records a callback by the name of its function and finds it
  by that name at each access. A decorator that does not keep the name
  leaves the callback in the class under one name and on record under
  another, and the first access used to fail, a read as if the attribute
  were not there. The tests pin the refusal as the class is created, for
  every decorator, before any 'setName' callback runs, through a second
  name and a clone, and the callbacks that must still be taken, one that
  only a subclass or a mixin holds among them.
  """

  def _refusalOf(self, makeClass: Callable) -> NamelessCallback:
    with self.assertRaises((NamelessCallback, RuntimeError)) as context:
      makeClass()
    exception = context.exception.__cause__ or context.exception
    self.assertIsInstance(exception, NamelessCallback)
    self.assertIsInstance(exception, SyntaxError)
    self.assertEqual(exception.msg, str(exception))
    return exception

  def test_forgetful(self) -> None:
    self.assertEqual(forgetful(len).__name__, 'wrapper')
    self.assertEqual(forgetful(len)('abc'), 3)

  def test_every_notification(self) -> None:
    roles = (
      'preGet', 'onGet', 'preSet', 'onSet', 'preDelete', 'onDelete',
      'setName',
    )
    for role in roles:
      with self.subTest(role=role):
        box = AttriBox[int](0)

        def makeClass() -> None:
          class Owner(BaseObject):
            x = box

            @getattr(x, role)
            @forgetful
            def _react(self, *args) -> None:
              """Bound at '_react', recorded as 'wrapper'."""

        exception = self._refusalOf(makeClass)
        self.assertIs(exception.desc, box)
        self.assertEqual(exception.role, role)
        self.assertEqual(exception.callback, 'wrapper')
        text = str(exception)
        self.assertIn("The '%s' decorator" % role, text)
        self.assertIn("'AttriBox' at 'Owner.x'", text)
        self.assertIn("the name 'wrapper'", text)
        self.assertIn("'Owner' does not hold", text)
        self.assertIn("written below '%s' that does not keep the name of "
                      "its function" % role, text)

  def test_every_accessor(self) -> None:
    for role in ('GET', 'SET', 'DELETE'):
      with self.subTest(role=role):
        field = Field()

        def makeClass() -> None:
          class Owner:
            f = field

            @getattr(f, role)
            @forgetful
            def _access(self, *args) -> None:
              """Bound at '_access', recorded as 'wrapper'."""

        exception = self._refusalOf(makeClass)
        self.assertIs(exception.desc, field)
        self.assertEqual(exception.role, role)
        self.assertEqual(exception.callback, 'wrapper')
        self.assertIn("The '%s' decorator" % role, str(exception))
        self.assertIn("'Field' at 'Owner.f'", str(exception))

  def test_refused_before_set_name_callbacks(self) -> None:
    log = []

    def named(desc: AttriBox) -> None:
      log.append(desc.getFieldName())

    def react(self, value: int) -> None:
      """Recorded as 'wrapper' by the first class, as 'react' after."""

    def makeClass(callback: Callable) -> type:
      box = AttriBox[int](0)
      body = {
        'x': box,
        'named': box.setName(staticmethod(named)),
        'react': box.onGet(callback),
      }
      return type('Owner', (object,), body)

    exception = self._refusalOf(lambda: makeClass(forgetful(react)))
    self.assertEqual(exception.role, 'onGet')
    self.assertEqual(log, [])
    self.assertEqual(makeClass(react)().x, 0)
    self.assertEqual(log, ['x'])

  def test_second_name(self) -> None:
    def makeClass() -> None:
      class Owner(BaseObject):
        a = b = AttriBox[int](0)

        @a.onGet
        @forgetful
        def _react(self, value: int) -> None:
          """Bound at '_react', recorded as 'wrapper'."""

    self.assertEqual(self._refusalOf(makeClass).callback, 'wrapper')

    class Fine(BaseObject):
      a = b = AttriBox[int](0)

      @a.onSet
      def _react(self, value: int) -> None:
        self.seen = value

    fine = Fine()
    fine.b = 3
    self.assertEqual(fine.seen, 3)

  def test_clone_through_this(self) -> None:
    class Parent(BaseObject):
      x = AttriBox[int](0)

      @x.onSet
      def _react(self, value: int) -> None:
        self.seen = value

    class Child(Parent):
      def _watch(self, value: int) -> None:
        self.watched = value

      _watch = THIS[Parent].x.onSet(_watch)

    child = Child()
    child.x = 4
    self.assertEqual((child.seen, child.watched), (4, 4))

    def makeClass() -> None:
      class Wrong(Parent):
        def _watch(self, value: int) -> None:
          """Bound at '_watch', recorded as 'wrapper'."""

        _watch = THIS[Parent].x.onSet(forgetful(_watch))

    exception = self._refusalOf(makeClass)
    self.assertEqual(exception.role, 'onSet')
    self.assertEqual(exception.callback, 'wrapper')
    self.assertIn("'AttriBox' at 'Wrong.x'", str(exception))

  def test_overloaded_callback(self) -> None:
    class Owner(BaseObject):
      x = AttriBox[int](0)

      @overload(int)
      @x.onSet
      def _react(self, value: int) -> None:
        self.seen = value

      @overload(str)
      def _react(self, value: str) -> None:
        self.seen = value

    owner = Owner()
    owner.x = 6
    self.assertEqual(owner.seen, 6)
    owner._react('six')
    self.assertEqual(owner.seen, 'six')

  def test_name_held_by_a_base(self) -> None:
    class Base:
      def _react(self, value: int) -> None:
        self.seen = value

    class Owner(Base):
      x = AttriBox[int](0)
      x.onSet(Base._react)

    owner = Owner()
    owner.x = 8
    self.assertEqual(owner.seen, 8)

  def test_copied_field(self) -> None:
    class Owner:
      f = Field()

      @f.GET
      def _getF(self) -> int:
        return 5

    class Heir(Owner):
      g = Field(Owner.f)

    self.assertEqual(Heir().g, 5)

  def test_registered_after_the_class(self) -> None:
    log = []

    class Parent(BaseObject):
      x = AttriBox[int](0)

    class Child(Parent):
      @Parent.x.onSet
      def _react(self, value: int) -> None:
        log.append(value)

    Child().x = 9
    self.assertEqual(log, [9])

  def test_name_held_later(self) -> None:
    log = []

    def _react(self, value: int) -> None:
      log.append((type(self).__name__, value))

    class Base(BaseObject):
      #  Equal to everything, and still not the callback.
      anything = ANY
      x = AttriBox[int](0)
      x.onSet(_react)

    class Handlers:
      """Holds the callback for a class listing it beside the box."""

    Handlers._react = _react

    class Heir(Base):
      def _react(self, value: int) -> None:
        log.append(('heir', value))

    class Both(Base, Handlers):
      """Finds the callback on the mixin."""

    class Given(Base):
      """Is given the callback once it is made."""

    Given._react = _react
    for cls in (Heir, Both, Given):
      cls().x = 1
    self.assertEqual(log, [('heir', 1), ('Both', 1), ('Given', 1)])

  def test_held_by_an_other_kind(self) -> None:
    for kind in (classmethod, staticmethod):
      with self.subTest(kind=kind.__name__):
        def makeClass() -> None:
          class Owner(BaseObject):
            x = AttriBox[int](0)

            @kind
            @x.onSet
            @forgetful
            def _react(*args) -> None:
              """Bound under a layer written above the decorator."""

        self.assertEqual(self._refusalOf(makeClass).callback, 'wrapper')

  def test_raised_by_hand_without_a_place(self) -> None:
    desc = object()
    exception = NamelessCallback(desc, 'onGet', 'wrapper')
    self.assertIs(exception.desc, desc)
    self.assertEqual(exception.role, 'onGet')
    self.assertEqual(exception.callback, 'wrapper')
    self.assertIn("'object' at 'object.object'", str(exception))
