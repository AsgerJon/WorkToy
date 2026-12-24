"""
TestLateClassDuringBody tests a class made while the body waiting for it
through 'WAIT' of 'BaseMeta' still runs.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from worktoy.core.sentinels import ARGS
from worktoy.dispatch import abstract, overload
from worktoy.mcls import BaseMeta, BaseObject, ABCObject
from worktoy.waitaminute.meta import MissingImplementation
from . import MclsTest


class TestLateClassDuringBody(MclsTest):
  """
  The class a 'WAIT' names may be made while the body waiting for it still
  runs: nested in that body, or by a function the body calls, as an import
  makes the classes of a file. The waiting class does not exist yet then,
  and must hold the late class all the same once it is made itself: in
  every sort of signature, in the classes built on it, and in what an
  abstract class asks of its subclasses.
  """

  def test_nested_in_the_body(self) -> None:
    class Outer(BaseObject):
      @overload(BaseMeta.WAIT['DuringLateA'])
      def take(self, item: object) -> str:
        return 'taken'

      @overload(str, ARGS[BaseMeta.WAIT['DuringLateA']])
      def many(self, text: str, *items: object) -> int:
        return len(items)

      @overload.flex(BaseMeta.WAIT['DuringLateA'], int, str, float)
      def four(self, item: object, n: int, s: str, x: float) -> str:
        return s

      class DuringLateA(BaseObject):
        pass

      @overload(BaseMeta.WAIT['DuringLateA'])
      def after(self, item: object) -> str:
        return 'after'

    class Below(Outer):
      pass

    item = Outer.DuringLateA()
    for cls in (Outer, Below):
      with self.subTest(cls=cls.__name__):
        for name in ('take', 'many', 'four', 'after'):
          self.assertEqual(cls.getWaitingAt(name), ())
        self.assertEqual(cls().take(item), 'taken')
        self.assertEqual(cls().many('a', item, item), 2)
        self.assertEqual(cls().four(0.5, 'b', item, 2), 'b')
        self.assertEqual(cls().after(item), 'after')
    self.assertNotIn('DuringLateA', BaseMeta.getWaiting())
    self.assertIn(Outer.DuringLateA, BaseMeta.getLates())

  def test_made_by_a_call(self) -> None:
    def load() -> type:
      class DuringLateB(BaseObject):
        pass

      return DuringLateB

    class Waiter(BaseObject):
      @overload(BaseMeta.WAIT['DuringLateB'])
      def take(self, item: object) -> str:
        return 'taken'

      Loaded = load()

    class Late(Waiter.Loaded):
      pass

    self.assertEqual(Waiter().take(Waiter.Loaded()), 'taken')
    self.assertEqual(Waiter().take(Late()), 'taken')

  def test_an_abstract_overload(self) -> None:
    class Model(ABCObject):
      @overload(BaseMeta.WAIT['DuringLateC'])
      @abstract
      def take(self, item: object) -> str: ...

      class DuringLateC(BaseObject):
        pass

    class Silent(Model):
      pass

    class Written(Model):
      @overload(Model.DuringLateC)
      def take(self, item: object) -> str:
        return 'written'

    with self.assertRaises(MissingImplementation) as context:
      Silent()
    self.assertIs(context.exception.cls, Silent)
    self.assertEqual(context.exception.names, ('take(DuringLateC)',))
    self.assertIn("'take(DuringLateC)' is declared",
                  str(context.exception))
    self.assertEqual(Written().take(Model.DuringLateC()), 'written')
