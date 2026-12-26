"""
TestLateClassSpellings tests a class body that names one late class in
two ways.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

import gc

from worktoy.core.sentinels import ARGS, THIS
from worktoy.dispatch import overload
from worktoy.mcls import BaseMeta, BaseObject
from worktoy.waitaminute.dispatch import DuplicateSignature
from . import MclsTest


def first(*args) -> str:
  return 'first'


def second(*args) -> str:
  return 'second'


def make(name: str, module: str) -> type:
  """A class of 'BaseMeta' named 'name', made as in the file 'module'."""
  return BaseMeta(name, (BaseObject,), {'__module__': module})


class TestLateClassSpellings(MclsTest):
  """
  'WAIT['graph.Node']' and 'WAIT['_node.Node']' are two placeholders, and
  only the class made in the end, in the file 'graph/_node.py', tells that
  they name one class: neither name is the end of the other, or the class
  body would be refused at once. Two functions
  of one body declared at the two are then two functions at one signature,
  which no body may declare, so the class is refused with
  'DuplicateSignature' as it is made, and nothing takes its place. Two
  declarations that no call reaches together, one function declared at
  both, and a subclass declaring anew what its base declares are no such
  thing.
  """

  def assertTwins(self, name: str, *decorators) -> None:
    """Making 'name' in the file 'shapes/_late.py' is refused for a body
    declaring 'first' and 'second' under the two decorators."""
    class Holder(BaseObject):
      take = decorators[0](first)
      take = decorators[1](second)

    with self.assertRaises(DuplicateSignature) as context:
      make(name, 'shapes._late')
    names = [getattr(func, '__name__') for func in
             (context.exception.existing, context.exception.duplicate)]
    self.assertEqual(sorted(names), ['first', 'second'])
    self.assertIn(name, str(context.exception.sig))
    self.assertIn(name, str(context.exception))
    outer, inner = 'shapes.%s' % name, '_late.%s' % name
    self.assertIn(outer, BaseMeta.getWaiting())
    self.assertIn(inner, BaseMeta.getWaiting())
    other = make(name, 'graph.shapes')
    self.assertIs(BaseMeta.WAIT[outer], other)
    self.assertIn(inner, BaseMeta.getWaiting())
    self.assertEqual(Holder.getWaitingAt('take'), (inner,))

  def test_concrete(self) -> None:
    outer = BaseMeta.WAIT['shapes.SpellA']
    inner = BaseMeta.WAIT['_late.SpellA']
    self.assertTwins('SpellA', overload(outer), overload(inner))

  def test_variadic(self) -> None:
    outer = BaseMeta.WAIT['shapes.SpellB']
    inner = BaseMeta.WAIT['_late.SpellB']
    self.assertTwins(
        'SpellB', overload(int, ARGS[outer]), overload(int, ARGS[inner]),
    )

  def test_flexible(self) -> None:
    outer = BaseMeta.WAIT['shapes.SpellC']
    inner = BaseMeta.WAIT['_late.SpellC']
    self.assertTwins(
        'SpellC',
        overload.flex(outer, int, str, float),
        overload.flex(float, inner, int, str),
    )

  def test_flexible_beside_concrete(self) -> None:
    outer = BaseMeta.WAIT['shapes.SpellD']
    inner = BaseMeta.WAIT['_late.SpellD']
    self.assertTwins(
        'SpellD',
        overload.flex(outer, int, str, float),
        overload(float, inner, int, str),
    )

  def test_this_beside_its_own_name(self) -> None:
    late = BaseMeta.WAIT['SpellE']
    with self.assertRaises(DuplicateSignature) as context:
      class SpellE(BaseObject):
        take = overload(THIS)(first)
        take = overload(late)(second)
    self.assertIs(context.exception.existing, first)
    self.assertIs(context.exception.duplicate, second)
    self.assertEqual(str(context.exception.sig), '<TypeSig: [SpellE]>')
    self.assertIn('SpellE', str(context.exception))
    self.assertIs(BaseMeta.WAIT['SpellE'], late)

    class SpellE(BaseObject):
      take = overload(late)(second)

    self.assertEqual(SpellE().take(SpellE()), 'second')

  def test_made_during_the_body(self) -> None:
    with self.assertRaises(DuplicateSignature) as context:
      class Holder(BaseObject):
        take = overload(BaseMeta.WAIT['shapes.SpellF'])(first)
        take = overload(BaseMeta.WAIT['_late.SpellF'])(second)
        Made = make('SpellF', 'shapes._late')
    self.assertIs(context.exception.existing, first)
    self.assertIs(context.exception.duplicate, second)
    self.assertEqual(str(context.exception.sig), '<TypeSig: [SpellF]>')
    self.assertIn('SpellF', str(context.exception))

  def test_read_before_written_after(self) -> None:
    late = BaseMeta.WAIT['SpellM']
    made = make('SpellM', 'shapes')
    ran = []
    with self.assertRaises(DuplicateSignature) as context:
      class Holder(BaseObject):
        take = overload(made)(first)
        ran.append('first')
        take = overload(late)(second)
        ran.append('second')  # pragma: no cover, no mutate
    self.assertEqual(ran, ['first'])
    self.assertIs(context.exception.existing, first)
    self.assertIs(context.exception.duplicate, second)
    self.assertEqual(str(context.exception.sig), '<TypeSig: [SpellM]>')
    self.assertIn('SpellM', str(context.exception))

  def test_two_metaclasses(self) -> None:
    class SpellMeta(BaseMeta):
      pass

    class Holder(BaseObject):
      take = overload(BaseMeta.WAIT['SpellG'])(first)
      take = overload(SpellMeta.WAIT['SpellG'])(second)

    with self.assertRaises(DuplicateSignature) as context:
      class SpellG(BaseObject, metaclass=SpellMeta):
        pass
    self.assertIs(context.exception.existing, first)
    self.assertIs(context.exception.duplicate, second)
    self.assertEqual(str(context.exception.sig), '<TypeSig: [SpellG]>')
    self.assertIn('SpellG', str(context.exception))
    self.assertEqual(Holder.getWaitingAt('take'), ('SpellG',))

  def test_bound_and_static(self) -> None:
    class Holder(BaseObject):
      take = overload(BaseMeta.WAIT['shapes.SpellH'])(first)
      take = staticmethod(
          overload(BaseMeta.WAIT['_late.SpellH'])(second))

    item = make('SpellH', 'shapes._late')()
    self.assertEqual(Holder().take(item), 'first')
    self.assertEqual(Holder.take(item), 'second')

  def test_one_function(self) -> None:
    class Holder(BaseObject):
      take = overload(BaseMeta.WAIT['shapes.SpellI'])(
          overload(BaseMeta.WAIT['_late.SpellI'])(first))

    class Below(Holder):
      pass

    item = make('SpellI', 'shapes._late')()
    self.assertEqual(Holder().take(item), 'first')
    self.assertEqual(Below().take(item), 'first')

  def test_a_body_that_is_gone(self) -> None:
    def declare() -> None:
      class Holder(BaseObject):
        take = overload(BaseMeta.WAIT['shapes.SpellL'])(first)
        take = overload(BaseMeta.WAIT['_late.SpellL'])(second)

    declare()

    class Filler(BaseObject):
      """Takes the hooks off the namespace of 'Holder', which they keep."""

    gc.collect()
    made = make('SpellL', 'shapes._late')
    self.assertIs(BaseMeta.WAIT['shapes.SpellL'], made)
    self.assertIs(BaseMeta.WAIT['_late.SpellL'], made)

  def test_the_nearer_class(self) -> None:
    class Base(BaseObject):
      take = overload(BaseMeta.WAIT['_late.SpellJ'])(first)

    class Near(Base):
      take = overload(BaseMeta.WAIT['shapes.SpellJ'])(second)

    made = make('SpellJ', 'shapes._late')

    class Kid(made):
      pass

    for item in (made(), Kid()):
      with self.subTest(item=type(item).__name__):
        self.assertEqual(Base().take(item), 'first')
        self.assertEqual(Near().take(item), 'second')

  def test_other_signatures(self) -> None:
    class Holder(BaseObject):
      take = overload(BaseMeta.WAIT['shapes.SpellK'])(first)
      take = overload(int)(second)
      give = overload(BaseMeta.WAIT['_late.SpellK'])(second)

    item = make('SpellK', 'shapes._late')()
    self.assertEqual(Holder().take(item), 'first')
    self.assertEqual(Holder().take(1), 'second')
    self.assertEqual(Holder().give(item), 'second')
