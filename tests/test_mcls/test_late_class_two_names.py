"""
TestLateClassTwoNames tests a class body that writes both a name and a
longer one ending in it in 'WAIT'.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from typing import Callable

from worktoy.core.sentinels import ARGS
from worktoy.dispatch import overload
from worktoy.mcls import BaseMeta, BaseObject
from worktoy.waitaminute.meta import LateNameConflict
from . import MclsTest

WAIT = BaseMeta.WAIT


def func(*args) -> str:
  return 'func'


def make(name: str, module: str) -> type:
  """A class of 'BaseMeta' named 'name', made as in the file 'module'."""
  return BaseMeta(name, (BaseObject,), {'__module__': module})


class TestLateClassTwoNames(MclsTest):
  """
  'WAIT['Mercedes']' and 'WAIT['cars.Mercedes']' may be one class, and
  nobody can tell before it is made. A class body names a class made later
  one way, so the second of the two fails at its line, whichever comes
  first and whichever methods they stand at. A body that means two classes
  writes the package of each, 'cars.Mercedes' and 'toys.Mercedes', of
  which neither is the end of the other. Where the class is made already,
  both names give that very class, and nothing is in doubt.
  """

  def assertConflict(self, first: str, second: str, body: Callable) -> None:
    """The body binds with 'first' and then with 'second', and only the
    line of the second fails."""
    lines = []
    with self.assertRaises(LateNameConflict) as context:
      body(lines)
    exception = context.exception
    self.assertEqual(lines, ['first'])
    self.assertEqual(exception.className, 'Garage')
    self.assertEqual(exception.firstName, first)
    self.assertEqual(exception.newName, second)
    self.assertIsInstance(exception, SyntaxError)
    self.assertEqual(exception.msg, str(exception))
    self.assertEqual(repr(exception), str(exception))
    for word in ('Garage', first, second):
      self.assertIn("'%s'" % word, str(exception))

  def _pair(self, first: str, second: str) -> None:
    def body(lines: list) -> None:
      class Garage(BaseObject):
        park = overload(WAIT[first])(func)
        lines.append('first')
        wash = overload(WAIT[second])(func)
        lines.append('second')  # pragma: no cover, no mutate

    self.assertConflict(first, second, body)

  def test_in_two_methods(self) -> None:
    self._pair('TwoA', 'cars.TwoA')
    self._pair('cars.TwoA', 'TwoA')

  def test_longer_names(self) -> None:
    self._pair('cars.TwoB', 'german.cars.TwoB')
    self._pair('german.cars.TwoB', 'TwoB')

  def test_in_one_method(self) -> None:
    def body(lines: list) -> None:
      class Garage(BaseObject):
        park = overload(WAIT['TwoC'])(func)
        lines.append('first')
        park = overload(WAIT['cars.TwoC'])(func)
        lines.append('second')  # pragma: no cover, no mutate

    self.assertConflict('TwoC', 'cars.TwoC', body)

  def test_in_every_sort_of_signature(self) -> None:
    short, long = WAIT['TwoD'], WAIT['cars.TwoD']
    sorts = dict(
      concrete=overload(int, long),
      tail=overload(int, ARGS[long]),
      flexible=overload.flex(long, int),
      longFlexible=overload.flex(int, str, long, float),
      stacked=lambda f: overload(int)(overload(long)(f)),
      ofClass=lambda f: classmethod(overload(long)(f)),
      ofClassBelow=lambda f: overload(long)(classmethod(f)),
      static=lambda f: staticmethod(overload(long)(f)),
    )
    for name, decorator in sorts.items():
      def body(lines: list) -> None:
        class Garage(BaseObject):
          park = overload(short)(func)
          lines.append('first')
          wash = decorator(func)
          lines.append('second')  # pragma: no cover, no mutate

      with self.subTest(sort=name):
        self.assertConflict('TwoD', 'cars.TwoD', body)

  def test_in_one_signature(self) -> None:
    def body(lines: list) -> None:
      class Garage(BaseObject):
        lines.append('first')
        swap = overload(WAIT['TwoE'], WAIT['cars.TwoE'])(func)
        lines.append('second')  # pragma: no cover, no mutate

    self.assertConflict('TwoE', 'cars.TwoE', body)

  def test_in_a_dictionary(self) -> None:
    space = dict(
      park=overload(WAIT['TwoF'])(func),
      wash=overload(WAIT['cars.TwoF'])(func),
    )
    with self.assertRaises(LateNameConflict) as context:
      BaseMeta('Garage', (BaseObject,), space)
    self.assertEqual(context.exception.className, 'Garage')
    self.assertEqual(context.exception.firstName, 'TwoF')
    self.assertEqual(context.exception.newName, 'cars.TwoF')
    self.assertIn('cars.TwoF', str(context.exception))

  def test_two_packages(self) -> None:
    class Garage(BaseObject):
      @overload(WAIT['cars.TwoG'])
      def park(self, car: object) -> str:
        return 'car'

      @overload(WAIT['toys.TwoG'])
      def park(self, toy: object) -> str:
        return 'toy'

    car, toy = make('TwoG', 'cars')(), make('TwoG', 'toys')()
    self.assertEqual(Garage().park(car), 'car')
    self.assertEqual(Garage().park(toy), 'toy')

  def test_end_inside_a_word(self) -> None:
    class Garage(BaseObject):
      park = overload(WAIT['cars.TwoH'])(func)
      wash = overload(WAIT['racecars.TwoH'])(func)
      sell = overload(WAIT['BigTwoH'])(func)

    self.assertEqual(Garage.getWaitingAt('wash'), ('racecars.TwoH',))

  def test_one_name_many_times(self) -> None:
    class Garage(BaseObject):
      park = overload(WAIT['cars.TwoI'])(func)
      wash = overload(WAIT['cars.TwoI'], WAIT['cars.TwoI'])(func)
      sell = overload(int, WAIT['cars.TwoI'])(func)

    car = make('TwoI', 'cars')()
    self.assertEqual(Garage().wash(car, car), 'func')

  def test_class_made_before(self) -> None:
    late = WAIT['TwoJ']
    made = make('TwoJ', 'cars')
    self.assertIs(WAIT['cars.TwoJ'], made)

    class Garage(BaseObject):
      park = overload(late)(func)
      wash = overload(WAIT['TwoJ'])(func)
      sell = overload(WAIT['cars.TwoJ'])(func)

    for name in ('park', 'wash', 'sell'):
      self.assertEqual(getattr(Garage(), name)(made()), 'func')

  def test_class_made_in_between(self) -> None:
    class Garage(BaseObject):
      park = overload(WAIT['TwoK'])(func)
      Made = make('TwoK', 'cars')
      wash = overload(WAIT['cars.TwoK'])(func)

    car = Garage.Made()
    self.assertEqual(Garage().park(car), 'func')
    self.assertEqual(Garage().wash(car), 'func')

  def test_read_early_and_settled(self) -> None:
    long = WAIT['cars.TwoL']
    make('TwoL', 'cars')

    class Garage(BaseObject):
      wash = overload(WAIT['other.TwoL'])(func)
      park = overload(long)(func)

    self.assertEqual(Garage.getWaitingAt('park'), ())
    self.assertEqual(Garage.getWaitingAt('wash'), ('other.TwoL',))

  def test_two_bodies(self) -> None:
    class Garage(BaseObject):
      park = overload(WAIT['TwoM'])(func)

      class Office(BaseObject):
        park = overload(WAIT['cars.TwoM'])(func)

      wash = overload(WAIT['TwoM'])(func)

    class Bigger(Garage):
      wash = overload(WAIT['cars.TwoM'], int)(func)

    car = make('TwoM', 'cars')()
    self.assertEqual(Garage.Office().park(car), 'func')
    self.assertEqual(Bigger().park(car), 'func')
    self.assertEqual(Bigger().wash(car, 1), 'func')

  def test_metaclasses_of_one_family(self) -> None:
    class NearMeta(BaseMeta):
      """A metaclass based on 'BaseMeta'."""

    for first, second in ((WAIT, NearMeta.WAIT), (NearMeta.WAIT, WAIT)):
      def body(lines: list) -> None:
        class Garage(BaseObject):
          park = overload(first['TwoN'])(func)
          lines.append('first')
          wash = overload(second['cars.TwoN'])(func)
          lines.append('second')  # pragma: no cover, no mutate

      self.assertConflict('TwoN', 'cars.TwoN', body)

  def test_metaclasses_of_two_families(self) -> None:
    class CarMeta(BaseMeta):
      """One metaclass."""

    class ToyMeta(BaseMeta):
      """Another, not based on the first."""

    class Garage(BaseObject):
      park = overload(CarMeta.WAIT['TwoO'])(func)
      wash = overload(ToyMeta.WAIT['cars.TwoO'])(func)

    self.assertEqual(Garage.getWaitingAt('park'), ('TwoO',))
    self.assertEqual(Garage.getWaitingAt('wash'), ('cars.TwoO',))

  def test_one_name_through_two_metaclasses(self) -> None:
    class NearMeta(BaseMeta):
      """A metaclass based on 'BaseMeta'."""

    def body(lines: list) -> None:
      class Garage(BaseObject):
        park = overload(WAIT['TwoP'])(func)
        sell = overload(NearMeta.WAIT['TwoP'])(func)
        lines.append('first')
        wash = overload(NearMeta.WAIT['cars.TwoP'])(func)
        lines.append('second')  # pragma: no cover, no mutate

    self.assertConflict('TwoP', 'cars.TwoP', body)

  def test_name_written_out_twice(self) -> None:
    class NearMeta(BaseMeta):
      """A metaclass based on 'BaseMeta'."""

    again = ''.join(['cars.', 'TwoR'])
    self.assertIsNot(again, 'cars.TwoR')

    class Garage(BaseObject):
      park = overload(WAIT['cars.TwoR'])(func)
      wash = overload(NearMeta.WAIT[again])(func)

    self.assertEqual(Garage.getWaitingAt('wash'), ('cars.TwoR',))

  def test_conflict_behind_another_family(self) -> None:
    class CarMeta(BaseMeta):
      """One metaclass."""

    class ToyMeta(BaseMeta):
      """Another, not based on the first."""

    for other in ('cars.TwoS', 'TwoS'):
      def body(lines: list) -> None:
        class Garage(BaseObject):
          sell = overload(CarMeta.WAIT[other])(func)
          park = overload(ToyMeta.WAIT['cars.TwoS'])(func)
          lines.append('first')
          wash = overload(ToyMeta.WAIT['TwoS'])(func)
          lines.append('second')  # pragma: no cover, no mutate

      with self.subTest(other=other):
        self.assertConflict('cars.TwoS', 'TwoS', body)

  def test_refused_body_leaves_nothing(self) -> None:
    self._pair('TwoQ', 'cars.TwoQ')

    class Garage(BaseObject):
      park = overload(WAIT['cars.TwoQ'])(func)

    car = make('TwoQ', 'cars')()
    self.assertEqual(Garage().park(car), 'func')
