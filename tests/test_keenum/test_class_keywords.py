"""
TestClassKeywords tests which keywords the class statement of an
enumeration of 'worktoy.keenum' may carry.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from typing import TYPE_CHECKING

from worktoy.keenum import Kee, KeeFlags, KeeFlagsMeta, KeeFlagsSpace
from worktoy.keenum import KeeMeta, KeeNum, KeeSpace
from worktoy.waitaminute import TypeException
from . import KeenumTest

if TYPE_CHECKING:  # pragma: no cover, no mutate
  from typing import Optional


class TestClassKeywords(KeenumTest):
  """
  A plugin base takes a keyword from the class statements of its plugins,
  as in 'class Unit(Plugin, KeeNum, name='si')', and plain Python lets it
  call the keyword whatever it likes. An enumeration must take the same
  keywords as any class, although its metaclass and its namespace each
  take the name, the bases and the namespace of the class beside them.
  The tests give 'name', 'bases' and 'space' to a plain class first, and
  then to classes based on 'KeeNum' and on 'KeeFlags': each alone, all at
  once, beside 'strictCase' and '_root', on a subclass of an enumeration
  with members, and through a metaclass of a project, whose root is built
  with the first read of 'keeNum'.
  """

  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
  #  NAMESPACE  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #

  #  Class Variables
  keys: tuple = ('name', 'bases', 'space')
  given: dict = {'name': 'si', 'bases': 'seven', 'space': 'units'}

  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
  #  GETTERS  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #

  @staticmethod
  def _makePlugin() -> type:
    """
    Each test needs a plain base of its own whose '__init_subclass__' takes
    the three keywords, and keeps what the last class statement gave it.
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
        Plugin.received = {k: v for k, v in given.items() if v is not None}

    return Plugin

  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
  #  TESTS  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
  # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #

  def test_plain_python(self) -> None:
    Plugin = self._makePlugin()
    for key in self.keys:
      with self.subTest(key=key):
        class Unit(Plugin, **{key: 'si'}):
          pass

        self.assertEqual(Plugin.received, {key: 'si'})

  def test_each_alone(self) -> None:
    Plugin = self._makePlugin()
    for base in (KeeNum, KeeFlags):
      for key in self.keys:
        with self.subTest(base=base.__name__, key=key):
          class Unit(Plugin, base, **{key: 'si'}):
            METRE = Kee[str]('m')
            GRAM = Kee[str]('g')

          self.assertEqual(Plugin.received, {key: 'si'})
          self.assertEqual(Unit.__keyword_arguments__, {key: 'si'})
          self.assertEqual(Unit.__name__, 'Unit')
          self.assertEqual(Unit.__bases__, (Plugin, base))
          self.assertIs(Unit('gram'), Unit.GRAM)
          self.assertEqual(Unit.METRE.value, 'm')

  def test_all_at_once(self) -> None:
    Plugin = self._makePlugin()
    for base, count in ((KeeNum, 2), (KeeFlags, 4)):
      with self.subTest(base=base.__name__):
        class Unit(Plugin, base, **self.given):
          METRE = Kee[str]('m')
          GRAM = Kee[str]('g')

        self.assertEqual(Plugin.received, self.given)
        self.assertEqual(Unit.__keyword_arguments__, self.given)
        self.assertEqual(len(Unit), count)

  def test_members_of_the_same_names(self) -> None:
    Plugin = self._makePlugin()
    for base in (KeeNum, KeeFlags):
      with self.subTest(base=base.__name__):
        class Part(Plugin, base, **self.given):
          NAME = Kee[int](1)
          BASES = Kee[int](2)
          SPACE = Kee[int](3)

        self.assertEqual(Plugin.received, self.given)
        self.assertIs(Part('name'), Part.NAME)
        self.assertEqual(Part.SPACE.value, 3)

  def test_class_init(self) -> None:
    seen = []

    for base in (KeeNum, KeeFlags):
      with self.subTest(base=base.__name__):
        class Unit(base):
          @classmethod
          def __class_init__(cls, *args, **kwargs) -> None:
            seen.append((args[0], args[1], len(cls), kwargs))

        class Metric(Unit, **self.given):
          METRE = Kee[str]('m')

        self.assertEqual(
            seen.pop(), ('Metric', (Unit,), len(Metric), self.given)
        )

  def test_beside_strict_case(self) -> None:
    Plugin = self._makePlugin()

    class Unit(Plugin, KeeNum, strictCase=False, **self.given):
      mm = Kee[float](0.001)
      Cm = Kee[float](0.01)

    self.assertEqual(Plugin.received, self.given)
    self.assertEqual([m.name for m in Unit], ['mm', 'Cm'])

    class Longer(Unit, name='longer'):
      km = Kee[float](1000.0)

    self.assertEqual(Plugin.received, {'name': 'longer'})
    self.assertEqual([m.name for m in Longer], ['mm', 'Cm', 'km'])

  def test_strict_case_still_refused(self) -> None:
    Plugin = self._makePlugin()
    with self.assertRaises(TypeException) as context:
      class Unit(Plugin, KeeNum, strictCase='no', **self.given):
        """Never made."""
    self.assertEqual(context.exception.varName, 'strictCase')
    self.assertEqual(context.exception.actualObject, 'no')
    self.assertIs(context.exception.actualType, str)
    self.assertEqual(context.exception.expectedTypes, (bool,))
    self.assertIn('strictCase', str(context.exception))
    self.assertEqual(Plugin.received, {})

  def test_subclass_with_members(self) -> None:
    Plugin = self._makePlugin()

    for base in (KeeNum, KeeFlags):
      with self.subTest(base=base.__name__):
        class Unit(Plugin, base):
          METRE = Kee[str]('m')

        class More(Unit, **self.given):
          GRAM = Kee[str]('g')

        self.assertEqual(Plugin.received, self.given)
        self.assertIs(More.METRE, Unit.METRE)
        self.assertIsInstance(More.GRAM, Unit)
        self.assertEqual(Unit.__keyword_arguments__, {})

  def test_metaclass_called(self) -> None:
    Plugin = self._makePlugin()
    for mcls, base in ((KeeMeta, KeeNum), (KeeFlagsMeta, KeeFlags)):
      with self.subTest(mcls=mcls.__name__):
        body = {'METRE': Kee[str]('m')}
        Unit = mcls('Unit', (Plugin, base), body, **self.given)
        self.assertEqual(Plugin.received, self.given)
        self.assertEqual(Unit.__name__, 'Unit')
        self.assertIs(Unit('metre'), Unit.METRE)

  def test_namespaces(self) -> None:
    cases = (
      (KeeSpace, KeeMeta, KeeNum), (KeeFlagsSpace, KeeFlagsMeta, KeeFlags),
    )
    for spaceType, mcls, base in cases:
      with self.subTest(spaceType=spaceType.__name__):
        for space in (
            spaceType(mcls, 'Unit', (base,), **self.given),
            mcls.__prepare__('Unit', (base,), **self.given),
        ):
          self.assertIs(type(space), spaceType)
          self.assertIs(space.getMetaclass(), mcls)
          self.assertEqual(space.getClassName(), 'Unit')
          self.assertEqual(space.getBases(), (base,))
          self.assertEqual(space.getKwargs(), self.given)

  def test_beside_root(self) -> None:
    Plugin = self._makePlugin()

    class PartMeta(KeeFlagsMeta):
      pass

    class Parts(Plugin, KeeFlags, metaclass=PartMeta, _root=True,
                **self.given):
      pass

    self.assertEqual(Plugin.received, self.given)
    self.assertIs(PartMeta.__kee_class__, Parts)
    self.assertIs(KeeFlagsMeta.__kee_class__, KeeFlags)
    self.assertEqual([*Parts], [KeeFlags.NULL])

  def test_metaclass_of_a_project(self) -> None:
    Plugin = self._makePlugin()
    calls = []

    class FontMeta(KeeMeta):
      """Its own parameters may not be called what a keyword is called."""

      @classmethod
      def __prepare__(mcls, title: str, parents: tuple, **kw) -> KeeSpace:
        calls.append(('prepare', title, kw))
        return super().__prepare__(title, parents, **kw)

      def __new__(mcls, title: str, parents: tuple, body: KeeSpace,
                  **kw) -> type:
        calls.append(('new', title, kw))
        return super().__new__(mcls, title, parents, body, **kw)

      def __init__(cls, title: str, parents: tuple, body: KeeSpace,
                   **kw) -> None:
        calls.append(('init', title, kw))
        super().__init__(title, parents, body, **kw)

    steps = ('prepare', 'new', 'init')
    root = FontMeta.keeNum
    self.assertEqual(
        calls, [(step, 'FontMetaNum', {'_root': True}) for step in steps]
    )
    calls.clear()

    class Font(Plugin, root, **self.given):
      ARIAL = Kee[int](1)

    self.assertEqual(calls, [(step, 'Font', self.given) for step in steps])
    self.assertEqual(Plugin.received, self.given)
    self.assertIs(type(Font), FontMeta)
    self.assertIs(Font(1), Font.ARIAL)

  def test_keyword_of_a_metaclass(self) -> None:
    seen = []

    class Plugin:
      def __init_subclass__(cls, tag: Optional[str] = None, **kw) -> None:
        super().__init_subclass__(**kw)
        seen.append((cls.__name__, tag))

    class UnitMeta(KeeMeta, Plugin, tag='si', name='unit'):
      pass

    class PartMeta(KeeFlagsMeta, Plugin, tag='iso', name='part'):
      pass

    self.assertEqual(seen, [('UnitMeta', 'si'), ('PartMeta', 'iso')])
    self.assertIsNot(UnitMeta.keeNum, KeeNum)

  def test_metaclass_with_plain_names(self) -> None:
    Plugin = self._makePlugin()

    class FontMeta(KeeMeta):
      @classmethod
      def __prepare__(mcls, name: str, bases: tuple, **kw) -> KeeSpace:
        return KeeMeta.__prepare__.__func__(mcls, name, bases, **kw)

      def __new__(mcls, name: str, bases: tuple, space: KeeSpace,
                  **kw) -> type:
        return KeeMeta.__new__(mcls, name, bases, space, **kw)

      def __init__(cls, name: str, bases: tuple, space: KeeSpace,
                   **kw) -> None:
        KeeMeta.__init__(cls, name, bases, space, **kw)

    class RankMeta(KeeFlagsMeta):
      @classmethod
      def __prepare__(mcls, name: str, bases: tuple, **kw) -> KeeFlagsSpace:
        return super().__prepare__(name, bases, **kw)

      def __new__(mcls, name: str, bases: tuple, space: KeeFlagsSpace,
                  **kw) -> type:
        return super().__new__(mcls, name, bases, space, **kw)

    class Font(Plugin, FontMeta.keeNum, strictCase=False):
      arial = Kee[int](1)

    class Rank(Plugin, KeeFlags, metaclass=RankMeta):
      HIGH = Kee[int](1)

    self.assertIs(type(Font), FontMeta)
    self.assertIs(Font[0], Font.arial)
    self.assertIs(type(Rank), RankMeta)
    self.assertIs(Rank('high'), Rank.HIGH)
    #  A parameter of the project called 'name' takes no keyword of that
    #  name, as in a plain metaclass, and Python says so.
    with self.assertRaises(TypeError) as context:
      class Lost(Plugin, FontMeta.keeNum, name='si'):
        """Never made."""
    self.assertIn("multiple values for argument 'name'",
                  str(context.exception))
