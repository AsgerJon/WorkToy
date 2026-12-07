"""
TestLateClassDotted tests a dotted name in 'WAIT' of 'BaseMeta', which
names a class by its name and the end of its module.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from worktoy.dispatch import overload
from worktoy.mcls import BaseMeta, BaseObject
from worktoy.waitaminute.dispatch import DispatchException
from worktoy.waitaminute.meta import DuplicateLateClass
from . import MclsTest


def make(name: str, module: str) -> type:
  """A class of 'BaseMeta' named 'name', made as in the file 'module'."""
  return BaseMeta(name, (BaseObject,), {'__module__': module})


class TestLateClassDotted(MclsTest):
  """
  A class is known by its module and the name it goes by. A name in
  'WAIT' matches a class when it is that name, or ends with it after a
  dot and what comes before is the end of the module, so
  'WAIT['graph.Node']' names the 'Node' of 'graph' alone, and two
  packages may each have a class of one name. Only a
  'WAIT' that matches two classes, as 'WAIT['Node']' then does, and a
  second class matching a waited name, are refused with
  'DuplicateLateClass'. The guard reads the module as the body binds
  '__qualname__', which Python does right after '__module__', so the
  refusal still comes before any line of the body runs.
  """

  def test_two_packages(self) -> None:
    shapes = BaseMeta.WAIT['shapes.DotA']
    graph = BaseMeta.WAIT['graph.DotA']
    self.assertIsNot(shapes, graph)
    inShapes = make('DotA', 'shapes')
    inGraph = make('DotA', 'graph')
    self.assertIs(BaseMeta.WAIT['shapes.DotA'], inShapes)
    self.assertIs(BaseMeta.WAIT['graph.DotA'], inGraph)
    with self.assertRaises(DuplicateLateClass) as context:
      _ = BaseMeta.WAIT['DotA']
    self.assertEqual(context.exception.lateName, 'DotA')
    self.assertEqual(context.exception.classes, (inShapes, inGraph))

  def test_a_second_class_in_one_package(self) -> None:
    _ = BaseMeta.WAIT['shapes.DotB']
    first = make('DotB', 'shapes')
    other = make('DotB', 'graph')
    self.assertIs(BaseMeta.WAIT['shapes.DotB'], first)
    self.assertIsNot(other, first)
    with self.assertRaises(DuplicateLateClass) as context:
      make('DotB', 'shapes')
    self.assertEqual(context.exception.lateName, 'shapes.DotB')
    self.assertEqual(context.exception.classes, (first,))

  def test_a_deeper_package(self) -> None:
    _ = BaseMeta.WAIT['graph.DotC']
    made = make('DotC', 'pkg.graph')
    self.assertIs(BaseMeta.WAIT['graph.DotC'], made)
    self.assertIs(BaseMeta.WAIT['pkg.graph.DotC'], made)
    self.assertIs(BaseMeta.WAIT['DotC'], made)

  def test_only_at_a_dot(self) -> None:
    placeholder = BaseMeta.WAIT['apes.DotD']
    inShapes = make('DotD', 'shapes')
    self.assertIs(BaseMeta.WAIT['apes.DotD'], placeholder)
    self.assertIn('apes.DotD', BaseMeta.getWaiting())
    self.assertIs(BaseMeta.WAIT['shapes.DotD'], inShapes)

  def test_settled_by_its_package(self) -> None:
    late = BaseMeta.WAIT['graph.DotE']

    class Waiter(BaseObject):
      @overload(late)
      def take(self, item: object) -> str:
        return 'taken'

    inShapes = make('DotE', 'shapes')
    with self.assertRaises(DispatchException):
      Waiter().take(inShapes())
    inGraph = make('DotE', 'graph')
    self.assertEqual(Waiter().take(inGraph()), 'taken')
    self.assertIn(inGraph, BaseMeta.getLates())
    self.assertNotIn(inShapes, BaseMeta.getLates())

  def test_two_waits_ending_alike(self) -> None:
    pairs = (('shapes', 'graph', 'DotG'), ('graph', 'shapes', 'DotH'))
    for first, second, name in pairs:
      with self.subTest(order=(first, second)):
        early = BaseMeta.WAIT['%s.%s' % (first, name)]
        later = BaseMeta.WAIT['%s.%s' % (second, name)]
        self.assertIsNot(early, later)
        madeFirst = make(name, first)
        madeSecond = make(name, second)
        self.assertIs(BaseMeta.WAIT['%s.%s' % (first, name)], madeFirst)
        self.assertIs(BaseMeta.WAIT['%s.%s' % (second, name)], madeSecond)
        for module in (first, second):
          with self.assertRaises(DuplicateLateClass) as context:
            make(name, module)
          self.assertEqual(context.exception.lateName,
                           '%s.%s' % (module, name))

  def test_one_name_written_twice(self) -> None:
    written = BaseMeta.WAIT['graph.DotI']
    built = '.'.join(('graph', 'DotI'))
    self.assertIs(BaseMeta.WAIT[built], written)

  def test_only_the_module_binding(self) -> None:
    _ = BaseMeta.WAIT['shapes.DotJ']
    inShapes = make('DotJ', 'shapes')

    class DotJ(BaseObject):
      ZZ = 'shapes'
      zz = 'shapes'

    self.assertIsNot(DotJ, inShapes)
    self.assertEqual((DotJ.ZZ, DotJ.zz), ('shapes', 'shapes'))

  def test_before_the_body(self) -> None:
    module = type(self).__module__
    _ = BaseMeta.WAIT['%s.DotF' % module.rpartition('.')[2]]

    class DotF(BaseObject):
      pass

    first = DotF
    other = make('DotF', 'elsewhere')
    ran = []
    with self.assertRaises(DuplicateLateClass) as context:
      class DotF(BaseObject):
        ran.append(True)  # pragma: no cover, no mutate
    self.assertEqual(ran, [])
    self.assertEqual(context.exception.classes, (first,))
    self.assertIsNot(other, first)
