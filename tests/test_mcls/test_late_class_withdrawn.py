"""
TestLateClassWithdrawn tests a class statement at a waited name that
fails after the class itself was made.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

import gc

from worktoy.core.sentinels import ARGS
from worktoy.dispatch import overload
from worktoy.mcls import BaseMeta, BaseObject
from worktoy.waitaminute.dispatch import DispatchException
from . import MclsTest, Moody


def make(name: str, module: str = 'shapes', **kwargs) -> type:
  """A class based on 'Moody', made as in the file 'module'."""
  return BaseMeta(name, (Moody,), {'__module__': module}, **kwargs)


class TestLateClassWithdrawn(MclsTest):
  """
  '__class_init__' of a class and '__subclasshook__' of its bases run once
  the class is made, and by then it has taken the place of its
  placeholders. When one of them refuses the class, the statement fails
  and there is no such class: the name must be free for the next
  statement, and what waited for the class must wait again.
  """

  def test_waits_again(self) -> None:
    for fails, name in (('init', 'WithdrawnA'), ('hook', 'WithdrawnB')):
      with self.subTest(fails=fails):
        late = BaseMeta.WAIT[name]

        class Waiter(BaseObject):
          @overload(late)
          def take(self, item: object) -> str:
            return 'taken'

          @overload(str, ARGS[late])
          def many(self, text: str, *items: object) -> int:
            return len(items)

        class Below(Waiter):
          pass

        with self.assertRaises(ValueError) as context:
          make(name, fails=fails)
        self.assertIn('refused by', str(context.exception))
        dead = Moody.refused[-1]
        self.assertEqual(dead.__name__, name)
        self.assertNotIn(dead, BaseMeta.getLates())
        self.assertIn(name, BaseMeta.getWaiting())
        self.assertIs(BaseMeta.WAIT[name], late)
        for cls in (Waiter, Below):
          self.assertEqual(cls.getWaitingAt('take'), (name,))
          self.assertEqual(cls.getWaitingAt('many'), (name,))
          with self.assertRaises(DispatchException) as context:
            cls().take(dead())
          self.assertIs(type(context.exception.posArgs[0]), dead)
          self.assertEqual(context.exception.keyArgs, {})
          self.assertIs(context.exception.dispatch,
                        Waiter.__dict__['take'])
          self.assertIn("'Waiter.take'", str(context.exception))

        made = make(name)
        self.assertIs(BaseMeta.WAIT[name], made)
        self.assertNotIn(name, BaseMeta.getWaiting())
        for cls in (Waiter, Below):
          self.assertEqual(cls().take(made()), 'taken')
          self.assertEqual(cls().many('a', made(), made()), 2)

  def test_two_spellings_wait_apart(self) -> None:
    class SpellMeta(BaseMeta):
      """A family of its own within that of 'BaseMeta'."""

    class Holder(BaseObject):
      @overload(BaseMeta.WAIT['shapes.WithdrawnE'])
      def take(self, item: object) -> str:
        return 'take'

      @overload(str, ARGS[BaseMeta.WAIT['_late.WithdrawnE']])
      def give(self, text: str, *items: object) -> str:
        """Never reached, since its class never comes."""

      @overload(SpellMeta.WAIT['shapes.WithdrawnE'])
      def keep(self, item: object) -> str:
        """Never reached, since its class never comes."""

    class Below(Holder):
      pass

    with self.assertRaises(ValueError) as context:
      SpellMeta('WithdrawnE', (Moody,), {'__module__': 'shapes._late'},
                fails='init')
    self.assertEqual(str(context.exception), 'refused by __class_init__')
    for cls in (Holder, Below):
      with self.subTest(cls=cls.__name__):
        self.assertEqual(cls.getWaitingAt('take'), ('shapes.WithdrawnE',))
        self.assertEqual(cls.getWaitingAt('give'), ('_late.WithdrawnE',))
        keep = Holder.__dict__['keep']
        self.assertIn(SpellMeta.WAIT['shapes.WithdrawnE'],
                      [*keep._getSigFuncList()[0][0]])

    ape = make('WithdrawnE', 'apes.shapes')()
    for cls in (Holder, Below):
      with self.subTest(cls=cls.__name__):
        self.assertEqual(cls().take(ape), 'take')
        with self.assertRaises(DispatchException) as context:
          cls().give('a', ape)
        self.assertIs(context.exception.dispatch, Holder.__dict__['give'])
        self.assertEqual(context.exception.posArgs, ('a', ape))
        self.assertEqual(context.exception.keyArgs, {})
        self.assertIn("'Holder.give'", str(context.exception))

  def test_called_before_the_refusal(self) -> None:
    seen = []

    class Waiter(BaseObject):
      @overload(BaseMeta.WAIT['WithdrawnG'])
      def take(self, item: object) -> str:
        return 'taken'

    class Below(Waiter):
      pass

    class Eager(BaseObject):
      """Calls what waited for a class before refusing it."""

      @classmethod
      def __class_init__(cls, *args, **kwargs) -> None:
        if args[0] == 'WithdrawnG':
          seen.extend((Waiter().take(cls()), Below().take(cls()), cls))
          raise ValueError('refused after the calls')

    with self.assertRaises(ValueError) as context:
      class WithdrawnG(Eager):
        pass
    self.assertEqual(str(context.exception), 'refused after the calls')
    self.assertEqual(seen[:2], ['taken', 'taken'])
    for cls in (Waiter, Below):
      with self.subTest(cls=cls.__name__):
        item = seen[2]()
        with self.assertRaises(DispatchException) as context:
          cls().take(item)
        self.assertIs(context.exception.dispatch, Waiter.__dict__['take'])
        self.assertEqual(context.exception.posArgs, (item,))
        self.assertEqual(context.exception.keyArgs, {})
        self.assertIn("'Waiter.take'", str(context.exception))

  def test_other_classes_keep_their_places(self) -> None:
    class YesMeta(BaseMeta):
      """Its classes answer every question of equality with 'True'."""

      def __eq__(cls, other: object) -> bool:
        return True

      __hash__ = BaseMeta.__hash__

    class Waiter(BaseObject):
      @overload(BaseMeta.WAIT['WithdrawnH'])
      def take(self, item: object) -> str:
        return 'taken'

    class WithdrawnH(BaseObject, metaclass=YesMeta):
      pass

    self.assertTrue(WithdrawnH == Waiter)
    with self.assertRaises(ValueError) as context:
      make('WithdrawnI', fails='init')
    self.assertEqual(str(context.exception), 'refused by __class_init__')
    self.assertIs(BaseMeta.WAIT['WithdrawnH'], WithdrawnH)
    self.assertNotIn('WithdrawnH', BaseMeta.getWaiting())
    self.assertEqual(Waiter.getWaitingAt('take'), ())
    self.assertEqual(Waiter().take(WithdrawnH()), 'taken')

  def test_a_waiting_body_that_is_gone(self) -> None:
    def declare() -> None:
      class Waiter(BaseObject):
        @overload(BaseMeta.WAIT['WithdrawnF'])
        def take(self, item: object) -> str:
          """Never reached, since its class is gone."""

    declare()

    class Filler(BaseObject):
      """Takes the hooks off the namespace of 'Waiter', which they keep."""

    gc.collect()
    with self.assertRaises(ValueError) as context:
      make('WithdrawnF', fails='init')
    self.assertEqual(str(context.exception), 'refused by __class_init__')
    self.assertIn('WithdrawnF', BaseMeta.getWaiting())
    made = make('WithdrawnF')
    self.assertIs(BaseMeta.WAIT['WithdrawnF'], made)

  def test_never_waited_for(self) -> None:
    with self.assertRaises(ValueError) as context:
      make('WithdrawnC', fails='init')
    self.assertEqual(str(context.exception), 'refused by __class_init__')
    self.assertEqual(Moody.refused[-1].__name__, 'WithdrawnC')
    made = make('WithdrawnC')
    self.assertIs(BaseMeta.WAIT['WithdrawnC'], made)

  def test_namesakes_stay(self) -> None:
    _ = BaseMeta.WAIT['graph.WithdrawnD']
    first = make('WithdrawnD', 'shapes')
    self.assertIs(BaseMeta.WAIT['shapes.WithdrawnD'], first)
    settled = BaseMeta.WAIT['apes.WithdrawnD']
    ape = make('WithdrawnD', 'apes')
    self.assertIsNot(settled, ape)
    with self.assertRaises(ValueError) as context:
      make('WithdrawnD', 'graph', fails='init')
    self.assertEqual(str(context.exception), 'refused by __class_init__')
    self.assertIs(BaseMeta.WAIT['shapes.WithdrawnD'], first)
    self.assertIn(ape, BaseMeta.getLates())
    self.assertIn('graph.WithdrawnD', BaseMeta.getWaiting())
