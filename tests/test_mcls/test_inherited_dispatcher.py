"""
TestInheritedDispatcher tests which classes inherit the dispatcher of an
overloaded name and which have one built.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from typing import Callable

from worktoy.core.sentinels import THIS
from worktoy.dispatch import Dispatcher, abstract, overload
from worktoy.mcls import ABCObject, BaseMeta, BaseObject, BaseSpace
from worktoy.waitaminute.dispatch import DispatchException
from worktoy.waitaminute.meta import MissingImplementation
from . import MclsTest


class Canvas(BaseObject):
  """Overloads a bound method, a classmethod and a mixed name."""

  @overload(int)
  def draw(self, n: int) -> tuple:
    return 'Canvas int', self

  @overload(THIS)
  def draw(self, other: Canvas) -> tuple:
    return 'Canvas THIS', self

  @classmethod
  @overload(int)
  def make(cls, n: int) -> tuple:
    return 'make', cls

  @overload(int)
  def both(self, n: int) -> tuple:
    return 'bound', self

  @staticmethod
  @overload(int)
  def both(n: int) -> tuple:
    return 'static', n


class Quiet(Canvas):
  """Declares nothing at any overloaded name."""


class Loud(Canvas):
  """Adds a signature to one name."""

  @overload(str)
  def draw(self, text: str) -> tuple:
    return 'Loud str', self


class Still(Canvas):
  """Defines one overloaded name plainly."""

  def draw(self, *args) -> tuple:
    return 'Still plain', self


class TestInheritedDispatcher(MclsTest):
  """
  A class whose body declares nothing at an overloaded name answers every
  call as its base does, so it needs no dispatcher built for it: it
  inherits that of the base, as Python inherits a method. That holds only
  where one base answers for every class of the order that has a say at
  the name. Otherwise the declarations must be gathered anew.
  """

  def _assertInherits(self, cls: type, base: type, name: str) -> None:
    self.assertNotIn(name, cls.__dict__)
    held = [k for k in cls.__mro__ if name in k.__dict__][0]
    self.assertIs(held, base)
    self.assertIsInstance(base.__dict__[name], Dispatcher)

  def _assertRefused(self, method: Callable, cls: type, *args) -> None:
    name = method.__name__
    with self.assertRaises(DispatchException) as context:
      method(*args)
    self.assertIs(context.exception.dispatch, cls.__dict__[name])
    self.assertEqual(context.exception.posArgs, args)
    self.assertEqual(context.exception.keyArgs, {})
    self.assertIn("'%s.%s'" % (cls.__name__, name), str(context.exception))

  def test_declaring_nothing(self) -> None:
    quiet = Quiet()
    for name in ('draw', 'make', 'both'):
      with self.subTest(name=name):
        self._assertInherits(Quiet, Canvas, name)
    self.assertEqual(quiet.draw(1), ('Canvas int', quiet))
    self.assertEqual(quiet.draw(Canvas()), ('Canvas THIS', quiet))
    self.assertEqual(quiet.draw(quiet), ('Canvas THIS', quiet))
    self.assertEqual(Quiet.make(1), ('make', Quiet))
    self.assertEqual(quiet.make(1), ('make', Quiet))
    self.assertEqual(quiet.both(1), ('bound', quiet))
    self.assertEqual(Quiet.both(1), ('static', 1))

  def test_names_the_base_as_python_does(self) -> None:
    self.assertIs(Quiet.draw, Canvas.draw)
    self.assertEqual(Quiet.draw.__qualname__, 'Canvas.draw')
    self.assertIs(Canvas.__dict__['draw'].getFieldOwner(), Canvas)
    self._assertRefused(Quiet().draw, Canvas, 's')
    self._assertRefused(Quiet.make, Canvas, 's')

  def test_declaring_one_name(self) -> None:
    loud = Loud()
    self.assertIsInstance(Loud.__dict__['draw'], Dispatcher)
    self._assertInherits(Loud, Canvas, 'make')
    self.assertEqual(loud.draw(1), ('Canvas int', loud))
    self.assertEqual(loud.draw('s'), ('Loud str', loud))
    self._assertRefused(loud.draw, Loud, [])

  def test_nearest_dispatcher(self) -> None:
    class Louder(Loud):
      pass

    class Loudest(Louder):
      pass

    for cls in (Louder, Loudest):
      with self.subTest(cls=cls.__name__):
        self._assertInherits(cls, Loud, 'draw')
        self._assertInherits(cls, Canvas, 'make')
        self.assertEqual(cls().draw('s')[0], 'Loud str')
        self.assertEqual(cls().draw(1)[0], 'Canvas int')

  def test_declaring_a_role_alone(self) -> None:
    class Fallen(Canvas):
      @overload.fallback
      def draw(self, *args) -> str:
        return 'fallen'

    class Final(Canvas):
      seen = []

      @overload.finalize
      def draw(self, *args) -> None:
        self.seen.append(args)

    self.assertIsInstance(Fallen.__dict__['draw'], Dispatcher)
    self.assertEqual(Fallen().draw('s'), 'fallen')
    self.assertEqual(Fallen().draw(1)[0], 'Canvas int')
    self.assertIsInstance(Final.__dict__['draw'], Dispatcher)
    self.assertEqual(Final().draw(1)[0], 'Canvas int')
    self.assertEqual(Final.seen, [(1,)])

  def test_two_branches_declaring(self) -> None:
    class Other(Canvas):
      @overload(bytes)
      def draw(self, data: bytes) -> str:
        return 'Other bytes'

    class Merged(Loud, Other):
      pass

    class Below(Merged):
      pass

    self.assertIsInstance(Merged.__dict__['draw'], Dispatcher)
    self._assertInherits(Merged, Canvas, 'make')
    self._assertInherits(Below, Merged, 'draw')
    for cls in (Merged, Below):
      with self.subTest(cls=cls.__name__):
        self.assertEqual(cls().draw('s')[0], 'Loud str')
        self.assertEqual(cls().draw(b'q'), 'Other bytes')
        self.assertEqual(cls().draw(1)[0], 'Canvas int')

  def test_bases_worked_out_once_for_each_name(self) -> None:
    asked = []

    class CountedSpace(BaseSpace):
      def _hidesInherited(self, cls: type, name: str, kind: tuple) -> bool:
        asked.append(name)
        return BaseSpace._hidesInherited(self, cls, name, kind)

    class CountedMeta(BaseMeta):
      @classmethod
      def __prepare__(mcls, name_: str, bases_: tuple, **kw) -> BaseSpace:
        return CountedSpace(mcls, name_, bases_, **kw)

    class Left(BaseObject):
      @overload(int)
      def shared(self, n: int) -> str:
        return 'Left'

      @overload(int)
      def other(self, n: int) -> str:
        return 'Left other'

    class Right(BaseObject):
      @overload(str)
      def shared(self, text: str) -> str:
        return 'Right'

      @overload(str)
      def other(self, text: str) -> str:
        return 'Right other'

    class Merged(Left, Right, metaclass=CountedMeta):
      pass

    compiled = sorted(asked)
    del asked[:]
    space = Merged.__namespace__
    for name in ('shared', 'other'):
      found = space._getInheritedSpaces(name)
      self.assertEqual(found[:2],
                       [Left.__namespace__, Right.__namespace__])
    self.assertEqual(compiled, sorted(asked))
    self.assertEqual(Merged().shared(1), 'Left')
    self.assertEqual(Merged().shared('s'), 'Right')
    self.assertEqual(Merged().other(1), 'Left other')
    self.assertEqual(Merged().other('s'), 'Right other')

  def test_bases_looked_at_anew_once_the_class_is_made(self) -> None:
    class Base(BaseObject):
      @overload(int)
      def f(self, n: int) -> str:
        return 'int'

    class Sub(Base):
      @overload(str)
      def f(self, text: str) -> str:
        return 'str'

    space = Sub.__namespace__
    self.assertEqual(Sub().f(1), 'int')
    self.assertEqual(Sub().f('s'), 'str')
    self.assertEqual(len(space.collectOverloads('f')), 2)
    Base.f = 'plain'
    self.assertEqual(len(space.collectOverloads('f')), 1)

  def test_every_name_has_its_turn(self) -> None:
    class Left(BaseObject):
      @overload(int)
      def alone(self, n: int) -> str:
        return 'Left alone'

      @overload(int)
      def shared(self, n: int) -> str:
        return 'Left shared'

    class Right(BaseObject):
      @overload(str)
      def shared(self, text: str) -> str:
        return 'Right shared'

    class Merged(Left, Right):
      pass

    class Plain(Left, Right):
      def alone(self, *args) -> str:
        return 'Plain alone'

    self._assertInherits(Merged, Left, 'alone')
    self.assertEqual(Merged().alone(1), 'Left alone')
    self.assertEqual(Plain().alone('s'), 'Plain alone')
    for cls in (Merged, Plain):
      with self.subTest(cls=cls.__name__):
        self.assertIsInstance(cls.__dict__['shared'], Dispatcher)
        self.assertEqual(cls().shared(1), 'Left shared')
        self.assertEqual(cls().shared('s'), 'Right shared')

  def test_kinds_past_a_class_declaring_nothing(self) -> None:
    class Low(Quiet):
      @classmethod
      @overload(str)
      def make(cls, text: str) -> tuple:
        return 'Low make', cls

    self.assertIsInstance(Low.__dict__['make'], Dispatcher)
    self.assertIs(Low.__dict__['make'].getMethodKind(), classmethod)
    for reached in (Low, Low()):
      with self.subTest(reached=str(reached)):
        self.assertEqual(reached.make(1), ('make', Low))
        self.assertEqual(reached.make('s'), ('Low make', Low))

  def test_one_branch_declaring(self) -> None:
    class First(Loud, Quiet):
      pass

    class Second(Quiet, Loud):
      pass

    class Mixin:
      def sing(self) -> str:
        return 'la'

    class Mixed(Mixin, Loud):
      pass

    self.assertEqual(Mixed().sing(), 'la')
    for cls in (First, Second, Mixed):
      with self.subTest(cls=cls.__name__):
        self._assertInherits(cls, Loud, 'draw')
        self.assertEqual(cls().draw('s')[0], 'Loud str')
        self.assertEqual(cls().draw(1)[0], 'Canvas int')

  def test_plain_definition_on_a_branch(self) -> None:
    class PlainFirst(Still, Loud):
      pass

    class PlainSecond(Loud, Still):
      pass

    class Mixin:
      def draw(self, *args) -> str:
        return 'mixin'

    class Behind(Canvas, Mixin):
      pass

    class Ahead(Mixin, Canvas):
      pass

    self.assertNotIn('draw', PlainFirst.__dict__)
    self.assertEqual(PlainFirst().draw('s')[0], 'Still plain')
    self.assertEqual(PlainSecond().draw('s')[0], 'Loud str')
    self.assertEqual(PlainSecond().draw(1)[0], 'Canvas int')
    self._assertRefused(PlainSecond().draw, PlainSecond, [])
    self.assertEqual(Behind().draw(1)[0], 'Canvas int')
    self._assertRefused(Behind().draw, Behind, 's')
    self.assertEqual(Ahead().draw(1), 'mixin')

  def test_dispatcher_taken_off_the_base(self) -> None:
    class Base(BaseObject):
      @overload(int)
      def f(self, n: int) -> str:
        return 'int'

    class Before(Base):
      pass

    del Base.f

    class After(Base):
      pass

    self.assertFalse(hasattr(Before, 'f'))
    self.assertIsInstance(After.__dict__['f'], Dispatcher)
    self.assertEqual(After().f(1), 'int')

  def test_reflected_operator_as_in_python(self) -> None:
    class Vector(BaseObject):
      @overload(THIS)
      def __add__(self, other: Vector) -> tuple:
        return 'add', type(self)

      @overload(THIS)
      def __radd__(self, other: Vector) -> tuple:
        return 'radd', type(self)

    class Same(Vector):
      pass

    class Changed(Vector):
      @overload(Vector)
      def __radd__(self, other: Vector) -> tuple:
        return 'radd in Changed', type(self)

    class PlainVector:
      def __add__(self, other: PlainVector) -> tuple:
        return 'add', type(self)

      def __radd__(self, other: PlainVector) -> tuple:
        return 'radd', type(self)

    class PlainSame(PlainVector):
      pass

    self.assertEqual(PlainVector() + PlainSame(), ('add', PlainVector))
    self.assertEqual(1 + PlainSame(), ('radd', PlainSame))
    self.assertEqual(Vector() + Same(), ('add', Vector))
    self.assertEqual(Same().__radd__(Vector()), ('radd', Same))
    self.assertEqual(Same() + Vector(), ('add', Same))
    self.assertEqual(Vector() + Changed(), ('radd in Changed', Changed))

  def test_equality_and_hash_stay_in_the_class(self) -> None:
    class Keyed(BaseObject):
      @overload(int)
      def __eq__(self, n: int) -> bool:
        return n == 7

      @overload()
      def __hash__(self) -> int:
        return 7

    class Below(Keyed):
      pass

    for name in ('__eq__', '__hash__'):
      with self.subTest(name=name):
        self.assertIsInstance(Below.__dict__[name], Dispatcher)
        self.assertIs(Below.__dict__[name].getFieldOwner(), Below)
        self.assertIs(Keyed.__dict__[name].getFieldOwner(), Keyed)
    self.assertEqual(hash(Below()), 7)
    self.assertTrue(Below() == 7)

  def test_hash_of_a_branch(self) -> None:
    class Root(BaseObject):
      @overload(int)
      def __eq__(self, n: int) -> bool:
        return True

      def __hash__(self) -> int:
        return 1

    class Left(Root):
      pass

    class Right(Root):
      def __hash__(self) -> int:
        return 2

    class Tip(Left, Right):
      pass

    class PlainRoot:
      def __eq__(self, other: object) -> bool:
        return True

      def __hash__(self) -> int:
        return 1

    class PlainLeft(PlainRoot):
      pass

    class PlainRight(PlainRoot):
      def __hash__(self) -> int:
        return 2

    class PlainTip(PlainLeft, PlainRight):
      pass

    self.assertEqual(hash(PlainTip()), 2)
    self.assertEqual(hash(Tip()), 2)
    self.assertEqual(hash(PlainLeft()), 1)
    self.assertEqual(hash(Left()), 1)
    self.assertTrue(PlainTip() == 1)
    self.assertTrue(Tip() == 1)

  def test_namespace_gathering_its_own_way(self) -> None:
    def handed(self, *args) -> tuple:
      return 'handed', type(self)

    class HandSpace(BaseSpace):
      def collectFallback(self, name: str) -> Callable:
        return handed

    class FinalSpace(BaseSpace):
      def collectFinalizer(self, name: str) -> Callable:
        return lambda *args: seen.append(self.getClassName())

    seen = []
    for space, answer in ((HandSpace, 'handed'), (FinalSpace, 'int')):
      class OwnMeta(BaseMeta):
        @classmethod
        def __prepare__(mcls, name_: str, bases_: tuple, **kw) -> BaseSpace:
          return space(mcls, name_, bases_, **kw)

      class Top(metaclass=OwnMeta):
        @overload(int)
        def f(self, n: int) -> tuple:
          return 'int', type(self)

      class Low(Top):
        pass

      with self.subTest(space=space.__name__):
        self.assertIsInstance(Low.__dict__['f'], Dispatcher)
        value = 's' if answer == 'handed' else 1
        self.assertEqual(Low().f(value), (answer, Low))
    self.assertEqual(seen, ['Low'])

  def test_class_made_later(self) -> None:
    class Waiter(BaseObject):
      @overload(BaseMeta.WAIT['InheritedLate'])
      def take(self, item: object) -> str:
        return 'taken'

    class Below(Waiter):
      pass

    self._assertInherits(Below, Waiter, 'take')
    self.assertEqual(Below.getWaitingAt('take'), ('InheritedLate',))

    class InheritedLate(Below):
      pass

    self._assertInherits(InheritedLate, Waiter, 'take')
    for cls in (Waiter, Below, InheritedLate):
      with self.subTest(cls=cls.__name__):
        self.assertEqual(cls().take(InheritedLate()), 'taken')
        self.assertEqual(cls.getWaitingAt('take'), ())

  def test_abstract_overload(self) -> None:
    class Source(ABCObject):
      @overload(int)
      @abstract
      def data(self, n: int) -> str:
        """Every source has data."""

    class Bare(Source):
      pass

    class Row(Bare):
      @overload(int)
      def data(self, n: int) -> str:
        return 'int'

    class Below(Row):
      pass

    self._assertInherits(Bare, Source, 'data')
    with self.assertRaises(MissingImplementation) as context:
      Bare()
    self.assertIs(context.exception.cls, Bare)
    self.assertEqual(context.exception.names, ('data(int)',))
    self.assertIn('data(int)', str(context.exception))
    self._assertInherits(Below, Row, 'data')
    self.assertEqual(Below().data(1), 'int')
