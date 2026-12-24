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
  'WAIT['Node']' and 'WAIT['graph.Node']' are two placeholders, and only
  the class made in the end tells that they name one class. Two functions
  of one body declared at the two are then two functions at one signature,
  which no body may declare, so the class is refused with
  'DuplicateSignature' as it is made, and nothing takes its place. Two
  declarations that no call reaches together, one function declared at
  both, and a subclass declaring anew what its base declares are no such
  thing.
  """

  def assertTwins(self, name: str, *decorators) -> None:
    """Making 'shapes.<name>' is refused for a body declaring 'first' and
    'second' under the two decorators."""
    class Holder(BaseObject):
      take = decorators[0](first)
      take = decorators[1](second)

    with self.assertRaises(DuplicateSignature) as context:
      make(name, 'shapes')
    names = [getattr(func, '__name__') for func in
             (context.exception.existing, context.exception.duplicate)]
    self.assertEqual(sorted(names), ['first', 'second'])
    self.assertIn(name, str(context.exception.sig))
    self.assertIn(name, str(context.exception))
    self.assertIn(name, BaseMeta.getWaiting())
    self.assertIn('shapes.%s' % name, BaseMeta.getWaiting())
    other = make(name, 'graph')
    self.assertIs(BaseMeta.WAIT[name], other)
    self.assertIn('shapes.%s' % name, BaseMeta.getWaiting())
    self.assertEqual(Holder.getWaitingAt('take'), ('shapes.%s' % name,))

  def test_concrete(self) -> None:
    short = BaseMeta.WAIT['SpellA']
    long = BaseMeta.WAIT['shapes.SpellA']
    self.assertTwins('SpellA', overload(short), overload(long))

  def test_variadic(self) -> None:
    short = BaseMeta.WAIT['SpellB']
    long = BaseMeta.WAIT['shapes.SpellB']
    self.assertTwins(
        'SpellB', overload(int, ARGS[short]), overload(int, ARGS[long]),
    )

  def test_flexible(self) -> None:
    short = BaseMeta.WAIT['SpellC']
    long = BaseMeta.WAIT['shapes.SpellC']
    self.assertTwins(
        'SpellC',
        overload.flex(short, int, str, float),
        overload.flex(float, long, int, str),
    )

  def test_flexible_beside_concrete(self) -> None:
    short = BaseMeta.WAIT['SpellD']
    long = BaseMeta.WAIT['shapes.SpellD']
    self.assertTwins(
        'SpellD',
        overload.flex(short, int, str, float),
        overload(float, long, int, str),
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
        take = overload(BaseMeta.WAIT['SpellF'])(first)
        take = overload(BaseMeta.WAIT['shapes.SpellF'])(second)
        Made = make('SpellF', 'shapes')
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
      take = overload(BaseMeta.WAIT['SpellH'])(first)
      take = staticmethod(
          overload(BaseMeta.WAIT['shapes.SpellH'])(second))

    item = make('SpellH', 'shapes')()
    self.assertEqual(Holder().take(item), 'first')
    self.assertEqual(Holder.take(item), 'second')

  def test_one_function(self) -> None:
    class Holder(BaseObject):
      take = overload(BaseMeta.WAIT['SpellI'])(
          overload(BaseMeta.WAIT['shapes.SpellI'])(first))

    class Below(Holder):
      pass

    item = make('SpellI', 'shapes')()
    self.assertEqual(Holder().take(item), 'first')
    self.assertEqual(Below().take(item), 'first')

  def test_a_body_that_is_gone(self) -> None:
    def declare() -> None:
      class Holder(BaseObject):
        take = overload(BaseMeta.WAIT['SpellL'])(first)
        take = overload(BaseMeta.WAIT['shapes.SpellL'])(second)

    declare()

    class Filler(BaseObject):
      """Takes the hooks off the namespace of 'Holder', which they keep."""

    gc.collect()
    made = make('SpellL', 'shapes')
    self.assertIs(BaseMeta.WAIT['SpellL'], made)
    self.assertIs(BaseMeta.WAIT['shapes.SpellL'], made)

  def test_the_nearer_class(self) -> None:
    class Base(BaseObject):
      take = overload(BaseMeta.WAIT['shapes.SpellJ'])(first)

    class Near(Base):
      take = overload(BaseMeta.WAIT['SpellJ'])(second)

    made = make('SpellJ', 'shapes')

    class Kid(made):
      pass

    for item in (made(), Kid()):
      with self.subTest(item=type(item).__name__):
        self.assertEqual(Base().take(item), 'first')
        self.assertEqual(Near().take(item), 'second')

  def test_other_signatures(self) -> None:
    class Holder(BaseObject):
      take = overload(BaseMeta.WAIT['SpellK'])(first)
      take = overload(int)(second)
      give = overload(BaseMeta.WAIT['shapes.SpellK'])(second)

    item = make('SpellK', 'shapes')()
    self.assertEqual(Holder().take(item), 'first')
    self.assertEqual(Holder().take(1), 'second')
    self.assertEqual(Holder().give(item), 'second')
