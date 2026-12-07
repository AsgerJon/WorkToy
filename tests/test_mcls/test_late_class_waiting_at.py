"""
TestLateClassWaitingAt tests 'getWaitingAt' of 'BaseMeta', which tells
the late names the signatures of one overloaded name still wait for.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from worktoy.core.sentinels import ARGS
from worktoy.dispatch import overload
from worktoy.mcls import BaseMeta, BaseObject
from worktoy.waitaminute import TypeException
from . import MclsTest


class OtherMeta(BaseMeta):
  """A metaclass based on 'BaseMeta', with nothing of its own."""


def make(name: str) -> type:
  """A class of 'BaseMeta' named 'name', settling what waits for it."""
  return BaseMeta(name, (BaseObject,), {'__module__': 'lib'})


class TestLateClassWaitingAt(MclsTest):
  """
  'SomeClass.getWaitingAt(name)' gives the late names, as each 'WAIT'
  wrote them, that the signatures of the overloaded name 'name' still
  wait for, as the class answers the name: its own signatures and the
  inherited ones, concrete, flexible and variadic, each name once,
  bound methods and staticmethods alike. A name whose class
  is made waits no more. A name the class defines plainly, or does not
  overload at all, waits for nothing. A name that is no text is
  refused. The names are the tests' own, since what is waited for is
  kept for the whole process.
  """

  def test_own_signatures(self) -> None:
    class AtOwn(BaseObject):
      @overload(BaseMeta.WAIT['AtA'])
      def take(self, item: object) -> str:
        return 'late'

      @overload(int)
      def take(self, item: int) -> None:
        """Takes an 'int'."""

    self.assertEqual(AtOwn.getWaitingAt('take'), ('AtA',))
    late = make('AtA')
    self.assertEqual(AtOwn.getWaitingAt('take'), ())
    self.assertEqual(AtOwn().take(late()), 'late')

  def test_inherited_signatures(self) -> None:
    class AtBase(BaseObject):
      @overload(BaseMeta.WAIT['AtB'])
      def take(self, item: object) -> None:
        """Takes the class waited for."""

    class AtQuiet(AtBase):
      pass

    class AtLoud(AtBase):
      @overload(BaseMeta.WAIT['lib.AtC'])
      def take(self, item: object) -> None:
        """Takes the class waited for."""

    self.assertEqual(AtQuiet.getWaitingAt('take'), ('AtB',))
    self.assertEqual(AtLoud.getWaitingAt('take'), ('lib.AtC', 'AtB'))
    make('AtB')
    self.assertEqual(AtLoud.getWaitingAt('take'), ('lib.AtC',))
    self.assertEqual(AtQuiet.getWaitingAt('take'), ())
    self.assertEqual(AtBase.getWaitingAt('take'), ())

  def test_every_sort_of_signature(self) -> None:
    flex = BaseMeta.WAIT['AtFlex']
    wide = BaseMeta.WAIT['AtWide']
    tail = BaseMeta.WAIT['AtTail']

    class AtSorts(BaseObject):
      @overload.flex(flex, int)
      def short(self, item: object, n: int) -> None:
        """Takes either order."""

      @overload.flex(wide, int, str, float)
      def long(self, item: object, n: int, s: str, f: float) -> None:
        """Takes any order."""

      @overload(str, ARGS[tail])
      def many(self, label: str, *items) -> None:
        """Takes a label and the classes waited for."""

    self.assertEqual(AtSorts.getWaitingAt('short'), ('AtFlex',))
    self.assertEqual(AtSorts.getWaitingAt('long'), ('AtWide',))
    self.assertEqual(AtSorts.getWaitingAt('many'), ('AtTail',))

  def test_each_name_once(self) -> None:
    once = BaseMeta.WAIT['AtOnce']

    class AtTwice(BaseObject):
      @overload(once)
      @overload(once, int)
      def take(self, *args) -> None:
        """Takes the class waited for, with or without an 'int'."""

      @overload(str, once)
      def take(self, *args) -> None:
        """Takes a 'str' and the class waited for."""

    self.assertEqual(AtTwice.getWaitingAt('take'), ('AtOnce',))

  def test_bound_and_static(self) -> None:
    class AtKinds(BaseObject):
      @overload(BaseMeta.WAIT['AtBound'])
      def take(self, item: object) -> None:
        """Takes the class waited for, through an instance."""

      @staticmethod
      @overload(BaseMeta.WAIT['AtStatic'])
      def take(item: object) -> None:
        """Takes the class waited for, through the class."""

    waiting = AtKinds.getWaitingAt('take')
    self.assertEqual(waiting, ('AtBound', 'AtStatic'))

  def test_nothing_waits(self) -> None:
    class AtPlainBase(BaseObject):
      @overload(BaseMeta.WAIT['AtHidden'])
      def take(self, item: object) -> None:
        """Takes the class waited for."""

      @overload(int)
      def ready(self, item: int) -> None:
        """Takes an 'int'."""

      def plain(self) -> None:
        """Is defined plainly."""

    class AtPlain(AtPlainBase):
      def take(self, item: object) -> None:
        """Hides the inherited overloads."""

    self.assertEqual(AtPlainBase.getWaitingAt('take'), ('AtHidden',))
    self.assertEqual(AtPlain.getWaitingAt('take'), ())
    self.assertEqual(AtPlainBase.getWaitingAt('ready'), ())
    self.assertEqual(AtPlainBase.getWaitingAt('plain'), ())
    self.assertEqual(AtPlainBase.getWaitingAt('absent'), ())

  def test_another_metaclass(self) -> None:
    class AtOther(BaseObject, metaclass=OtherMeta):
      @overload(OtherMeta.WAIT['AtThere'])
      def take(self, item: object) -> None:
        """Takes the class waited for."""

    self.assertEqual(AtOther.getWaitingAt('take'), ('AtThere',))

  def test_a_name_is_text(self) -> None:
    class AtText(BaseObject):
      pass

    with self.assertRaises(TypeException) as context:
      AtText.getWaitingAt(7)
    self.assertEqual(context.exception.varName, 'name')
    self.assertEqual(context.exception.actualObject, 7)
    self.assertIs(context.exception.actualType, int)
    self.assertEqual(context.exception.expectedTypes, (str,))
