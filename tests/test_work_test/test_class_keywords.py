"""
TestClassKeywords tests which keywords the class statement of a test
class based on 'BaseTest' from 'worktoy.work_test' may carry.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

import sys
import unittest
from typing import TYPE_CHECKING

from worktoy import work_test
from worktoy.work_test import BaseTest, ComplexTest
from worktoy.work_test.samplers import BaseSampler, IntSampler
from . import WorkTestTest

if TYPE_CHECKING:  # pragma: no cover, no mutate
  from typing import Optional

#  'TestMeta' is read through the package: bound in this file under its
#  own name, pytest would take it for a test class and warn.


class TestClassKeywords(WorkTestTest):
  """
  A plain base takes a keyword from the class statements based on it, as
  in 'class TestCsv(Plugin, TestCase, name='csv')', and may call it
  whatever it likes. A class of 'BaseTest' must take the same keywords,
  although '__class_init__' of 'BaseTest' and '__prepare__' of 'TestMeta'
  receive the name, the bases and the namespace of the class beside them.
  The tests give 'name', 'bases' and 'space' to a class of 'unittest'
  first, and then to a class of 'BaseTest', one keyword at a time and all
  at once, to a class 'TestMeta' builds and to a bank of tests. They pin
  that a class given them still runs its tests and reports its failed
  'subTest' blocks, also through a '__class_init__' of the test base that
  hands on, and which of them a sampler class takes.
  """

  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
  #  NAMESPACE  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #

  #  Class Variables
  keys: tuple = ('name', 'bases', 'space')
  given: dict = {'name': 'csv', 'bases': 'none', 'space': 'wide'}

  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
  #  DOMAIN SPECIFIC  # # # # # # # # # # # # # # # # # # # # # # # # # # # #
  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #

  @staticmethod
  def makePlugin() -> type:
    """A plain base whose '__init_subclass__' takes the three keywords and
    keeps those it was given."""

    class Plugin:
      received: dict = {}

      def __init_subclass__(
          cls,
          name: Optional[str] = None,
          bases: Optional[str] = None,
          space: Optional[str] = None,
          **kwargs,
      ) -> None:
        super().__init_subclass__(**kwargs)
        given = dict(name=name, bases=bases, space=space)
        cls.received = {k: v for k, v in given.items() if v is not None}

    return Plugin

  def assertReported(self, case: type) -> None:
    """'case' runs two tests, and the failed block of one is reported."""
    result = unittest.TestResult()
    unittest.TestLoader().loadTestsFromTestCase(case).run(result)
    self.assertEqual(result.testsRun, 2)
    self.assertEqual(result.errors, [])
    self.assertEqual(len(result.failures), 1)
    self.assertIn('FAIL [n=1]: 1 != 2', result.failures[0][1])
    with self.assertRaises(AssertionError) as context:
      case('test_block').debug()
    self.assertIn('FAIL [n=1]: 1 != 2', str(context.exception))

  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
  #  TESTS  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #

  def test_plain_python(self) -> None:
    Plugin = self.makePlugin()
    for key in self.keys:
      with self.subTest(key=key):
        class Csv(Plugin, unittest.TestCase, **{key: 'csv'}):
          pass

        self.assertEqual(Csv.received, {key: 'csv'})

  def test_each_keyword(self) -> None:
    Plugin = self.makePlugin()
    for key in self.keys:
      with self.subTest(key=key):
        class Csv(Plugin, BaseTest, **{key: 'csv'}):
          pass

        self.assertEqual(Csv.received, {key: 'csv'})
        self.assertEqual(Csv.__keyword_arguments__, {key: 'csv'})
        self.assertEqual(Csv.__name__, 'Csv')
        self.assertEqual(Csv.__bases__, (Plugin, BaseTest))

  def test_all_at_once(self) -> None:
    Plugin = self.makePlugin()

    class Csv(Plugin, BaseTest, **self.given):
      pass

    class Tsv(Csv, name='tsv'):
      pass

    self.assertEqual(Csv.received, self.given)
    self.assertEqual(Csv.__keyword_arguments__, self.given)
    self.assertEqual(Tsv.received, {'name': 'tsv'})

  def test_under_test_meta(self) -> None:
    Plugin = self.makePlugin()

    class Strict(BaseTest, metaclass=work_test.TestMeta):
      pass

    for key in self.keys:
      with self.subTest(key=key):
        class Csv(Plugin, Strict, **{key: 'csv'}):
          pass

        self.assertIs(type(Csv), work_test.TestMeta)
        self.assertEqual(Csv.received, {key: 'csv'})
        for name in ('doCleanups', 'debug'):
          self.assertTrue(vars(Csv)[name].__reports__)

  def test_namespace(self) -> None:
    prepare = work_test.TestMeta.__prepare__
    space = prepare('Csv', (BaseTest,), **self.given)
    self.assertIs(type(space), work_test.TestSpace)
    self.assertEqual(space.getClassName(), 'Csv')
    self.assertEqual(space.getBases(), (BaseTest,))
    self.assertEqual(space.getKwargs(), self.given)

  def test_bank(self) -> None:
    Plugin = self.makePlugin()

    class Csv(Plugin, ComplexTest, BaseTest, **self.given):
      pass

    self.assertEqual(Csv.received, self.given)

  def test_runs_and_reports(self) -> None:
    Plugin = self.makePlugin()

    class Strict(BaseTest, metaclass=work_test.TestMeta):
      pass

    for base in (BaseTest, Strict):
      with self.subTest(base=base.__name__):
        class Csv(Plugin, base, **self.given):
          def test_block(self) -> None:
            with self.subTest(n=1):
              self.assertEqual(1, 2)

          def test_fine(self) -> None:
            with self.subTest(n=1):
              self.assertEqual(1, 1)

        self.assertEqual(Csv.received, self.given)
        self.assertReported(Csv)

  def test_own_class_init_that_hands_on(self) -> None:
    Plugin = self.makePlugin()
    seen = []

    class OwnBase(BaseTest):
      @classmethod
      def __class_init__(
          cls,
          name_: str,
          bases_: tuple,
          space_: dict,
          **kwargs,
      ) -> None:
        seen.append((name_, bases_, kwargs))
        super().__class_init__(name_, bases_, space_, **kwargs)

    class Csv(Plugin, OwnBase, **self.given):
      def test_block(self) -> None:
        with self.subTest(n=1):
          self.assertEqual(1, 2)

      def test_fine(self) -> None:
        with self.subTest(n=1):
          self.assertEqual(1, 1)

    self.assertEqual(seen, [
      ('OwnBase', (BaseTest,), {}),
      ('Csv', (Plugin, OwnBase), self.given),
    ])
    self.assertEqual(Csv.received, self.given)
    self.assertReported(Csv)

  def test_samplers(self) -> None:
    #  'SamplerMeta' is based on Python's 'abc.ABCMeta' as well, which
    #  before 3.11 refuses the keywords 'name' and 'bases' itself.
    Plugin = self.makePlugin()
    taken = self.keys if sys.version_info >= (3, 11) else ('space',)
    for base in (BaseSampler, IntSampler):
      for key in taken:
        with self.subTest(base=base.__name__, key=key):
          class Csv(Plugin, base, **{key: 'csv'}):
            pass

          self.assertEqual(Csv.received, {key: 'csv'})
