"""
TestAbstractAccessors tests the accessor decorators of 'Field' from
'worktoy.desc' over a method declared abstract.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from worktoy.desc import Field
from worktoy.dispatch import abstract
from worktoy.mcls import ABCObject
from . import DescTest, makeBlank, makeStacks


class TestAbstractAccessors(DescTest):
  """
  An abstract class may declare an attribute and leave its getter, setter
  and deleter to its subclasses, so 'GET', 'SET' and 'DELETE' must take a
  method declared with '@abstract', written above them or below them, of
  any kind. The tests pin every order of the decorators, what the class
  still lacks, and the three accesses through what a subclass writes.
  """

  def test_every_order_is_abstract(self) -> None:
    labels = (
      (None, 'react'),
      (classmethod, 'classmethod react'),
      (staticmethod, 'staticmethod react'),
    )
    for role, valued in (('GET', False), ('SET', True), ('DELETE', False)):
      for kind, label in labels:
        for index in range(2 if kind is None else 6):
          with self.subTest(role=role, kind=kind, index=index):
            func = makeBlank(kind, valued)

            class Model(ABCObject):
              f = Field()
              react = makeStacks(kind, getattr(f, role))[index](func)

            self.assertEqual(Model.__missing_implementations__, (label,))
            field = Model.__dict__['f']
            keys = {
              'GET': (field.__get_key__,),
              'SET': field._getSetterKeys(),
              'DELETE': field._getDeleterKeys(),
            }
            self.assertEqual(keys[role], ('react',))

  def test_accesses_through_what_a_subclass_writes(self) -> None:
    class Model(ABCObject):
      f = Field()

      @f.GET
      @abstract
      def _getF(self) -> int: ...

      @abstract
      @f.SET
      def _setF(self, value: int) -> None: ...

      @f.DELETE
      @abstract
      def _delF(self) -> None: ...

    self.assertEqual(Model.__missing_implementations__,
                     ('_getF', '_setF', '_delF'))

    class Written(Model):
      store = 1

      def _getF(self) -> int:
        return self.store

      def _setF(self, value: int) -> None:
        self.store = value

      def _delF(self) -> None:
        self.store = -1

    written = Written()
    self.assertEqual(written.f, 1)
    written.f = 5
    self.assertEqual(written.f, 5)
    del written.f
    self.assertEqual(written.f, -1)
