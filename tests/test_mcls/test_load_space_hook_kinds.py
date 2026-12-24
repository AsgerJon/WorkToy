"""
TestLoadSpaceHookKinds tests how 'LoadSpaceHook' from
'worktoy.mcls.space_hooks' takes overloads of the names Python treats
specially.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from typing import TYPE_CHECKING

from worktoy.core.sentinels import ARGS
from worktoy.dispatch import abstract, overload
from worktoy.mcls import ABCObject, BaseObject
from worktoy.waitaminute.dispatch import DispatchException
from . import MclsTest

if TYPE_CHECKING:  # pragma: no cover, no mutate
  from typing import Any


class TestLoadSpaceHookKinds(MclsTest):
  """
  Python makes '__class_getitem__' and '__init_subclass__' classmethods
  and '__new__' a staticmethod without being told, and calls what a class
  holds at '__get__' without binding it. The tests pin that the first two
  are classmethods when overloaded as well, in every role and beside plain
  Python, that '@staticmethod' written out stays, that the name bound in
  the body decides, that '__new__' works, and that an overloaded '__get__'
  is refused at its line.
  """

  def test_class_getitem(self) -> None:
    class Plain:
      def __class_getitem__(cls, key: Any) -> tuple:
        return cls.__name__, key

    class PlainSub(Plain):
      """Inherits."""

    class Shelf(BaseObject):
      @overload(int)
      def __class_getitem__(cls, key: int) -> tuple:
        return cls.__name__, key

      @overload(str)
      def __class_getitem__(cls, key: str) -> tuple:
        return cls.__name__, key.upper()

    class Sub(Shelf):
      @overload(float)
      def __class_getitem__(cls, key: float) -> tuple:
        return cls.__name__, key

    self.assertEqual(Plain[3], ('Plain', 3))
    self.assertEqual(PlainSub[3], ('PlainSub', 3))
    self.assertEqual((Shelf[3], Shelf['a']), (('Shelf', 3), ('Shelf', 'A')))
    self.assertEqual((Sub[3], Sub[1.5]), (('Sub', 3), ('Sub', 1.5)))
    kinds = Shelf.__namespace__.getMethodKinds()
    self.assertEqual(kinds, {'__class_getitem__': (classmethod,)})
    with self.assertRaises(DispatchException) as context:
      _ = Shelf[None]
    exception = context.exception
    self.assertIs(exception.dispatch, Shelf.__dict__['__class_getitem__'])
    self.assertEqual(exception.posArgs, (None,))
    self.assertEqual(exception.keyArgs, {})
    self.assertIn("'Shelf.__class_getitem__'", str(exception))

  def test_init_subclass(self) -> None:
    seen = []

    class Plain:
      def __init_subclass__(cls, **kwargs) -> None:
        seen.append((cls.__name__, kwargs))

    class Plugin(BaseObject):
      @overload()
      def __init_subclass__(cls, **kwargs) -> None:
        seen.append((cls.__name__, kwargs))

    class PlainCsv(Plain, tag='csv'):
      """Made by Python."""

    class Csv(Plugin, tag='csv'):
      """Made by worktoy."""

    class Tsv(Csv):
      """One step further."""

    self.assertEqual(seen, [
      ('PlainCsv', {'tag': 'csv'}), ('Csv', {'tag': 'csv'}), ('Tsv', {}),
    ])

  def test_every_role(self) -> None:
    ended = []

    class Shelf(BaseObject):
      @overload.flex(int, str)
      def __class_getitem__(cls, n: int, s: str) -> tuple:
        return cls.__name__, n, s

      @overload(bytes, ARGS[bytes])
      def __class_getitem__(cls, *raw) -> tuple:
        return (cls.__name__, *raw)

      @overload.fallback
      def __class_getitem__(cls, *args) -> tuple:
        return cls.__name__, 'fallback', args

      @overload.finalize
      def __class_getitem__(cls, *args) -> None:
        ended.append((cls.__name__, args))

    self.assertEqual(Shelf.__class_getitem__('a', 1), ('Shelf', 1, 'a'))
    self.assertEqual(Shelf[b'a'], ('Shelf', b'a'))
    self.assertEqual(Shelf[1.5], ('Shelf', 'fallback', (1.5,)))
    self.assertEqual(ended, [
      ('Shelf', ('a', 1)), ('Shelf', (b'a',)), ('Shelf', (1.5,)),
    ])

  def test_kind_written_out(self) -> None:
    class Shelf(BaseObject):
      @staticmethod
      @overload(int)
      def __class_getitem__(key: int) -> tuple:
        return 'above', key

      @overload(str)
      @staticmethod
      def __class_getitem__(key: str) -> tuple:
        return 'below', key

      @classmethod
      @overload(float)
      def __class_getitem__(cls, key: float) -> tuple:
        return cls.__name__, key

      @overload(bytes)
      def __class_getitem__(cls, key: bytes) -> tuple:
        return cls.__name__, key

    self.assertEqual(Shelf[1], ('above', 1))
    self.assertEqual(Shelf['a'], ('below', 'a'))
    self.assertEqual(Shelf[1.5], ('Shelf', 1.5))
    self.assertEqual(Shelf[b'a'], ('Shelf', b'a'))
    kinds = Shelf.__namespace__.getMethodKinds()['__class_getitem__']
    self.assertEqual(kinds, (staticmethod, classmethod))

  def test_name_bound_in_the_body_decides(self) -> None:
    def lookUp(receiver: Any, key: int) -> tuple:
      return receiver, key

    def __class_getitem__(receiver: Any, key: int) -> tuple:
      return receiver, key

    class Shelf(BaseObject):
      __class_getitem__ = overload(int)(lookUp)

    class Other(BaseObject):
      find = overload(int)(__class_getitem__)

    other = Other()
    self.assertEqual(Shelf[1], (Shelf, 1))
    self.assertEqual(Shelf().__class_getitem__(1), (Shelf, 1))
    self.assertEqual(other.find(1), (other, 1))
    self.assertEqual(Other.__namespace__.getMethodKinds(), {'find': (None,)})

  def test_new(self) -> None:
    class Point(BaseObject):
      @overload(int)
      def __new__(cls, x: int) -> Any:
        self = super().__new__(cls)
        self.x = x
        return self

      @overload(str)
      def __new__(cls, x: str) -> Any:
        return cls(len(x))

    class Pixel(Point):
      @overload(float)
      def __new__(cls, x: float) -> Any:
        return super().__new__(cls, int(x))

    self.assertEqual((Point(3).x, Point('four').x), (3, 4))
    self.assertEqual((Pixel(3).x, Pixel('four').x, Pixel(5.0).x), (3, 4, 5))
    self.assertIs(type(Pixel(5.0)), Pixel)
    self.assertIs(type(Point.__new__(Pixel, 3)), Pixel)

  def test_get_refused(self) -> None:
    def read(self: Any, instance: Any, owner: type) -> None:
      """Never run."""

    records = (
      overload(object, type)(read),
      overload.fallback(read),
      overload.finalize(read),
      overload(object, type)(classmethod(read)),
    )
    for record in records:
      with self.subTest(record=str(record)):
        with self.assertRaises(TypeError) as context:
          class Reader(BaseObject):
            __get__ = record
        self.assertIs(type(context.exception), TypeError)
        for text in ("'Reader'", "'__get__'", "'__instance_get__'"):
          self.assertIn(text, str(context.exception))
    with self.assertRaises(TypeError) as context:
      class AbstractReader(ABCObject):
        __get__ = overload(object, type)(abstract(read))
    self.assertIs(type(context.exception), TypeError)
    self.assertIn("'AbstractReader'", str(context.exception))

  def test_get_written_plainly(self) -> None:
    class Reader(BaseObject):
      def __get__(self, instance: Any, owner: type) -> str:
        return 'read'

    class Holder(BaseObject):
      field = Reader()

    self.assertEqual((Holder.field, Holder().field), ('read', 'read'))
