"""
TestCallMemory tests what a dispatcher remembers of the calls it answered.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

import gc
import weakref
from collections.abc import Iterable
from typing import Any

from worktoy.core.sentinels import METACALL
from worktoy.dispatch import overload
from worktoy.dispatch._call_memory import _CallMemory
from worktoy.mcls import BaseObject
from worktoy.waitaminute.dispatch import DispatchException
from . import DispatchTest


class Animal(BaseObject):
  """The class the overloads name."""


class Dog(Animal):
  """A class based on it, which no overload names."""


class Vet(BaseObject):
  """Treats animals and numbers."""

  @overload(Animal)
  def treat(self, patient: Animal) -> str:
    return 'animal'

  @overload(Animal, object)
  def treat(self, patient: Animal, other: object) -> str:
    return 'animal and more'

  @overload(float)
  def treat(self, weight: float) -> tuple:
    return 'weight', weight

  @overload.fallback
  def treat(self, *args, **kwargs) -> tuple:
    return 'fallback', args, kwargs


class TestCallMemory(DispatchTest):
  """
  A call passing exactly the declared classes is found by one lookup. One
  passing a subclass is searched for, and the search ends the same way for
  every object of that class, so its answer is remembered and the next
  such call is found by one lookup as well. An answer that rests on more
  than the classes of the arguments must never be remembered, and one that
  a changed class makes wrong must be forgotten.
  """

  @staticmethod
  def _memoryOf(cls: type, name: str = 'treat') -> _CallMemory:
    dispatcher = cls.__dict__[name]
    dispatcher._getCachedFunction()
    return dispatcher.__call_memory__

  def _searches(self, cls: type, name: str = 'treat') -> list:
    """Note the searches of the dispatcher of 'cls' from here on."""
    memory = self._memoryOf(cls, name)
    memory.forget()
    noted = []
    noteHit, noteMiss = memory.noteHit, memory.noteMiss

    def watchHit(args: tuple, func: Any) -> None:
      noted.append(args)
      noteHit(args, func)

    def watchMiss(args: tuple) -> None:
      noted.append(args)
      noteMiss(args)

    memory.noteHit, memory.noteMiss = watchHit, watchMiss
    self.addCleanup(vars(memory).pop, 'noteHit', None)
    self.addCleanup(vars(memory).pop, 'noteMiss', None)
    return noted

  def test_subclass_searched_for_once(self) -> None:
    vet, first, second = Vet(), Dog(), Dog()
    vet.treat(first)
    searched = self._searches(Vet)
    self.assertEqual(vet.treat(first), 'animal')
    self.assertEqual(vet.treat(second), 'animal')
    self.assertEqual(Vet().treat(second), 'animal')
    self.assertEqual(searched, [(first,)])
    self.assertEqual(vet.treat(first, 1), 'animal and more')
    self.assertEqual(vet.treat(second, 2), 'animal and more')
    self.assertEqual(searched, [(first,), (first, 1)])

  def test_declared_class_never_searched_for(self) -> None:
    vet = Vet()
    vet.treat(1.)
    searched = self._searches(Vet)
    self.assertEqual(vet.treat(Animal()), 'animal')
    self.assertEqual(vet.treat(2.5), ('weight', 2.5))
    self.assertEqual(searched, [])

  def test_cast_decided_by_the_value(self) -> None:
    vet = Vet()
    self.assertEqual(vet.treat(3), ('weight', 3.))
    self.assertIs(type(vet.treat(4)[1]), float)
    searched = self._searches(Vet)
    self.assertEqual([vet.treat(n) for n in (6, 7, 8)],
                     [('weight', 6.), ('weight', 7.), ('weight', 8.)])
    self.assertEqual(searched, [(6,)])
    huge = 2 ** 53 + 1
    self.assertEqual(vet.treat(huge), ('fallback', (huge,), {}))
    self.assertEqual(vet.treat(5), ('weight', 5.))

  def test_keywords_pass_on(self) -> None:
    class Kennel(BaseObject):
      @overload(Animal)
      def take(self, dog: Animal, **kwargs) -> dict:
        return kwargs

    kennel = Kennel()
    for _ in range(3):
      self.assertEqual(kennel.take(Dog(), days=2), dict(days=2))
      self.assertEqual(kennel.take(Dog()), dict())
      answer = Vet().treat('a', b=1)
      self.assertEqual(answer, ('fallback', ('a',), dict(b=1)))

  def test_nearer_class_still_first(self) -> None:
    class Zoo(Vet):
      @overload(object)
      def treat(self, anything: object) -> str:
        return 'zoo'

    zoo = Zoo()
    for _ in range(3):
      self.assertEqual(zoo.treat(Animal()), 'zoo')
      self.assertEqual(zoo.treat(Dog()), 'zoo')
      self.assertEqual(zoo.treat(Dog(), 1), 'animal and more')
      self.assertEqual(Vet().treat(Dog()), 'animal')

  def test_bases_changed(self) -> None:
    class Cat(Animal):
      pass

    class Plant(BaseObject):
      pass

    vet, cat = Vet(), Cat()
    self.assertEqual(vet.treat(cat), 'animal')
    self.assertEqual(vet.treat(cat), 'animal')
    bound = vet.treat
    Cat.__bases__ = (Plant,)
    self.assertEqual(vet.treat(cat), ('fallback', (cat,), {}))
    self.assertEqual(bound(cat), ('fallback', (cat,), {}))
    Cat.__bases__ = (Animal,)
    self.assertEqual(vet.treat(cat), 'animal')
    self.assertEqual(bound(cat), 'animal')

  def test_instance_check_written_later(self) -> None:
    class Guest(BaseObject):
      pass

    class Friend(Guest):
      pass

    class Host(BaseObject):
      @overload(Guest)
      def greet(self, guest: Guest) -> str:
        return 'hello'

      @overload.fallback
      def greet(self, *args) -> str:
        return 'who is there'

    host, friend = Host(), Friend()
    self.assertEqual([host.greet(friend), host.greet(friend)], ['hello'] * 2)
    Guest.__class_instancecheck__ = classmethod(lambda cls, obj: False)
    self.assertEqual(host.greet(friend), 'who is there')
    self.assertEqual(host.greet(friend), 'who is there')
    del Guest.__class_instancecheck__
    self.assertEqual([host.greet(friend), host.greet(friend)], ['hello'] * 2)

  def test_instance_check_uncovered(self) -> None:
    class Strict(BaseObject):
      @classmethod
      def __class_instancecheck__(cls, obj: Any) -> bool:
        return False

    class Loose(Strict):
      __class_instancecheck__ = METACALL

    class Kid(Loose):
      pass

    class Door(BaseObject):
      @overload(Loose)
      def open(self, guest: Loose) -> str:
        return 'open'

      @overload.fallback
      def open(self, *args) -> str:
        return 'closed'

    door, kid = Door(), Kid()
    self.assertEqual([door.open(kid), door.open(kid)], ['open'] * 2)
    del Loose.__class_instancecheck__
    self.assertEqual([door.open(kid), door.open(kid)], ['closed'] * 2)

  def test_equal_arguments_in_another_order(self) -> None:
    class Mixer(BaseObject):
      @overload.flex(int, float, str, bytes)
      def mix(self, *args) -> tuple:
        return args

    mixer = Mixer()
    for first, second in ((1., 1), (2.5, 3), (4., 4)):
      mixed = mixer.mix(first, second, 'a', b'b')
      self.assertEqual([type(arg) for arg in mixed],
                       [int, float, str, bytes])
      self.assertEqual(mixed, (second, first, 'a', b'b'))

  def test_instance_check_of_the_declared_class(self) -> None:
    class Odd(BaseObject):
      @classmethod
      def __class_instancecheck__(cls, obj: Any) -> bool:
        return isinstance(obj, int) and obj % 2 == 1

    class Sorter(BaseObject):
      @overload(Odd)
      def sort(self, n: int) -> str:
        return 'odd'

      @overload(int)
      def sort(self, n: int) -> str:
        return 'int'

      @overload(object)
      def sort(self, n: object) -> str:
        return 'object'

    class Whole(int):
      """An 'int' no overload names."""

    sorter = Sorter()
    for _ in range(2):
      self.assertEqual(sorter.sort(Whole(3)), 'odd')
      self.assertEqual(sorter.sort(Whole(4)), 'int')
      self.assertEqual(sorter.sort('a'), 'object')

  def test_abstract_base_class_of_python(self) -> None:
    class Later:
      """Registered as an 'Iterable' after the first call."""

    class Reader(BaseObject):
      @overload(Iterable)
      def read(self, items: Iterable) -> str:
        return 'iterable'

      @overload(object)
      def read(self, item: object) -> str:
        return 'object'

    reader = Reader()
    self.assertEqual([reader.read(Later()) for _ in range(2)],
                     ['object'] * 2)
    self.assertEqual([reader.read([1]) for _ in range(2)], ['iterable'] * 2)
    Iterable.register(Later)
    self.assertEqual(reader.read(Later()), 'iterable')

  def test_metaclass_with_an_instance_check(self) -> None:
    class PickyMeta(type):
      def __instancecheck__(cls, obj: Any) -> bool:
        return getattr(obj, 'picked', False)

    class Picked(metaclass=PickyMeta):
      pass

    class Thing:
      def __init__(self, picked: bool) -> None:
        self.picked = picked

    class Picker(BaseObject):
      @overload(Picked)
      def pick(self, thing: object) -> str:
        return 'picked'

      @overload(object)
      def pick(self, thing: object) -> str:
        return 'left'

    picker = Picker()
    for picked, answer in ((True, 'picked'), (False, 'left')) * 2:
      self.assertEqual(picker.pick(Thing(picked)), answer)

  def test_object_passing_for_another(self) -> None:
    class Mask:
      def __init__(self, inner: object) -> None:
        self.inner = inner

      @property
      def __class__(self) -> type:
        return type(self.inner)

    class Veil:
      def __init__(self, inner: object) -> None:
        self.__dict__['inner'] = inner

      def __getattribute__(self, key: str) -> Any:
        if key == '__class__':
          return type(object.__getattribute__(self, 'inner'))
        return object.__getattribute__(self, key)

    class ThinMask(Mask):
      """Inherits what it answers."""

    class ThinVeil(Veil):
      """Inherits how it answers."""

    dog = Dog()
    vet = Vet()
    for wrap in (Mask, Veil, ThinMask, ThinVeil, weakref.proxy):
      with self.subTest(wrap=wrap.__name__):
        for _ in range(2):
          self.assertEqual(vet.treat(wrap(dog)), 'animal')

    class Sorter(BaseObject):
      @overload(Animal)
      def sort(self, patient: Animal) -> str:
        return 'animal'

      @overload(object)
      def sort(self, thing: object) -> str:
        return 'thing'

    sorter = Sorter()
    for wrap in (Mask, Veil, ThinMask, ThinVeil):
      with self.subTest(wrap=wrap.__name__):
        #  The first passes for one of its own class, as any object does.
        honest = wrap(None)
        honest.__dict__['inner'] = honest
        self.assertIs(honest.__class__, wrap)
        for _ in range(2):
          self.assertEqual(sorter.sort(honest), 'thing')
          self.assertEqual(sorter.sort(wrap(dog)), 'animal')
    self.assertEqual(vet.treat(weakref.proxy(dog)), 'animal')
    self.assertEqual(vet.treat(weakref.proxy(vet))[0], 'fallback')
    self.assertEqual(vet.treat(weakref.proxy(dog)), 'animal')

  def test_classes_as_arguments(self) -> None:
    class Shelf(BaseObject):
      @overload(type)
      def put(self, cls: type) -> str:
        return cls.__name__

    shelf = Shelf()
    self.assertEqual(shelf.put(Dog), 'Dog')
    searched = self._searches(Shelf, 'put')
    self.assertEqual([shelf.put(Dog), shelf.put(Vet), shelf.put(int)],
                     ['Dog', 'Vet', 'int'])
    self.assertEqual(searched, [(Dog,)])

  def test_class_gone_is_forgotten(self) -> None:
    vet = Vet()
    memory = self._memoryOf(Vet)
    memory.forget()
    before = len(memory.known)

    class Brief(Animal):
      pass

    self.assertEqual(vet.treat(Brief()), 'animal')
    self.assertEqual(len(memory.known), before + 1)
    gone = weakref.ref(Brief)
    del Brief
    gc.collect()
    self.assertIsNone(gone())
    self.assertEqual(len(memory.known), before)
    self.assertEqual(vet.treat(Animal()), 'animal')

  def test_room_for_so_many_classes(self) -> None:
    vet = Vet()
    vet.treat(Dog())
    memory = self._memoryOf(Vet)
    memory.forget()
    memory.room = 2
    self.addCleanup(vars(memory).pop, 'room', None)
    kinds = [type(Animal)('Kind%d' % i, (Animal,), {}) for i in range(5)]
    before = len(memory.known)
    for kind in kinds * 2:
      self.assertEqual(vet.treat(kind()), 'animal')
      self.assertEqual(vet.treat(kind(), kind()), 'animal and more')
    self.assertEqual(len(memory.known) - before, 2)
    memory.forget()
    self.assertEqual(len(memory.known), before)
    del memory.room
    self.assertEqual(memory.room, 512)
    filler = [('filler', i) for i in range(512)]
    memory.known.update(dict.fromkeys(filler))
    memory.missed.update(filler)
    self.assertEqual(vet.treat(kinds[0]()), 'animal')
    self.assertEqual(vet.treat(1), ('weight', 1.))
    self.assertEqual(len(memory.known), before + 512)
    self.assertEqual(len(memory.missed), 512)
    memory.forget()
    memory.room = 2
    for value in (1, True, 2.5):
      self.assertEqual(vet.treat(value)[0], 'weight')
    self.assertEqual(len(memory.missed), 2)
    for value in ('a', b'a', None):
      self.assertEqual(vet.treat(value)[0], 'fallback')
    self.assertEqual(len(memory.missed), 2)

  def test_finalizer_after_every_call(self) -> None:
    ran = []

    class Clinic(BaseObject):
      @overload(Animal)
      def visit(self, patient: Animal, **kwargs) -> str:
        if kwargs:
          raise ValueError('kept waiting')
        return 'seen'

      @overload.finalize
      def visit(self, *args, **kwargs) -> None:
        ran.append((args, kwargs))

    clinic, dog = Clinic(), Dog()
    for _ in range(3):
      self.assertEqual(clinic.visit(dog), 'seen')
    with self.assertRaises(ValueError) as context:
      clinic.visit(dog, late=True)
    self.assertEqual(str(context.exception), 'kept waiting')
    with self.assertRaises(DispatchException) as context:
      clinic.visit()
    self.assertIs(context.exception.dispatch, Clinic.__dict__['visit'])
    self.assertEqual(context.exception.posArgs, ())
    self.assertEqual(context.exception.keyArgs, {})
    self.assertIn("'Clinic.visit'", str(context.exception))
    self.assertEqual(ran, [((dog,), {})] * 3 + [
      ((dog,), dict(late=True)),
      ((), {}),
    ])
    del ran[:]
    with self.assertRaises(TypeError) as context:
      Clinic.visit()
    self.assertIn('Clinic.visit() missing 1 required positional argument',
                  str(context.exception))
    self.assertEqual(ran, [])

  def test_bound_to_the_class_without_an_owner(self) -> None:
    class Shelter(BaseObject):
      @classmethod
      @overload(Animal)
      def take(cls, guest: Animal) -> type:
        return cls

    dispatcher = Shelter.__dict__['take']
    shelter = Shelter()
    self.assertIs(dispatcher.__get__(shelter, None)(Dog()), Shelter)
    self.assertIs(dispatcher.__get__(None, Shelter)(Dog()), Shelter)

  def test_called_with_nothing(self) -> None:
    with self.assertRaises(TypeError) as context:
      Vet.treat()
    self.assertIn('Vet.treat() missing 1 required positional argument',
                  str(context.exception))
