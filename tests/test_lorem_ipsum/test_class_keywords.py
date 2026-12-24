"""
TestClassKeywords tests the class keywords 'name', 'bases' and 'space' on
the classes of 'worktoy.lorem_ipsum'.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from typing import TYPE_CHECKING

from worktoy import lorem_ipsum
from worktoy.lorem_ipsum import Clause, StochasticWord
from . import LoremTest

if TYPE_CHECKING:  # pragma: no cover, no mutate
  from typing import Optional


class TestClassKeywords(LoremTest):
  """
  A class statement may carry keywords, and a plain base whose
  '__init_subclass__' takes one receives it, whatever the class is based
  on beside it. 'StochasticWord' analyses its words in '__class_init__',
  which is given the name, the bases and the namespace of the class
  beside those keywords, and a keyword of one of these names must still
  reach the base. The tests pin the three keywords, alone and together,
  on every class the package exports, and that a word list of a project
  is still analysed, and still refused for a gap, beside them.
  """

  @staticmethod
  def _makePlugin() -> type:
    """A new plain base, holding in 'received' the keywords among the
    three that the last class based on it was given."""

    class Plugin:
      received = None

      def __init_subclass__(
          cls,
          name: Optional[str] = None,
          bases: Optional[str] = None,
          space: Optional[str] = None,
          **kwargs,
      ) -> None:
        super().__init_subclass__(**kwargs)
        given = dict(name=name, bases=bases, space=space)
        Plugin.received = {k: v for k, v in given.items() if v is not None}

    return Plugin

  @staticmethod
  def _getExportedClasses() -> list:
    exported = [getattr(lorem_ipsum, name) for name in lorem_ipsum.__all__]
    return [item for item in exported if isinstance(item, type)]

  def test_each_keyword_alone(self) -> None:
    class Plain:
      """What the class statement gives without worktoy."""

    for base in (Plain, StochasticWord):
      for keyword in ('name', 'bases', 'space'):
        with self.subTest(base=base.__name__, keyword=keyword):
          Plugin = self._makePlugin()

          class Latin(Plugin, base, **{keyword: 'csv'}):
            pass

          self.assertEqual(Plugin.received, {keyword: 'csv'})
          self.assertEqual(Latin.__name__, 'Latin')

  def test_all_together(self) -> None:
    Plugin = self._makePlugin()

    class Latin(Plugin, StochasticWord, name='a', bases='b', space='c'):
      pass

    self.assertEqual(Plugin.received, dict(name='a', bases='b', space='c'))
    self.assertEqual(Latin.mean, StochasticWord.mean)
    self.assertEqual(len(Latin()[7]), 7)

  def test_every_exported_class(self) -> None:
    exported = self._getExportedClasses()
    self.assertIn(StochasticWord, exported)
    self.assertEqual(len(exported), 7)
    for base in exported:
      with self.subTest(base=base.__name__):
        Plugin = self._makePlugin()

        class Derived(Plugin, base, name='a', bases='b', space='c'):
          pass

        given = dict(name='a', bases='b', space='c')
        self.assertEqual(Plugin.received, given)
        self.assertIsSubclass(Derived, base)

  def test_generator_still_writes(self) -> None:
    Plugin = self._makePlugin()

    class Named(Plugin, Clause, name='csv'):
      pass

    self.assertEqual(Plugin.received, {'name': 'csv'})
    self.assertEqual(len(Named(30)), 30)
    self.assertTrue(str(Named.first(30)).startswith('Lorem ipsum '))

  def test_own_words_are_analysed(self) -> None:
    Plugin = self._makePlugin()

    class Short(Plugin, StochasticWord, name='a', bases='b', space='c'):
      __category_weights__ = (
        (('ab', 'abc'), 1.0),
        (('abcd',), 0.5),
      )

    self.assertEqual(Plugin.received, dict(name='a', bases='b', space='c'))
    self.assertAlmostEqual(Short.mean, 2.8)
    self.assertAlmostEqual(Short.var, 0.56)
    self.assertEqual((Short.minVal, Short.maxVal), (2, 4))
    self.assertEqual(Short().byLengths, {
      2: ('ab',), 3: ('abc',), 4: ('abcd',),
    })
    self.assertEqual(Short()[4], 'abcd')
    self.assertEqual(StochasticWord.minVal, 4)

  def test_gap_still_refused(self) -> None:
    for keyword in ('name', 'bases', 'space'):
      with self.subTest(keyword=keyword):
        Plugin = self._makePlugin()
        with self.assertRaises(ValueError) as context:
          class Gappy(Plugin, StochasticWord, **{keyword: 'csv'}):
            __category_weights__ = ((('ab', 'abcd'), 1.0),)

        self.assertIn("'Gappy' has words of lengths from 2 to 4, but none "
                      "of length 3.", str(context.exception))
        self.assertEqual(Plugin.received, {keyword: 'csv'})

  def test_own_hook_hands_on(self) -> None:
    seen = []

    class Noting(StochasticWord):
      @classmethod
      def __class_init__(
          cls,
          name: str,
          bases: tuple,
          space: dict,
          **kwargs,
      ) -> None:
        super().__class_init__(name, bases, space, **kwargs)
        seen.append((name, cls.minVal, kwargs))

    class Tagged(Noting, tag='csv'):
      __category_weights__ = ((('ab', 'abc'), 1.0),)

    self.assertEqual(seen, [
      ('Noting', 4, {}), ('Tagged', 2, {'tag': 'csv'}),
    ])
    self.assertAlmostEqual(Tagged.mean, 2.5)
