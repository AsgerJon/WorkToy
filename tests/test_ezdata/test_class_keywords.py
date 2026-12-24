"""
TestClassKeywords tests which keywords the class statement of a dataclass
of 'worktoy.ezdata' may carry beside its options.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from typing import TYPE_CHECKING

from worktoy.ezdata import EZData, EZField, EZMeta, EZSpace, EZStore
from . import EzdataTest, Point2D

if TYPE_CHECKING:  # pragma: no cover, no mutate
  from typing import Optional


class TestClassKeywords(EzdataTest):
  """
  A plugin base takes a keyword from the class statements of its plugins,
  as in 'class Row(Plugin, EZData, name='csv')', and plain Python lets it
  call the keyword whatever it likes. The metaclass and the namespace of a
  dataclass take the name, the bases and the namespace of the class beside
  the class keywords, and must still hand a keyword called 'name', 'bases'
  or 'space' to the base. The tests give each of the three to a plain
  class first, and then to a dataclass: alone and together, beside every
  option, below a dataclass with fields, with fields of the same names,
  and through a metaclass and a namespace a project bases on those of
  'EZData'.
  """

  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
  #  NAMESPACE  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #

  #  Class Variables
  __keys__: tuple = ('name', 'bases', 'space')
  __given__: dict = {'name': 'csv', 'bases': 'two', 'space': 'wide'}

  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
  #  DOMAIN SPECIFIC  # # # # # # # # # # # # # # # # # # # # # # # # # # # #
  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #

  @staticmethod
  def _makePlugin() -> type:
    """
    Each test wants a plain base of its own that takes the three keywords
    from the class statements based on it, and keeps what each class gave.
    """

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

  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
  #  TESTS  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #

  def test_beside_plain_python(self) -> None:
    Plugin = self._makePlugin()
    for key in self.__keys__:
      with self.subTest(key=key):
        class Plain(Plugin, **{key: 'csv'}):
          pass

        class Row(Plugin, EZData, **{key: 'csv'}):
          x = 1

        self.assertEqual(Plain.received, {key: 'csv'})
        self.assertEqual(Row.received, Plain.received)
        self.assertEqual(Row.__keyword_arguments__, {key: 'csv'})
        self.assertEqual(Row.__name__, 'Row')
        self.assertEqual(Row.__bases__, (Plugin, EZData))
        self.assertEqual(Row(2).asDict(), {'x': 2})

  def test_all_at_once(self) -> None:
    Plugin = self._makePlugin()

    class Row(Plugin, EZData, **self.__given__):
      x = 1

    self.assertEqual(Row.received, self.__given__)
    self.assertEqual(Row.__keyword_arguments__, self.__given__)
    self.assertEqual([field.fieldOwner for field in Row], [Row])
    self.assertEqual(Row(), Row(1))

  def test_beside_every_option(self) -> None:
    Plugin = self._makePlugin()
    options = {
      'isFrozen': ('frozen', 'immutable', 'hashable'),
      'isOrdered': ('ordered', 'order', 'sortable', 'comparable'),
      'kwOnly': ('kwOnly', 'keywordOnly', 'kw_only'),
    }
    for flag, spellings in options.items():
      for spelling in spellings:
        with self.subTest(spelling=spelling):
          class Row(Plugin, EZData, **{spelling: True}, **self.__given__):
            x = 1

          self.assertEqual(Row.received, self.__given__)
          flags = {name: getattr(Row, name) for name in options}
          self.assertEqual(flags, {name: name == flag for name in options})

  def test_frozen_and_keyword_only(self) -> None:
    Plugin = self._makePlugin()

    class Row(Plugin, EZData, frozen=True, kwOnly=True, **self.__given__):
      x = 1

    self.assertEqual(Row.received, self.__given__)
    self.assertEqual(hash(Row(x=2)), hash(Row(x=2)))
    with self.assertRaises(AttributeError) as context:
      Row().x = 3
    self.assertIn("'Row' is frozen", str(context.exception))
    self.assertEqual(Row.__match_args__, ())

  def test_below_a_class_with_fields(self) -> None:
    Plugin = self._makePlugin()

    class Point(Plugin, EZData):
      x = 0.0
      y = 0.0

    class Pixel(Point, **self.__given__):
      y = 1.0
      shade = 'red'

    self.assertEqual(Point.received, {})
    self.assertEqual(Pixel.received, self.__given__)
    names = [field.fieldName for field in Pixel]
    self.assertEqual(names, ['x', 'y', 'shade'])
    self.assertEqual({field.fieldOwner for field in Pixel}, {Pixel})
    self.assertEqual({field.fieldOwner for field in Point}, {Point})
    self.assertEqual((*Pixel(2),), (2.0, 1.0, 'red'))

  def test_fields_of_the_same_names(self) -> None:
    Plugin = self._makePlugin()

    class Row(Plugin, EZData, **self.__given__):
      name = EZField[str]('Ada')
      bases = 2
      space = 0.5

    self.assertEqual(Row.received, self.__given__)
    self.assertEqual([field.fieldName for field in Row], [*self.__keys__])
    self.assertEqual((*Row(),), ('Ada', 2, 0.5))
    row = Row('Bo', space=1, bases=3)
    self.assertEqual(row.asDict(), {'name': 'Bo', 'bases': 3, 'space': 1.0})
    self.assertEqual(row.replace(name='Cy').name, 'Cy')

  def test_field_with_a_store(self) -> None:
    Plugin = self._makePlugin()

    class Named:
      @property
      def name(self) -> str:
        """Would take the field over, so the class places a store."""

    class Row(Plugin, Named, EZData, name='csv'):
      name = 'Ada'

    self.assertIsNone(Named().name)
    self.assertEqual(Row.received, {'name': 'csv'})
    self.assertIsInstance(Row.__dict__['name'], EZStore)
    self.assertEqual((Row().name, Row(name='Bo').name), ('Ada', 'Bo'))

  def test_called_by_hand(self) -> None:
    Plugin = self._makePlugin()
    Row = EZMeta('Row', (Plugin, EZData), {'x': 1}, **self.__given__)
    self.assertEqual(Row.received, self.__given__)
    self.assertEqual(Row(4).x, 4)
    prepared = EZMeta.__prepare__('Row', (Point2D,), **self.__given__)
    made = EZSpace(EZMeta, 'Row', (Point2D,), **self.__given__)
    for space in (prepared, made):
      with self.subTest(space=str(space)):
        self.assertEqual(space.getKwargs(), self.__given__)
        self.assertEqual(space.getClassName(), 'Row')
        self.assertEqual(space.getBases(), (Point2D,))
        self.assertEqual([*space.getBaseFields()], ['x', 'y'])

  def test_class_init(self) -> None:
    seen = []

    class Row(EZData, **self.__given__):
      x = 1

      @classmethod
      def __class_init__(cls, *args, **kwargs) -> None:
        seen.append((args[0], args[1], cls.fields[0].fieldOwner, kwargs))

    self.assertEqual(seen, [('Row', (EZData,), Row, self.__given__)])

  def test_project_metaclass_with_plain_names(self) -> None:
    #  A project hands the arguments on by position, and calls its own
    #  parameters as it likes.
    made = []

    class RowSpace(EZSpace):
      def __init__(self, mcls: type, name: str, bases: tuple, **kw) -> None:
        EZSpace.__init__(self, mcls, name, bases, **kw)
        made.append(('space', name, kw))

    class RowMeta(EZMeta):
      @classmethod
      def __prepare__(mcls, name: str, bases: tuple, **kw) -> RowSpace:
        return RowSpace(mcls, name, bases, **kw)

      def __init__(cls, name: str, bases: tuple, space, **kw) -> None:
        super().__init__(name, bases, space, **kw)
        made.append(('class', name, kw))

    class Row(EZData, metaclass=RowMeta, frozen=True, tag='csv'):
      x = 1

    given = {'frozen': True, 'tag': 'csv'}
    self.assertEqual(made, [
      ('space', 'Row', given), ('class', 'Row', given),
    ])
    self.assertTrue(Row.isFrozen)
    self.assertEqual(Row(2).x, 2)

  def test_project_metaclass_handing_on_all(self) -> None:
    Plugin = self._makePlugin()

    class RowMeta(EZMeta):
      @classmethod
      def __prepare__(mcls, *args, **kwargs) -> EZSpace:
        return super().__prepare__(*args, **kwargs)

      def __init__(cls, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        cls.rowName = args[0]

    class Row(Plugin, EZData, metaclass=RowMeta, **self.__given__):
      x = 1

    self.assertEqual(Row.received, self.__given__)
    self.assertEqual(Row.rowName, 'Row')
    self.assertEqual(Row(2).x, 2)
