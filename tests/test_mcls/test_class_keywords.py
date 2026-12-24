"""
TestClassKeywords tests which keywords the class statement of a class of
'worktoy.mcls' may carry.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from worktoy.mcls import AbstractMetaclass, AbstractNamespace, BaseMeta
from worktoy.mcls import ABCObject, BaseObject
from . import MclsTest, Keyed


class TestClassKeywords(MclsTest):
  """
  A plugin base takes a keyword from the class statements of its plugins,
  as in 'class Csv(Plugin, name='csv')', and plain Python lets it call
  the keyword whatever it likes. A class of 'BaseObject' or 'ABCObject'
  must take the same keywords, although the metaclass, the namespace and
  the registry of late classes each take the name, the bases, the module
  and the qualified name of the class beside them. The tests give each of
  the five to a plain class first, and then follow it to
  '__init_subclass__', to '__class_init__' and to
  '__keyword_arguments__'.
  """

  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
  #  NAMESPACE  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #

  #  Class Variables
  keys: tuple = ('name', 'bases', 'space', 'module', 'qualname')

  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
  #  TESTS  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #

  def test_plain_python(self) -> None:
    for key in self.keys:
      with self.subTest(key=key):
        class Csv(Keyed, **{key: 'csv'}):
          pass

        self.assertEqual(Csv.received, {key: 'csv'})

  def test_init_subclass(self) -> None:
    for base in (BaseObject, ABCObject):
      for key in self.keys:
        with self.subTest(base=base.__name__, key=key):
          class Csv(Keyed, base, **{key: 'csv'}):
            pass

          self.assertEqual(Csv.received, {key: 'csv'})
          self.assertEqual(Csv.__keyword_arguments__, {key: 'csv'})
          self.assertEqual(Csv.__name__, 'Csv')
          self.assertEqual(Csv.__bases__, (Keyed, base))

  def test_all_at_once(self) -> None:
    given = {key: key.upper() for key in self.keys}
    for base in (BaseObject, ABCObject):
      with self.subTest(base=base.__name__):
        class Csv(Keyed, base, **given):
          pass

        self.assertEqual(Csv.received, given)
        self.assertEqual(Csv.__keyword_arguments__, given)

  def test_class_init(self) -> None:
    seen = []

    class Plugin(BaseObject):
      @classmethod
      def __class_init__(cls, *args, **kwargs) -> None:
        seen.append((args[0], args[1], kwargs))

    seen.clear()
    for key in self.keys:
      class Csv(Plugin, **{key: 'csv'}):
        pass

      self.assertEqual(seen.pop(), ('Csv', (Plugin,), {key: 'csv'}))

  def test_abstract_metaclass(self) -> None:
    for key in self.keys:
      with self.subTest(key=key):
        class Csv(Keyed, metaclass=AbstractMetaclass, **{key: 'csv'}):
          pass

        self.assertEqual(Csv.received, {key: 'csv'})

  def test_metaclass_called(self) -> None:
    for key in self.keys:
      with self.subTest(key=key):
        kwargs = {key: 'csv'}
        Csv = BaseMeta('Csv', (Keyed, BaseObject), {'x': 1}, **kwargs)
        self.assertEqual(Csv.received, kwargs)
        self.assertEqual(Csv.getNamespace().getClassName(), 'Csv')
        self.assertEqual(Csv.x, 1)

  def test_namespace(self) -> None:
    given = {key: key.upper() for key in self.keys}
    space = AbstractNamespace(BaseMeta, 'Csv', (BaseObject,), **given)
    self.assertEqual(space.getKwargs(), given)
    self.assertEqual(space.getClassName(), 'Csv')
    self.assertEqual(space.getBases(), (BaseObject,))

  def test_late_name(self) -> None:
    given = {key: key.upper() for key in self.keys}
    lateName = BaseMeta.getLateName('Csv', 'lib', 'Outer.Csv', **given)
    self.assertEqual(lateName, 'Csv')
    waited = BaseMeta.WAIT['KeyedLate']

    class KeyedLate(BaseObject, **given):
      pass

    self.assertIsNot(waited, KeyedLate)
    self.assertIs(BaseMeta.WAIT['KeyedLate'], KeyedLate)
