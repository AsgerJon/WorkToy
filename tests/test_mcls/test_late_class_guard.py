"""
TestLateClassGuard tests 'LateClassGuard' of 'worktoy.mcls.space_hooks',
which refuses a second class at a name some 'WAIT' names.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

import threading

from worktoy.mcls import AbstractMetaclass, BaseMeta, BaseObject
from worktoy.mcls import ABCObject, BaseSpace
from worktoy.mcls.space_hooks import LateClassGuard, LateClassHook
from worktoy.waitaminute.meta import DuplicateLateClass
from . import MclsTest


class TestLateClassGuard(MclsTest):
  """
  A name some 'WAIT' names belongs to one class of the family of the
  metaclass the 'WAIT' was read through. A second class statement at the
  name is refused with 'DuplicateLateClass' before its body runs, by
  'LateClassGuard' at the binding of '__qualname__', whatever
  '__prepare__' the metaclass writes; a 'WAIT' for a name two classes
  have already is refused at the subscript. A name no 'WAIT' names is
  free, and so is the name of a class whose statement failed. Two class
  statements at one name running at once in two threads give one class
  and one refusal.
  """

  def test_the_hooks(self) -> None:
    hooks = BaseSpace.classGetHooks()
    guards = [h for h in hooks if isinstance(h, LateClassGuard)]
    lates = [h for h in hooks if isinstance(h, LateClassHook)]
    self.assertEqual(len(guards), 1)
    self.assertEqual(len(lates), 1)

  def test_a_second_class(self) -> None:
    _ = BaseMeta.WAIT['GuardLateA']

    class GuardLateA(BaseObject):
      pass

    first = GuardLateA
    ran = []
    with self.assertRaises(DuplicateLateClass) as context:
      class GuardLateA(BaseObject):
        ran.append(True)  # pragma: no cover, no mutate
    self.assertEqual(ran, [])
    self.assertIsInstance(context.exception, TypeError)
    self.assertEqual(context.exception.lateName, 'GuardLateA')
    self.assertIs(context.exception.scope, BaseMeta)
    self.assertEqual(context.exception.classes, (first,))
    self.assertIn("'GuardLateA'", str(context.exception))
    place = "'%s.%s'" % (first.__module__, first.__qualname__)
    self.assertIn("the class %s has it already" % place,
                  str(context.exception))
    self.assertIn("'BaseMeta'", str(context.exception))
    self.assertIs(BaseMeta.WAIT['GuardLateA'], first)

  def test_waited_for_once_made(self) -> None:
    class GuardLateB(BaseObject):
      pass

    self.assertIs(BaseMeta.WAIT['GuardLateB'], GuardLateB)
    with self.assertRaises(DuplicateLateClass) as context:
      class GuardLateB(BaseObject):
        """Refused before this body runs."""
    self.assertEqual(context.exception.lateName, 'GuardLateB')

  def test_an_abstract_class(self) -> None:
    _ = BaseMeta.WAIT['GuardLateC']

    class GuardLateC(ABCObject):
      pass

    with self.assertRaises(DuplicateLateClass):
      class GuardLateC(ABCObject):
        """Refused before this body runs."""

  def test_a_free_name(self) -> None:
    class GuardFree(BaseObject):
      pass

    first = GuardFree

    class GuardFree(BaseObject):
      pass

    self.assertIsNot(GuardFree, first)

  def test_a_wait_for_two(self) -> None:
    class GuardTwo(BaseObject):
      pass

    first = GuardTwo

    class GuardTwo(BaseObject):
      pass

    with self.assertRaises(DuplicateLateClass) as context:
      _ = BaseMeta.WAIT['GuardTwo']
    self.assertEqual(context.exception.classes, (first, GuardTwo))
    self.assertIs(context.exception.scope, BaseMeta)
    places = ["'%s.%s'" % (cls.__module__, cls.__qualname__)
              for cls in (first, GuardTwo)]
    self.assertIn("each of the classes %s and %s has it" % (*places,),
                  str(context.exception))

  def test_the_family(self) -> None:
    class GuardSubMeta(BaseMeta):
      pass

    _ = GuardSubMeta.WAIT['GuardScope']

    class GuardScope(BaseObject):
      pass

    class GuardScope(BaseObject):
      pass

    class GuardScope(BaseObject, metaclass=GuardSubMeta):
      pass

    settled = GuardScope
    with self.assertRaises(DuplicateLateClass) as context:
      class GuardScope(BaseObject, metaclass=GuardSubMeta):
        """Refused before this body runs."""
    self.assertIs(context.exception.scope, GuardSubMeta)

    class GuardScope(BaseObject):
      """Outside the family, so free."""

    self.assertIs(GuardSubMeta.WAIT['GuardScope'], settled)

  def test_sibling_metaclasses(self) -> None:
    class GuardSubMetaA(BaseMeta):
      pass

    class GuardSubMetaB(BaseMeta):
      pass

    _ = GuardSubMetaA.WAIT['GuardSib']
    _ = GuardSubMetaB.WAIT['GuardSib']

    class GuardSib(BaseObject, metaclass=GuardSubMetaA):
      pass

    first = GuardSib

    class GuardSib(BaseObject, metaclass=GuardSubMetaB):
      pass

    self.assertIs(GuardSubMetaA.WAIT['GuardSib'], first)
    self.assertIs(GuardSubMetaB.WAIT['GuardSib'], GuardSib)
    self.assertNotIn('GuardSib', GuardSubMetaB.getWaiting())
    with self.assertRaises(DuplicateLateClass) as context:
      class GuardSib(BaseObject, metaclass=GuardSubMetaB):
        """Refused before this body runs."""
    self.assertIs(context.exception.scope, GuardSubMetaB)

  def test_a_namespace_made_by_hand(self) -> None:
    bare = BaseSpace(AbstractMetaclass, 'GuardHand', ())
    bare['__qualname__'] = 'GuardHand'
    self.assertTrue(dict.__contains__(bare, '__qualname__'))
    space = BaseSpace(AbstractMetaclass, 'GuardHand', ())
    space['__module__'] = 'elsewhere'
    space['__qualname__'] = 'GuardHand'
    self.assertEqual(space.getClassName(), 'GuardHand')
    self.assertEqual(space['__module__'], 'elsewhere')

  def test_a_failed_statement(self) -> None:
    _ = BaseMeta.WAIT['GuardFailed']
    with self.assertRaises(ZeroDivisionError):
      class GuardFailed(BaseObject):
        _ = 1 / 0

    class GuardFailed(BaseObject):
      pass

    self.assertIs(BaseMeta.WAIT['GuardFailed'], GuardFailed)

  def test_two_threads(self) -> None:
    _ = BaseMeta.WAIT['GuardRace']
    barrier = threading.Barrier(2)
    results = []

    def make() -> None:
      try:
        class GuardRace(BaseObject):
          barrier.wait(5)
      except DuplicateLateClass as exception:
        results.append(exception)
      else:
        results.append(GuardRace)

    threads = [threading.Thread(target=make) for _ in range(2)]
    for thread in threads:
      thread.start()
    for thread in threads:
      thread.join(10)
    made = [r for r in results if isinstance(r, type)]
    refused = [r for r in results if isinstance(r, DuplicateLateClass)]
    self.assertEqual((len(made), len(refused)), (1, 1))
    self.assertEqual(refused[0].classes, (made[0],))
    self.assertIs(BaseMeta.WAIT['GuardRace'], made[0])
