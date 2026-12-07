"""
TestLateClassWait tests 'WAIT' of 'BaseMeta', which stands in a class
body for a class made later.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

import gc
import weakref

from worktoy.core.sentinels import ARGS
from worktoy.dispatch import overload, TypeSig
from worktoy.mcls import BaseMeta, BaseObject
from worktoy.waitaminute import TypeException, MissingVariable
from worktoy.waitaminute.dispatch import DispatchException
from worktoy.waitaminute.meta import IllegalInstantiation
from . import MclsTest


class TestLateClassWait(MclsTest):
  """
  'SomeMeta.WAIT['Name']' gives the class of that name made by 'SomeMeta'
  or by a metaclass based on it, and while there is none, a placeholder
  class, the same one for every 'WAIT' of the name through 'SomeMeta'. A
  signature naming the placeholder takes no call until the class is
  made; then the class takes the place of the placeholder in every
  signature, in the waiting class and in the classes built on it, before
  and after. A placeholder read before the class was made and written
  in a body after holds the class from the start. 'getWaiting' names
  what is waited for, 'getLates' gives the classes that were waited for
  and are made. The names of the tests are their own, since what is
  waited for is kept for the whole process.
  """

  def test_a_made_class(self) -> None:
    class WaitMadeA(BaseObject):
      pass

    self.assertIs(BaseMeta.WAIT['WaitMadeA'], WaitMadeA)

  def test_the_placeholder(self) -> None:
    first = BaseMeta.WAIT['WaitPlaceB']
    self.assertIs(BaseMeta.WAIT['WaitPlaceB'], first)
    self.assertIsInstance(first, type)
    self.assertEqual(first.__name__, 'WaitPlaceB')
    self.assertEqual(str(first), "BaseMeta.WAIT['WaitPlaceB']")
    self.assertFalse(isinstance(object(), first))
    self.assertFalse(isinstance(BaseObject(), first))
    self.assertTrue(issubclass(first, first))
    self.assertFalse(issubclass(BaseObject, first))
    with self.assertRaises(IllegalInstantiation) as context:
      first()
    self.assertIs(context.exception.cls, first)

  def test_a_name_is_text(self) -> None:
    with self.assertRaises(TypeException) as context:
      _ = BaseMeta.WAIT[3]
    self.assertEqual(context.exception.varName, 'lateName')
    self.assertEqual(context.exception.actualObject, 3)
    self.assertEqual(context.exception.expectedTypes, (str,))

  def test_read_through_a_metaclass(self) -> None:
    unbound = BaseMeta.__dict__['WAIT']
    with self.assertRaises(MissingVariable) as context:
      _ = unbound['WaitUnbound']
    self.assertEqual(context.exception.varName, '__wait_scope__')
    self.assertIs(context.exception.instance, unbound)

  def test_the_family_of_the_metaclass(self) -> None:
    class WaitSubMetaC(BaseMeta):
      pass

    class WaitScopeC(BaseObject):
      pass

    class WaitScopeD(BaseObject, metaclass=WaitSubMetaC):
      pass

    self.assertIsNot(WaitSubMetaC.WAIT['WaitScopeC'], WaitScopeC)
    self.assertIn('WaitScopeC', WaitSubMetaC.getWaiting())
    self.assertIs(WaitSubMetaC.WAIT['WaitScopeD'], WaitScopeD)
    self.assertIs(BaseMeta.WAIT['WaitScopeD'], WaitScopeD)

  def test_one_name_two_metaclasses(self) -> None:
    class WaitSubMetaJ(BaseMeta):
      pass

    outer = BaseMeta.WAIT['WaitLateJ']
    inner = WaitSubMetaJ.WAIT['WaitLateJ']
    self.assertIsNot(outer, inner)
    self.assertIs(WaitSubMetaJ.WAIT['WaitLateJ'], inner)
    self.assertEqual(BaseMeta.getWaiting().count('WaitLateJ'), 1)
    self.assertIn('WaitLateJ', WaitSubMetaJ.getWaiting())

    class WaitLateJ(BaseObject, metaclass=WaitSubMetaJ):
      pass

    self.assertIn(WaitLateJ, BaseMeta.getLates())
    self.assertEqual(BaseMeta.getLates().count(WaitLateJ), 1)
    self.assertNotIn('WaitLateJ', BaseMeta.getWaiting())

  def test_settled_for_one_metaclass(self) -> None:
    class WaitSubMetaM(BaseMeta):
      pass

    outer = BaseMeta.WAIT['WaitLateM']
    inner = WaitSubMetaM.WAIT['WaitLateM']

    class WaitLateM(BaseObject):
      pass

    self.assertIs(BaseMeta.WAIT['WaitLateM'], WaitLateM)
    self.assertIs(WaitSubMetaM.WAIT['WaitLateM'], inner)
    self.assertIsNot(outer, inner)
    self.assertIn('WaitLateM', BaseMeta.getWaiting())
    self.assertIn('WaitLateM', WaitSubMetaM.getWaiting())

  def test_lates_in_either_order(self) -> None:
    class WaitSubMetaN(BaseMeta):
      pass

    _ = WaitSubMetaN.WAIT['WaitLateN']
    _ = BaseMeta.WAIT['WaitLateN']

    class WaitLateN(BaseObject):
      pass

    self.assertIn(WaitLateN, BaseMeta.getLates())
    self.assertNotIn(WaitLateN, WaitSubMetaN.getLates())

  def test_a_metaclass_equal_to_anything(self) -> None:
    class Eager(type):
      #  Compared by identity, a class of 'Eager' never asks its '__eq__',
      #  which would answer 'True' to anything if it were asked.
      def __eq__(cls, other: object) -> bool:
        return True  # pragma: no cover, no mutate

      __hash__ = type.__hash__

    class Odd(metaclass=Eager):
      pass

    placeholder = BaseMeta.WAIT['WaitPlaceO']
    self.assertFalse(issubclass(Odd, placeholder))
    sig = TypeSig(Odd, ARGS[Odd])
    sig.swapType(placeholder, int)
    self.assertIs(sig.getRawTypes()[0], Odd)
    self.assertIs(sig.getRawTypes()[1].__inner_type__, Odd)

  def test_swap_type(self) -> None:
    class Stand(BaseObject):
      pass

    class Real(BaseObject):
      pass

    def makeHolder() -> type:
      class Holder(BaseObject):
        @overload(Stand)
        def one(self, item: object) -> str:
          return 'one'

        @overload.flex(Stand, int, str, float)
        def four(self, item: object, n: int, s: str, x: float) -> str:
          return s

        @overload(str, ARGS[Stand])
        def many(self, text: str, *items: object) -> int:
          return len(items)

      return Holder

    real = Real()
    throughDispatchers = makeHolder()
    for name in ('one', 'four', 'many'):
      throughDispatchers.__dict__[name].swapType(Stand, Real)
    throughSpace = makeHolder()
    throughSpace.__namespace__.swapType(Stand, Real)
    for holder in (throughDispatchers, throughSpace):
      with self.subTest(holder=holder):
        self.assertEqual(holder().one(real), 'one')
        self.assertEqual(holder().four(real, 1, 'b', 0.5), 'b')
        self.assertEqual(holder().many('a', real, real), 2)
        with self.assertRaises(DispatchException):
          holder().one(Stand())

  def test_no_call_before_the_class(self) -> None:
    late = BaseMeta.WAIT['WaitLateE']

    class Waiter(BaseObject):
      @overload(late)
      def poke(self, item: object) -> str:
        """Takes the late class."""

      @overload(int)
      def poke(self, number: int) -> str:
        return 'int'

      @overload(late)
      def only(self, item: object) -> str:
        """Takes the late class alone."""

    waiter = Waiter()
    self.assertEqual(waiter.poke(1), 'int')
    with self.assertRaises(DispatchException) as context:
      waiter.only(1)
    self.assertEqual(context.exception.posArgs, (1,))
    self.assertIn("Waiter.only", str(context.exception))

  def test_settled(self) -> None:
    late = BaseMeta.WAIT['WaitLateF']

    class Waiter(BaseObject):
      @overload(late)
      def poke(self, item: object) -> tuple:
        return 'late', type(self).__name__

      @overload(str, ARGS[late])
      def many(self, text: str, *items: object) -> int:
        return len(items)

      @overload.flex(late, int)
      def pair(self, item: object, number: int) -> int:
        return number

      @overload.flex(late, int, str, float)
      def four(self, item: object, n: int, s: str, x: float) -> str:
        return s

      @overload(late)
      def kind(self, item: object) -> str:
        return 'bound'

      @staticmethod
      @overload(late)
      def kind(item: object) -> str:
        return 'static'

    class Before(Waiter):
      pass

    class Left(Waiter):
      pass

    class Right(Waiter):
      pass

    class Bottom(Left, Right):
      pass

    for cls in (Waiter, Before, Bottom):
      with self.subTest(cls=cls.__name__):
        with self.assertRaises(DispatchException):
          cls().poke(1)
    compiled = [cls.poke for cls in (Waiter, Before, Bottom)]

    class WaitLateF(BaseObject):
      pass

    class After(Waiter):
      pass

    item = WaitLateF()
    for cls, old in zip((Waiter, Before, Bottom), compiled):
      with self.subTest(cls=cls.__name__):
        self.assertIsNot(cls.poke, old)
    for cls in (Waiter, Before, Bottom, After):
      with self.subTest(cls=cls.__name__):
        self.assertEqual(cls().poke(item), ('late', cls.__name__))
    waiter = Waiter()
    self.assertEqual(waiter.many('a', item, item), 2)
    self.assertEqual(waiter.many('a'), 0)
    self.assertEqual(waiter.pair(3, item), 3)
    self.assertEqual(waiter.pair(item, 3), 3)
    self.assertEqual(waiter.four(0.5, 'b', item, 2), 'b')
    self.assertEqual(waiter.kind(item), 'bound')
    self.assertEqual(Waiter.kind(item), 'static')
    self.assertIs(BaseMeta.WAIT['WaitLateF'], WaitLateF)

  def test_read_before_written_after(self) -> None:
    late = BaseMeta.WAIT['WaitLateK']

    class WaitLateK(BaseObject):
      pass

    class Later(BaseObject):
      @overload(late)
      def take(self, item: WaitLateK) -> str:
        return 'taken'

    self.assertEqual(Later().take(WaitLateK()), 'taken')
    sigs = Later.__namespace__.getOverloads()['take']
    self.assertEqual(sigs[0][0].getRawTypes(), (WaitLateK,))
    self.assertEqual(sigs[0][0].getDeclaredTypes(), (WaitLateK,))

  def test_a_waiting_class_gone(self) -> None:
    late = BaseMeta.WAIT['WaitLateL']

    def makeWaiter() -> weakref.ref:
      class Gone(BaseObject):
        @overload(late)
        def take(self, item: object) -> str:
          """Takes the late class."""

      return weakref.ref(Gone)

    gone = makeWaiter()

    class Rebind(BaseObject):
      """The hooks bind to this namespace, letting go of the last."""

    gc.collect()
    self.assertIsNone(gone())

    class WaitLateL(BaseObject):
      pass

    self.assertIn(WaitLateL, BaseMeta.getLates())

  def test_waiting_and_lates(self) -> None:
    class WaitSubMetaG(BaseMeta):
      pass

    _ = BaseMeta.WAIT['WaitLateG']
    _ = WaitSubMetaG.WAIT['WaitLateH']
    self.assertIsInstance(BaseMeta.getWaiting(), tuple)
    self.assertIsInstance(BaseMeta.getLates(), tuple)
    self.assertIn('WaitLateG', BaseMeta.getWaiting())
    self.assertIn('WaitLateH', BaseMeta.getWaiting())
    self.assertIn('WaitLateH', WaitSubMetaG.getWaiting())
    self.assertNotIn('WaitLateG', WaitSubMetaG.getWaiting())

    class WaitLateG(BaseObject):
      pass

    self.assertNotIn('WaitLateG', BaseMeta.getWaiting())
    self.assertIn(WaitLateG, BaseMeta.getLates())
    self.assertNotIn(WaitLateG, WaitSubMetaG.getLates())

    class WaitLateH(BaseObject):
      pass

    self.assertIn('WaitLateH', WaitSubMetaG.getWaiting())
    self.assertNotIn(WaitLateH, BaseMeta.getLates())
