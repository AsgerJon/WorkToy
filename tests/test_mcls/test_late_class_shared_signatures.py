"""
TestLateClassSharedSignatures tests which signatures are gone through as a
class that was waited for is made.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from typing import Any
from unittest import mock

from worktoy.core.sentinels import ARGS
from worktoy.dispatch import overload, TypeSig
from worktoy.ezdata import EZData
from worktoy.mcls import BaseMeta, BaseObject, BaseSpace
from worktoy.waitaminute.dispatch import DispatchException
from . import MclsTest


class TestLateClassSharedSignatures(MclsTest):
  """
  The dispatchers of a class and of those built on it hold the very
  signatures the namespaces declared, so a class made late takes its place
  in each of those once. A dispatcher holding signatures of its own is
  gone through itself: one with a signature registered by hand, a copy, as
  a dataclass takes of an overloaded method, and one built from what a
  namespace of a project hands out.
  """

  def test_each_signature_once(self) -> None:
    class SharedBase(BaseObject):
      @overload(BaseMeta.WAIT['SharedLateA'])
      def take(self, late: Any) -> str:
        return 'late'

      @overload(int)
      def take(self, n: int) -> str:
        return 'int'

      @overload(BaseMeta.WAIT['SharedLateA'], ARGS[int])
      def drop(self, *args) -> str:
        return 'tail'

    class SharedChild(SharedBase):
      @overload(str)
      def take(self, text: str) -> str:
        return 'str'

      @overload(str)
      def drop(self, text: str) -> str:
        return 'str'

    base, child = SharedBase(), SharedChild()
    self.assertEqual((child.take(1), child.take('a')), ('int', 'str'))
    asked = []
    swapType = TypeSig.swapType

    def counting(sig: TypeSig, oldType: type, newType: type) -> None:
      asked.append(sig)
      swapType(sig, oldType, newType)

    with mock.patch.object(TypeSig, 'swapType', counting):
      class SharedLateA(BaseObject):
        pass

    #  The three 'SharedBase' declares, the class naming its placeholder.
    self.assertEqual(len(asked), 3)
    late = SharedLateA()
    for holder in (base, child):
      with self.subTest(holder=type(holder).__name__):
        self.assertEqual(holder.take(late), 'late')
        self.assertEqual(holder.drop(late, 1, 2), 'tail')
    self.assertEqual(child.drop('a'), 'str')

  def test_signatures_registered_by_hand(self) -> None:
    waits = BaseMeta.WAIT['SharedLateB']

    class SharedHand(BaseObject):
      @overload(int)
      def one(self, n: int) -> str:
        return 'int'

      @overload(int)
      def tail(self, n: int) -> str:
        return 'int'

      @overload(int)
      def flex(self, n: int) -> str:
        return 'int'

      @overload(waits)
      def own(self, late: Any) -> str:
        return 'own'

    def answer(self: Any, *args) -> str:
      return 'by hand'

    held = SharedHand.__dict__
    held['one'].addSigFunc(TypeSig(waits), answer)
    held['tail'].addVariadicSigFunc(TypeSig(waits, ARGS[int]), answer)
    held['flex'].addFlexSigFunc(TypeSig(waits, int, str, bytes), answer)

    class SharedLateB(BaseObject):
      pass

    hand, late = SharedHand(), SharedLateB()
    self.assertEqual({hand.one(1), hand.tail(1), hand.flex(1)}, {'int'})
    self.assertEqual(hand.own(late), 'own')
    self.assertEqual(hand.one(late), 'by hand')
    self.assertEqual(hand.tail(late, 1), 'by hand')
    self.assertEqual(hand.flex(b'a', 'a', 1, late), 'by hand')

  def test_copy_in_a_dataclass(self) -> None:
    class SharedPairs(EZData):
      a = 1

      @overload(BaseMeta.WAIT['SharedLateC'])
      def asTuple(self, late: Any) -> str:
        return 'late'

      @overload()
      def asTuple(self) -> str:
        return 'none'

    class SharedMore(SharedPairs):
      b = 2

    self.assertIsNot(SharedMore.__dict__['asTuple'],
                     SharedPairs.__dict__['asTuple'])
    self.assertEqual(SharedMore().asTuple(), 'none')

    class SharedLateC(BaseObject):
      pass

    for cls in (SharedPairs, SharedMore):
      with self.subTest(cls=cls.__name__):
        self.assertEqual(cls().asTuple(SharedLateC()), 'late')

  def test_namespace_handing_out_its_own(self) -> None:
    class CopySpace(BaseSpace):
      def collectOverloads(self, name: str) -> list:
        gathered = BaseSpace.collectOverloads(self, name)
        return [(sig(), func, n) for sig, func, n in gathered]

    class CopyMeta(BaseMeta):
      @classmethod
      def __prepare__(mcls, name_: str, bases_: tuple, **kw) -> CopySpace:
        return CopySpace(mcls, name_, bases_, **kw)

    class SharedCopied(BaseObject, metaclass=CopyMeta):
      @overload(CopyMeta.WAIT['SharedLateD'])
      def take(self, late: Any) -> str:
        return 'late'

      @overload(int)
      def take(self, n: int) -> str:
        return 'int'

    class SharedLateD(BaseObject, metaclass=CopyMeta):
      pass

    self.assertEqual(SharedCopied().take(SharedLateD()), 'late')
    self.assertEqual(SharedCopied().take(1), 'int')

  def test_namespace_giving_copies(self) -> None:
    class GiveSpace(BaseSpace):
      def getVariadics(self) -> dict:
        given = BaseSpace.getVariadics(self)
        return {name: [(sig(), func) for sig, func in pairs]
                for name, pairs in given.items()}

    class GiveMeta(BaseMeta):
      @classmethod
      def __prepare__(mcls, name_: str, bases_: tuple, **kw) -> GiveSpace:
        return GiveSpace(mcls, name_, bases_, **kw)

    class SharedGiven(BaseObject, metaclass=GiveMeta):
      @overload(GiveMeta.WAIT['SharedLateG'], ARGS[int])
      def take(self, late: Any, *args) -> str:
        return 'late'

    class SharedLateG(BaseObject, metaclass=GiveMeta):
      pass

    self.assertEqual(SharedGiven().take(SharedLateG(), 1), 'late')

  def test_namespace_with_fallbacks_of_its_own(self) -> None:
    def refused(self: Any, *args) -> str:
      return 'of the project'

    class BackSpace(BaseSpace):
      def collectFallback(self, name: str) -> Any:
        return refused

    class BackMeta(BaseMeta):
      @classmethod
      def __prepare__(mcls, name_: str, bases_: tuple, **kw) -> BackSpace:
        return BackSpace(mcls, name_, bases_, **kw)

    class SharedBack(BaseObject, metaclass=BackMeta):
      @overload(BackMeta.WAIT['SharedLateH'])
      def take(self, late: Any) -> str:
        return 'late'

    self.assertTrue(SharedBack.__dict__['take'].__shares_signatures__)

    class SharedLateH(BaseObject, metaclass=BackMeta):
      pass

    self.assertEqual(SharedBack().take(SharedLateH()), 'late')
    self.assertEqual(SharedBack().take(1), 'of the project')

  def test_both_dispatchers_of_a_name(self) -> None:
    class SharedKinds(BaseObject):
      @overload(BaseMeta.WAIT['SharedLateE'])
      def take(self, late: Any) -> str:
        return 'bound'

      @overload(BaseMeta.WAIT['SharedLateE'])
      @staticmethod
      def take(late: Any) -> str:
        return 'static'

    kinds = SharedKinds()
    for take in (kinds.take, SharedKinds.take):
      with self.assertRaises(DispatchException) as context:
        take(1)
      self.assertEqual(context.exception.posArgs, (1,))
      self.assertEqual(context.exception.keyArgs, {})
      self.assertIn('take', str(context.exception))
    self.assertIsNotNone(context.exception.dispatch)

    class SharedLateE(BaseObject):
      pass

    late = SharedLateE()
    self.assertEqual((kinds.take(late), SharedKinds.take(late)),
                     ('bound', 'static'))

  def test_both_dispatchers_with_one_by_hand(self) -> None:
    waits = BaseMeta.WAIT['SharedLateI']

    class SharedMixed(BaseObject):
      @overload(waits)
      def take(self, late: Any) -> str:
        return 'bound'

      @overload(waits)
      @staticmethod
      def take(late: Any) -> str:
        return 'static'

    held = SharedMixed.__dict__['take']
    held.addSigFunc(TypeSig(waits, int), lambda self, *args: 'by hand')

    class SharedLateI(BaseObject):
      pass

    late = SharedLateI()
    self.assertEqual(SharedMixed().take(late), 'bound')
    self.assertEqual(SharedMixed().take(late, 1), 'by hand')
    self.assertEqual(SharedMixed.take(late), 'static')

  def test_class_refused_and_made_again(self) -> None:
    class SharedAgain(BaseObject):
      @overload(BaseMeta.WAIT['SharedLateF'])
      def take(self, late: Any) -> str:
        return 'late'

      @overload.fallback
      def take(self, *args) -> str:
        return 'fallback'

    kept = []
    with self.assertRaises(ValueError) as context:
      class SharedLateF(BaseObject):
        @classmethod
        def __class_init__(cls, *args, **kwargs) -> None:
          kept.append(cls())
          kept.append(SharedAgain().take(kept[0]))
          raise ValueError('refused')
    self.assertEqual(str(context.exception), 'refused')
    self.assertEqual(kept[1], 'late')
    self.assertEqual(SharedAgain().take(kept[0]), 'fallback')

    class SharedLateF(BaseObject):
      pass

    self.assertEqual(SharedAgain().take(SharedLateF()), 'late')
    self.assertEqual(SharedAgain().take(kept[0]), 'fallback')
