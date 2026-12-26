"""
PromiseLateClasses promises 'WAIT' of 'BaseMeta' from 'worktoy.mcls',
through which a signature names a class made later.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from unittest import TestCase

from worktoy.core.sentinels import ARGS
from worktoy.dispatch import abstract, overload
from worktoy.mcls import ABCObject, BaseMeta, BaseObject


class PromiseLateClasses(TestCase):
  """
  From 1.3.0, 'BaseMeta.WAIT['Name']' stands in a signature of '@overload'
  for a class of that name made later by 'BaseMeta' or a metaclass based on
  it, in 'overload.flex' and in 'ARGS' as well. Until the class is made the
  signature takes no call; as it is made, it takes its place there, in the
  class that waited and in every class based on it. Once the class is made,
  'WAIT['Name']' gives the class itself. A class statement that fails gives
  the name back, and what waited goes on waiting. An abstract overload at
  such a signature is held to as any other.

  A class is known by its module and the name it goes by, and 'WAIT' takes
  before the name what an import takes: 'WAIT['graph.Node']' names the
  class 'from graph import Node' gives, where 'graph' is a file or a
  package with the class in a file of its own, and may lie in a package
  itself. A class of that name from anywhere else is no concern of it. A
  metaclass of a project has a 'WAIT' of its own, which names the classes
  of that metaclass and of those based on it, and says with the
  classmethod 'getLateName(mcls, name, module, qualname, **kwargs)',
  called by position, which name a class goes by. 'getWaiting' gives the
  names waited for whose class is not made, 'getLates' the classes that
  were waited for and came, and 'SomeClass.getWaitingAt(name)' the names
  one overloaded name of a class still waits for. Source: the docstrings
  of 'WaitDesc' and 'BaseMeta', and section 8 of the mcls part of
  'design/manual.md'.
  """

  def test_class_made_later(self) -> None:
    class LatePart(BaseObject):
      @overload(BaseMeta.WAIT['LateWhole'])
      def joinTo(self, whole: object) -> str:
        return 'joined'

    class LateSmallPart(LatePart):
      pass

    class LateWhole(LatePart):
      pass

    class LateBigWhole(LateWhole):
      pass

    for part in (LatePart(), LateSmallPart()):
      for whole in (LateWhole(), LateBigWhole()):
        self.assertEqual(part.joinTo(whole), 'joined')
    self.assertIs(BaseMeta.WAIT['LateWhole'], LateWhole)

  def test_in_any_order_and_in_a_tail(self) -> None:
    class LateList(BaseObject):
      @overload.flex(BaseMeta.WAIT['LateEntry'], int)
      def put(self, entry: object, index: int) -> int:
        return index

      @overload(str, ARGS[BaseMeta.WAIT['LateEntry']])
      def fill(self, title: str, *entries: object) -> int:
        return len(entries)

    class LateEntry(BaseObject):
      pass

    entry = LateEntry()
    self.assertEqual(LateList().put(entry, 3), 3)
    self.assertEqual(LateList().put(3, entry), 3)
    self.assertEqual(LateList().fill('title', entry, entry), 2)

  def test_failed_statement_gives_the_name_back(self) -> None:
    class LateGate(BaseObject):
      @overload(BaseMeta.WAIT['LateGuest'])
      def admit(self, guest: object) -> str:
        return 'admitted'

      @classmethod
      def __subclasshook__(cls, sub: type) -> object:
        if 'ticket' not in vars(sub):
          raise TypeError('no ticket')
        return NotImplemented

    with self.assertRaises(TypeError):
      class LateGuest(LateGate):
        pass
    self.assertEqual(LateGate.getWaitingAt('admit'), ('LateGuest',))

    class LateGuest(LateGate):
      ticket = 1

    self.assertEqual(LateGate().admit(LateGuest()), 'admitted')

  def test_abstract_overload(self) -> None:
    class LateModel(ABCObject):
      @overload(BaseMeta.WAIT['LateIndex'])
      @abstract
      def data(self, index: object) -> str: ...

    class LateIndex(BaseObject):
      pass

    class LateTable(LateModel):
      @overload(LateIndex)
      def data(self, index: object) -> str:
        return 'cell'

    with self.assertRaises(Exception):
      LateModel()
    self.assertEqual(LateTable().data(LateIndex()), 'cell')

  def test_two_classes_of_one_name(self) -> None:
    class LateReader(BaseObject):
      @overload(BaseMeta.WAIT['graph.LateNode'])
      def read(self, node: object) -> str:
        return 'graph'

      @overload(BaseMeta.WAIT['trees.LateNode'])
      def read(self, node: object) -> str:
        return 'trees'

    for module in ('trees', 'package.graph'):
      LateNode = BaseMeta('LateNode', (BaseObject,), {'__module__': module})
      self.assertEqual(LateReader().read(LateNode()), module.split('.')[-1])

  def test_class_in_a_file_of_a_package(self) -> None:
    class LateHouse(BaseObject):
      @overload(BaseMeta.WAIT['cars.LateCar'])
      def park(self, car: object) -> str:
        return 'parked'

      @overload.fallback
      def park(self, *args: object) -> str:
        return 'turned away'

    #  'cars/__init__.py' holds 'from ._late_car import LateCar'.
    answers = []
    for module in ('toys._late_car', 'garage.cars._late_car'):
      LateCar = BaseMeta('LateCar', (BaseObject,), {'__module__': module})
      answers.append(LateHouse().park(LateCar()))
    self.assertEqual(answers, ['turned away', 'parked'])
    for name in ('cars.LateCar', 'garage.cars.LateCar',
                 'cars._late_car.LateCar'):
      self.assertIs(BaseMeta.WAIT[name], LateCar)

  def test_name_a_metaclass_gives(self) -> None:
    class QtMeta(BaseMeta):
      @classmethod
      def getLateName(mcls, name, module, qualname, **kwargs) -> str:
        return 'Qt.%s' % name

    class QtObject(BaseObject, metaclass=QtMeta):
      @overload(QtMeta.WAIT['Qt.LateTimer'])
      def start(self, timer: object) -> str:
        return 'started'

    class LateTimer(QtObject):
      pass

    self.assertEqual(QtObject().start(LateTimer()), 'started')
    self.assertIs(QtMeta.WAIT['Qt.LateTimer'], LateTimer)

  def test_what_is_waited_for(self) -> None:
    class LateCaller(BaseObject):
      @overload(BaseMeta.WAIT['LateCallee'])
      def call(self, callee: object) -> str:
        return 'called'

    self.assertIn('LateCallee', BaseMeta.getWaiting())
    self.assertEqual(LateCaller.getWaitingAt('call'), ('LateCallee',))

    class LateCallee(BaseObject):
      pass

    self.assertNotIn('LateCallee', BaseMeta.getWaiting())
    self.assertIn(LateCallee, BaseMeta.getLates())
    self.assertEqual(LateCaller.getWaitingAt('call'), ())
    self.assertEqual(LateCaller().call(LateCallee()), 'called')
