"""
TestBaseObjectBasesBehind tests what 'BaseObject' does with arguments when
a base with an '__init__' of its own is listed after it.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from datetime import date
from threading import Thread

from worktoy.desc import AttriBox
from worktoy.mcls import BaseObject
from . import MclsTest


class TestBaseObjectBasesBehind(MclsTest):
  """
  A base listed after 'BaseObject' is initialized without arguments. An
  exception, a 'dict', a 'list', a 'set' or a 'bytearray' takes its
  arguments in '__new__' already and empties itself when its '__init__' is
  then called without any, so arguments given to such a class would be
  lost without a word. They are refused instead, in words naming the base
  as the class statement writes it. The tests pin the refusal, for the
  class and for a class based on it, and what goes on working: no
  arguments, a base without an '__init__' of its own, a class writing
  '__new__' or '__init__' itself, and the base listed first.
  """

  def assertVanishing(self, cls: type, baseName: str, *args) -> None:
    with self.assertRaises(TypeError) as context:
      cls(*args)
    message = str(context.exception)
    clsName = cls.__name__
    self.assertTrue(message.startswith('%s() takes no arguments' % clsName))
    self.assertIn("'%s' is listed after 'BaseObject'" % baseName, message)
    self.assertIn("List '%s' before 'BaseObject'" % baseName, message)

  def test_exception_refused(self) -> None:
    class DiskError(BaseObject, Exception):
      pass

    self.assertVanishing(DiskError, 'Exception', 'disk full')
    self.assertEqual(DiskError().args, ())

    class BadDisk(DiskError):
      pass

    self.assertVanishing(BadDisk, 'Exception', 'disk full')

  def test_exception_named_as_written(self) -> None:
    class BadValue(BaseObject, ValueError):
      pass

    self.assertVanishing(BadValue, 'ValueError', 'disk full')

  def test_containers_refused(self) -> None:
    class Table(BaseObject, dict):
      pass

    class Row(BaseObject, list):
      pass

    class Tags(BaseObject, set):
      pass

    class Raw(BaseObject, bytearray):
      pass

    self.assertVanishing(Table, 'dict', {'a': 1})
    self.assertVanishing(Row, 'list', [1, 2])
    self.assertVanishing(Tags, 'set', [1, 2])
    self.assertVanishing(Raw, 'bytearray', b'ab')
    self.assertEqual((Table(), Row(), Tags(), Raw()), ({}, [], set(), b''))

  def test_keyword_refused(self) -> None:
    class Table(BaseObject, dict):
      pass

    with self.assertRaises(TypeError) as context:
      Table(a=1)
    self.assertIn("'dict' is listed after", str(context.exception))

  def test_plain_mixin_between_passed_over(self) -> None:
    class Mixin:
      pass

    class Table(BaseObject, Mixin, dict):
      pass

    self.assertVanishing(Table, 'dict', {'a': 1})

  def test_base_that_took_nothing_passed_over(self) -> None:
    class Mixin:
      def __init__(self) -> None:
        super().__init__()

    class Table(BaseObject, Mixin, dict):
      pass

    class Count(BaseObject, Mixin, int):
      pass

    self.assertVanishing(Table, 'dict', {'a': 1})
    self.assertEqual(Count(5), 5)

  def test_bases_without_initializer(self) -> None:
    class Count(BaseObject, int):
      pass

    class Label(BaseObject, str):
      pass

    class Pair(BaseObject, tuple):
      pass

    class Day(BaseObject, date):
      pass

    self.assertEqual(Count(5), 5)
    self.assertEqual(Count(5).getPosArgs(), (5,))
    self.assertEqual(Label('ab'), 'ab')
    self.assertEqual(Pair([1, 2]), (1, 2))
    self.assertEqual(Day(2026, 12, 24), date(2026, 12, 24))

  def test_own_new_beside_a_base_behind(self) -> None:
    class Worker(BaseObject, Thread):
      def __new__(cls, *args, **kwargs) -> Worker:
        return object.__new__(cls)

    class Late(Worker):
      pass

    self.assertEqual(Worker(1, k=2).getPosArgs(), (1,))
    self.assertEqual(Worker(1, k=2).getKeyArgs(), {'k': 2})
    self.assertFalse(Late(1).is_alive())

  def test_own_new_beside_an_exception(self) -> None:
    class ExitCode(BaseObject, Exception):
      def __new__(cls, code: int) -> ExitCode:
        self = super().__new__(cls)
        self.code = code
        return self

    class Late(ExitCode):
      pass

    for cls in (ExitCode, Late):
      with self.subTest(cls=cls.__name__):
        self.assertEqual(cls(3).code, 3)
        self.assertEqual(cls(3).getPosArgs(), (3,))

  def test_mixin_new_beside_a_thread(self) -> None:
    class Mixin:
      def __new__(cls, *args, **kwargs) -> Mixin:
        return object.__new__(cls)

    class Worker(BaseObject, Mixin, Thread):
      pass

    self.assertEqual(Worker(1, k=2).getPosArgs(), (1,))
    self.assertEqual(Worker(1, k=2).getKeyArgs(), {'k': 2})

  def test_own_init_takes_the_arguments(self) -> None:
    class DiskError(BaseObject, Exception):
      def __init__(self, path: str) -> None:
        BaseObject.__init__(self)
        self.path = path

    self.assertEqual(DiskError('/dev/sda').path, '/dev/sda')

  def test_base_first_receives_them(self) -> None:
    class DiskError(Exception, BaseObject):
      code = AttriBox[int](7)

    class Table(dict, BaseObject):
      size = AttriBox[int](3)

    with self.assertRaises(DiskError) as context:
      raise DiskError('disk full')
    self.assertEqual(str(context.exception), 'disk full')
    self.assertEqual(context.exception.args, ('disk full',))
    self.assertEqual(context.exception.code, 7)
    self.assertEqual(Table({'a': 1}, b=2), {'a': 1, 'b': 2})
    self.assertEqual(Table().size, 3)
