"""
TestABCImplicitKinds tests abstract declarations of the names Python
makes classmethods without being told, in a class 'ABCMeta' of
'worktoy.mcls' builds.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from typing import TYPE_CHECKING

from worktoy.dispatch import abstract, overload
from worktoy.mcls import ABCObject
from worktoy.waitaminute.meta import WrongImplementation
from . import MclsTest

if TYPE_CHECKING:  # pragma: no cover, no mutate
  from typing import Any


class TestABCImplicitKinds(MclsTest):
  """
  An implementation is the same kind of method as its abstract
  declaration, and '__class_getitem__' and '__init_subclass__' are
  classmethods whether or not the body says so. The tests pin that a
  declaration and an implementation, each plain or overloaded, with or
  without '@classmethod', agree in kind, and that a staticmethod still
  does not implement one.
  """

  @staticmethod
  def _dress(func: Any, overloaded: bool, marked: bool) -> Any:
    """Gives 'func' the decorators of one way of writing it."""
    if marked:
      func = classmethod(func)
    if overloaded:
      func = overload(int)(func)
    return func

  def _declare(self, overloaded: bool, marked: bool) -> type:
    """Gives a class declaring '__class_getitem__' abstract."""

    def lookUp(cls, key: int) -> tuple: ...

    class Model(ABCObject):
      __class_getitem__ = self._dress(abstract(lookUp), overloaded, marked)

    return Model

  def test_every_way_of_writing_it(self) -> None:
    def lookUp(cls, key: int) -> tuple:
      return cls.__name__, key

    ways = [(a, b) for a in (False, True) for b in (False, True)]
    for declared in ways:
      Model = self._declare(*declared)
      label = 'classmethod __class_getitem__'
      if declared[0]:
        label = '%s(int)' % label
      with self.subTest(declared=declared):
        self.assertEqual(Model.__missing_implementations__, (label,))
        self.assertIsNone(Model[3])
      for written in ways:
        with self.subTest(declared=declared, written=written):
          class Shelf(Model):
            __class_getitem__ = self._dress(lookUp, *written)

          self.assertEqual(Shelf.__missing_implementations__, ())
          self.assertEqual(Shelf[3], ('Shelf', 3))
          self.assertIsInstance(Shelf(), Model)

  def test_staticmethod_implements_nothing(self) -> None:
    def lookUp(key: int) -> None:
      """Never run."""

    for overloaded in (False, True):
      Model = self._declare(overloaded, False)
      name = Model.__missing_implementations__[0]
      with self.subTest(overloaded=overloaded):
        with self.assertRaises(WrongImplementation) as context:
          class Shelf(Model):
            __class_getitem__ = staticmethod(lookUp)
        exception = context.exception
        self.assertEqual(exception.className, 'Shelf')
        self.assertEqual(exception.name, name)
        self.assertEqual(exception.declared,
                         'a classmethod taking 1 by position')
        self.assertEqual(exception.written,
                         'a staticmethod taking 1 by position')
        self.assertIn("'%s' wrongly" % name, str(exception))

  def test_init_subclass(self) -> None:
    seen = []

    class Plugin(ABCObject):
      @abstract
      def __init_subclass__(cls, **kwargs) -> None: ...

    class OverPlugin(ABCObject):
      @overload()
      @abstract
      def __init_subclass__(cls, **kwargs) -> None: ...

    for base in (Plugin, OverPlugin):
      with self.subTest(base=base.__name__):
        seen.clear()

        class Plain(base):
          def __init_subclass__(cls, **kwargs) -> None:
            seen.append((cls.__name__, kwargs))

        class Overloaded(base):
          @overload()
          def __init_subclass__(cls, **kwargs) -> None:
            seen.append((cls.__name__, kwargs))

        class PlainKid(Plain, tag=1):
          """Told to 'Plain'."""

        class OverloadedKid(Overloaded, tag=2):
          """Told to 'Overloaded'."""

        self.assertEqual(Plain.__missing_implementations__, ())
        self.assertEqual(Overloaded.__missing_implementations__, ())
        self.assertEqual(seen, [
          ('PlainKid', {'tag': 1}), ('OverloadedKid', {'tag': 2}),
        ])
