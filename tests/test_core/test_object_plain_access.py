"""
TestObjectPlainAccess tests the accesses through an 'Object' that has no
hook to run.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from typing import Any

from worktoy.core import Object
from worktoy.core.control_flow import SkipSet
from worktoy.waitaminute.desc import RecursiveRead
from . import CoreTest


class Kept(Object):
  """Keeps one value on the instance and notes the phases that run."""

  def __init__(self) -> None:
    Object.__init__(self)
    object.__setattr__(self, 'ran', [])

  def __instance_get__(self, instance: Any, owner: type, **kwargs) -> Any:
    self.ran.append(('fetch', self.instance is instance, self.owner))
    return instance.__dict__.get('kept', 0)

  def __instance_set__(self, instance: Any, value: Any, **kwargs) -> Any:
    self.ran.append(('store', self.instance is instance, self.owner))
    instance.__dict__['kept'] = value

  def _runReadHook(self, phase: str, *args) -> None:
    self.ran.append(phase)
    Object._runReadHook(self, phase, *args)


class TestObjectPlainAccess(CoreTest):
  """
  Most descriptors have no hook around their reads and writes, and such an
  access must not pay for the hook phases. The frame of the access stays,
  since the code of the descriptor may ask for 'self.instance'. Where a
  subclass writes one of the two hooks of a read, both phases run, so a
  hook reading its own attribute is refused before anything is fetched
  anew.
  """

  def test_read_without_a_hook(self) -> None:
    class Owner:
      x = Kept()

    owner = Owner()
    self.assertEqual(owner.x, 0)
    self.assertEqual(Owner.x.ran, [('fetch', True, Owner)])
    self.assertEqual(Owner.x.__call_chain__, [])
    self.assertEqual(Owner.x.__get_lock__, [])

  def test_read_with_either_hook(self) -> None:
    class Before(Kept):
      def hookPreGet(self, instance: Any, **kwargs) -> None:
        self.ran.append('before')

    class After(Kept):
      def hookOnGet(self, instance: Any, value: Any, **kwargs) -> None:
        self.ran.append('after')

    class Owner:
      x = Before()
      y = After()

    owner = Owner()
    fetched = ('fetch', True, Owner)
    self.assertEqual((owner.x, owner.y), (0, 0))
    self.assertEqual(Owner.x.ran, ['preGet', 'before', fetched, 'onGet'])
    self.assertEqual(Owner.y.ran, ['preGet', fetched, 'onGet', 'after'])

  def test_hook_reading_its_own_attribute(self) -> None:
    class Curious(Kept):
      def hookOnGet(self, instance: Any, value: Any, **kwargs) -> None:
        self.__get__(instance, type(instance))

    class Owner:
      x = Curious()

    owner = Owner()
    with self.assertRaises(RecursiveRead) as context:
      _ = owner.x
    self.assertIs(context.exception.instance, owner)
    self.assertIn('onGet', str(context.exception))
    fetched = [step for step in Owner.x.ran if step[0] == 'fetch']
    self.assertEqual(len(fetched), 1)

  def test_write_without_a_hook(self) -> None:
    class Owner:
      x = Kept()

    owner = Owner()
    owner.x = 5
    self.assertEqual(Owner.x.ran, [('store', True, Owner)])
    self.assertEqual(Owner.x.__call_chain__, [])
    self.assertEqual(owner.x, 5)
    self.assertIs(Owner.x._watchesWrites(), False)
    self.assertIs(Owner.x._watchesReads(), False)

  def test_write_with_either_hook(self) -> None:
    class Before(Kept):
      def hookPreSet(self, instance: Any, value: Any, **kwargs) -> None:
        self.ran.append(('before', value))
        if value == 7:
          raise SkipSet

    class After(Kept):
      def hookOnSet(self, instance: Any, value: Any, **kwargs) -> None:
        self.ran.append(('after', value))

    class Owner:
      x = Before()
      y = After()

    owner = Owner()
    owner.x = 7
    self.assertEqual(Owner.x.ran, [('before', 7)])
    owner.x = 8
    stored = ('store', True, Owner)
    self.assertEqual(Owner.x.ran, [('before', 7), ('before', 8), stored])
    owner.y = 9
    self.assertEqual(Owner.y.ran, [stored, ('after', 9)])
