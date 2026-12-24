"""
TestLateClassAbstract tests an abstract overload whose signature names
a class made later, through 'WAIT' of 'BaseMeta'.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from worktoy.dispatch import abstract, overload
from worktoy.mcls import BaseMeta, BaseObject, ABCObject
from worktoy.waitaminute.meta import MissingImplementation
from worktoy.waitaminute.meta import WrongImplementation
from . import MclsTest


class TestLateClassAbstract(MclsTest):
  """
  An abstract overload at a signature naming a class not made yet is a
  requirement from the moment the body declaring it ends: the class is
  refused while it lacks it, and the classes built on it are held to
  it, before the late class is made and after. Before, a subclass writes
  the signature with the same 'WAIT'; after, with the class itself or
  with the 'WAIT', which then gives the class.
  """

  def test_required_before_the_class(self) -> None:
    late = BaseMeta.WAIT['AbstractLateA']

    class Model(ABCObject):
      @overload(late)
      @abstract
      def take(self, item: object) -> str: ...

    class Silent(Model):
      pass

    class Written(Model):
      @overload(late)
      def take(self, item: object) -> str:
        """Written before the class is made."""

    expected = ('take(AbstractLateA)',)
    self.assertEqual(Model.__missing_implementations__, expected)
    self.assertEqual(Silent.__missing_implementations__, expected)
    self.assertEqual(Written.__missing_implementations__, ())
    for cls in (Model, Silent):
      with self.subTest(cls=cls.__name__):
        with self.assertRaises(MissingImplementation) as context:
          cls()
        self.assertIs(context.exception.cls, cls)
        self.assertEqual(context.exception.names, expected)
    self.assertIsInstance(Written(), Model)
    with self.assertRaises(WrongImplementation) as context:
      class Wrong(Model):
        @staticmethod
        @overload(late)
        def take(first: object, second: object) -> str: ...
    self.assertEqual(context.exception.className, 'Wrong')
    self.assertEqual(context.exception.name, 'take(AbstractLateA)')
    self.assertEqual(context.exception.declared,
                     'a method taking 1 by position')
    self.assertEqual(context.exception.written,
                     'a staticmethod taking 2 by position')

  def test_required_after_the_class(self) -> None:
    late = BaseMeta.WAIT['AbstractLateB']

    class Model(ABCObject):
      @overload(late)
      @abstract
      def take(self, item: object) -> str: ...

    class Early(Model):
      @overload(late)
      def take(self, item: object) -> str:
        return 'early'

    class AbstractLateB(BaseObject):
      pass

    class Silent(Model):
      pass

    class Written(Model):
      @overload(AbstractLateB)
      def take(self, item: AbstractLateB) -> str:
        return 'written'

    class Waited(Model):
      @overload(BaseMeta.WAIT['AbstractLateB'])
      def take(self, item: AbstractLateB) -> str:
        return 'waited'

    expected = ('take(AbstractLateB)',)
    self.assertEqual(Model.__missing_implementations__, expected)
    self.assertEqual(Silent.__missing_implementations__, expected)
    with self.assertRaises(MissingImplementation):
      Silent()
    item = AbstractLateB()
    self.assertEqual(Early().take(item), 'early')
    self.assertEqual(Written().take(item), 'written')
    self.assertEqual(Waited().take(item), 'waited')
    self.assertEqual(Written.__missing_implementations__, ())
    with self.assertRaises(WrongImplementation) as context:
      class Wrong(Model):
        @staticmethod
        @overload(AbstractLateB)
        def take(first: object, second: object) -> str: ...
    self.assertEqual(context.exception.name, 'take(AbstractLateB)')

  def test_read_before_written_after(self) -> None:
    late = BaseMeta.WAIT['AbstractLateC']

    class AbstractLateC(BaseObject):
      pass

    class Model(ABCObject):
      @overload(AbstractLateC)
      @abstract
      def take(self, item: AbstractLateC) -> str: ...

    class Written(Model):
      @overload(late)
      def take(self, item: AbstractLateC) -> str:
        return 'written'

    self.assertEqual(Written.__missing_implementations__, ())
    self.assertEqual(Written().take(AbstractLateC()), 'written')
    with self.assertRaises(WrongImplementation) as context:
      class Wrong(Model):
        @staticmethod
        @overload(late)
        def take(first: object, second: object) -> str: ...
    self.assertEqual(context.exception.className, 'Wrong')
    self.assertEqual(context.exception.name, 'take(AbstractLateC)')
    self.assertEqual(context.exception.declared,
                     'a method taking 1 by position')
    self.assertEqual(context.exception.written,
                     'a staticmethod taking 2 by position')
