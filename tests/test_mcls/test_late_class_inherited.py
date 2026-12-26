"""
TestLateClassInherited tests a class body writing a signature its base
declares at a late class, where the two do not spell that class alike.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from typing import Any

from worktoy.core.sentinels import ARGS, THIS
from worktoy.dispatch import abstract, overload
from worktoy.mcls import ABCObject, BaseMeta, BaseObject
from worktoy.waitaminute.meta import WrongImplementation
from . import MclsTest


class Castable(BaseObject):
  """A class any value may be cast to."""

  @classmethod
  def __cast_as__(cls, value: Any) -> Any:
    return cls()


class TestLateClassInherited(MclsTest):
  """
  A base declares a signature at a class not made yet, and a class based
  on it writes that signature anew. The late class may be made while the
  body of the second class runs, below the line writing the signature, or
  be the second class itself, which writes it with 'THIS'. Either way the
  two signatures are one: the nearer function takes every call, one
  reaching it through a cast included, and an abstract overload written so
  is written.
  """

  def test_made_during_the_body(self) -> None:
    class Garage(BaseObject):
      @overload(BaseMeta.WAIT['InheritA'])
      def fit(self, wheel: object) -> str:
        return 'garage'

      @overload(int, ARGS[BaseMeta.WAIT['InheritA']])
      def many(self, *wheels: object) -> str:
        return 'garage'

      @overload.flex(BaseMeta.WAIT['InheritA'], int, str, float)
      def four(self, *args: object) -> str:
        return 'garage'

    class Shop(Garage):
      @overload(BaseMeta.WAIT['InheritA'])
      def fit(self, wheel: object) -> str:
        return 'shop'

      @overload(int, ARGS[BaseMeta.WAIT['InheritA']])
      def many(self, *wheels: object) -> str:
        return 'shop'

      @overload.flex(float, BaseMeta.WAIT['InheritA'], int, str)
      def four(self, *args: object) -> str:
        return 'shop'

      class InheritA(Castable):
        pass

    for wheel in (Shop.InheritA(), 'cast'):
      with self.subTest(wheel=wheel):
        self.assertEqual(Shop().fit(wheel), 'shop')
        self.assertEqual(Shop().many(1, wheel), 'shop')
        self.assertEqual(Shop().four(1, 'a', 0.5, wheel), 'shop')
        self.assertEqual(Garage().fit(wheel), 'garage')
        self.assertEqual(Garage().many(1, wheel), 'garage')
        self.assertEqual(Garage().four(1, 'a', 0.5, wheel), 'garage')

  def test_the_late_class_itself(self) -> None:
    class Node(BaseObject):
      @overload(BaseMeta.WAIT['InheritB'])
      def join(self, leaf: object) -> str:
        return 'node'

    class InheritB(Node, Castable):
      @overload(THIS)
      def join(self, leaf: object) -> str:
        return 'leaf'

    for leaf in (InheritB(), 'cast'):
      with self.subTest(leaf=leaf):
        self.assertEqual(InheritB().join(leaf), 'leaf')
        self.assertEqual(Node().join(leaf), 'node')

  def test_abstract_made_during_the_body(self) -> None:
    class Model(ABCObject):
      @overload(BaseMeta.WAIT['InheritC'])
      @abstract
      def take(self, row: object) -> str: ...

    class Table(Model):
      @overload(BaseMeta.WAIT['InheritC'])
      def take(self, row: object) -> str:
        return 'table'

      class InheritC(BaseObject):
        pass

    self.assertEqual(Table.__missing_implementations__, ())
    self.assertEqual(Table().take(Table.InheritC()), 'table')

  def test_abstract_below_the_class_writing_it(self) -> None:
    class Model(ABCObject):
      @overload(BaseMeta.WAIT['InheritH'])
      @abstract
      def take(self, row: object) -> str: ...

    class Table(Model):
      @overload(BaseMeta.WAIT['InheritH'])
      def take(self, row: object) -> str:
        return 'table'

    class Below(Table):
      pass

    class Other(Model):
      @overload(BaseMeta.WAIT['InheritI'])
      def take(self, row: object) -> str:
        """Takes another late class than the one declared."""

    class BelowOther(Other):
      pass

    self.assertEqual(Below.__missing_implementations__, ())
    self.assertEqual(BelowOther.__missing_implementations__,
                     ('take(InheritH)',))

    class InheritH(BaseObject):
      pass

    self.assertEqual(Below().take(InheritH()), 'table')

  def test_abstract_the_late_class_itself(self) -> None:
    class Node(ABCObject):
      @overload(BaseMeta.WAIT['InheritD'])
      @abstract
      def join(self, leaf: object) -> str: ...

    with self.assertRaises(WrongImplementation) as context:
      class InheritD(Node):
        @staticmethod
        @overload(THIS)
        def join(first: object, second: object) -> str: ...
    self.assertEqual(context.exception.className, 'InheritD')
    self.assertEqual(context.exception.name, 'join(InheritD)')

    class InheritD(Node):
      @overload(THIS)
      def join(self, leaf: object) -> str:
        return 'leaf'

    self.assertEqual(InheritD.__missing_implementations__, ())
    self.assertEqual(InheritD().join(InheritD()), 'leaf')

  def test_two_spellings(self) -> None:
    class Node(BaseObject):
      @overload(BaseMeta.WAIT['test_late_class_inherited.InheritE'])
      def join(self, leaf: object) -> str:
        return 'node'

    class InheritE(Node, Castable):
      @overload(BaseMeta.WAIT['InheritE'])
      def join(self, leaf: object) -> str:
        return 'leaf'

    for leaf in (InheritE(), 'cast'):
      with self.subTest(leaf=leaf):
        self.assertEqual(InheritE().join(leaf), 'leaf')
        self.assertEqual(Node().join(leaf), 'node')

  def test_another_family(self) -> None:
    class InheritMetaF(BaseMeta):
      pass

    class Node(BaseObject):
      @overload(InheritMetaF.WAIT['InheritF'])
      def join(self, leaf: object) -> str:
        return 'node'

    class InheritF(Node):
      @overload(THIS)
      def join(self, leaf: object) -> str:
        return 'leaf'

    first = InheritF
    self.assertEqual(first.getWaitingAt('join'), ('InheritF',))
    self.assertEqual(first().join(first()), 'leaf')

    class InheritF(BaseObject, metaclass=InheritMetaF):
      pass

    self.assertEqual(first.getWaitingAt('join'), ())
    self.assertEqual(first().join(first()), 'leaf')
    self.assertEqual(first().join(InheritF()), 'node')

  def test_the_name_the_class_goes_by(self) -> None:
    class InheritMetaG(BaseMeta):
      @classmethod
      def getLateName(
          mcls,
          name_: str,
          module_: str,
          qualname_: str,
          **kwargs,
      ) -> str:
        outer = qualname_.rpartition('.')[0].rpartition('.')[2]
        return '%s.%s.%s' % (kwargs.get('package', 'none'), outer, name_)

    class Root(BaseObject, metaclass=InheritMetaG):
      @overload(InheritMetaG.WAIT['InheritG'])
      def plain(self, leaf: object) -> str:
        """Takes a class no metaclass here makes."""

    class Node(Root):
      @overload(InheritMetaG.WAIT['Qt.Outer.InheritG'])
      def join(self, leaf: object) -> str:
        return 'node'

    class Outer:
      class InheritG(Node, Castable, package='Qt'):
        @overload(THIS)
        def join(self, leaf: object) -> str:
          return 'leaf'

        @overload(THIS)
        def plain(self, leaf: object) -> str:
          return 'leaf'

    Leaf = Outer.InheritG
    for leaf in (Leaf(), 'cast'):
      with self.subTest(leaf=leaf):
        self.assertEqual(Leaf().join(leaf), 'leaf')
        self.assertEqual(Leaf().plain(leaf), 'leaf')
        self.assertEqual(Node().join(leaf), 'node')
    self.assertEqual(Leaf.getWaitingAt('join'), ())
    self.assertEqual(Leaf.getWaitingAt('plain'), ('InheritG',))
