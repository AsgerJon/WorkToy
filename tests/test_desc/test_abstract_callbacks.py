"""
TestAbstractCallbacks tests the notification decorators of
'BaseDescriptor' from 'worktoy.desc' over a method declared abstract.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from typing import TYPE_CHECKING

from worktoy.core.sentinels import THIS
from worktoy.desc import AttriBox
from worktoy.dispatch import abstract
from worktoy.mcls import ABCObject
from worktoy.waitaminute.desc import NamelessCallback
from worktoy.waitaminute.meta import MissingImplementation
from worktoy.waitaminute.meta import WrongImplementation
from . import DescTest, makeBlank, makeStacks

if TYPE_CHECKING:  # pragma: no cover, no mutate
  from typing import Optional


class TestAbstractCallbacks(DescTest):
  """
  An abstract class may hold a descriptor and leave what happens at its
  accesses to its subclasses, so a notification decorator must take a
  method declared with '@abstract', written above it or below it, of any
  kind. The tests pin every order of the three decorators for the seven
  notifications, what the class still lacks, the call of what a subclass
  writes, a private name, the refusals that must stay, and a 'setName'
  callback, which is called while the class is still abstract.
  """

  __valued_roles__ = ('onGet', 'preSet', 'onSet')
  __bare_roles__ = ('preGet', 'preDelete', 'onDelete')
  __kind_labels__ = (
    (None, 'react'),
    (classmethod, 'classmethod react'),
    (staticmethod, 'staticmethod react'),
  )

  def _eachStack(self, role: str, valued: bool) -> list:
    out = []
    for kind, label in self.__kind_labels__:
      for index in range(2 if kind is None else 6):
        out.append((role, valued, kind, label, index))
    return out

  def _makeModel(
      self,
      role: str,
      valued: bool,
      kind: Optional[type],
      index: int,
  ) -> type:
    func = makeBlank(kind, valued)

    class Model(ABCObject):
      x = AttriBox[int](0)
      react = makeStacks(kind, getattr(x, role))[index](func)

    return Model

  @staticmethod
  def _makeWritten(
      Model: type,
      kind: Optional[type],
      valued: bool,
      log: list,
  ) -> type:
    if kind is staticmethod and valued:
      def react(value: int) -> None:
        log.append((None, value))
    elif kind is staticmethod:
      def react() -> None:
        log.append((None,))
    elif valued:
      def react(self, value: int) -> None:
        log.append((self, value))
    else:
      def react(self) -> None:
        log.append((self,))
    body = {'react': react if kind is None else kind(react)}
    return type(Model)('Written', (Model,), body)

  def test_every_order_is_abstract(self) -> None:
    cases = []
    for role in self.__valued_roles__:
      cases.extend(self._eachStack(role, True))
    for role in self.__bare_roles__:
      cases.extend(self._eachStack(role, False))
    for role, valued, kind, label, index in cases:
      with self.subTest(role=role, kind=kind, index=index):
        Model = self._makeModel(role, valued, kind, index)
        self.assertEqual(Model.__missing_implementations__, (label,))
        box = Model.__dict__['x']
        getter = '_get%s%sKeys' % (role[0].upper(), role[1:])
        self.assertEqual(getattr(box, getter)(), ('react',))
        with self.assertRaises(MissingImplementation) as context:
          Model()
        self.assertIs(context.exception.cls, Model)
        self.assertEqual(context.exception.names, (label,))
        self.assertIn("'%s'" % label, str(context.exception))

  def test_record_returned_as_it_came(self) -> None:
    box = AttriBox[int](0)
    record = abstract(makeBlank(None, True))
    self.assertIs(box.onSet(record), record)
    layered = classmethod(record)
    self.assertIs(box.onGet(layered), layered)

  def test_written_callback_is_called(self) -> None:
    for role in ('onGet', 'preSet', 'onSet', 'preGet', 'onDelete'):
      valued = True if role in self.__valued_roles__ else False
      for _, __, kind, ___, index in self._eachStack(role, valued):
        with self.subTest(role=role, kind=kind, index=index):
          log = []
          Model = self._makeModel(role, valued, kind, index)
          Written = self._makeWritten(Model, kind, valued, log)
          written = Written()
          if role in ('preSet', 'onSet'):
            written.x = 7
          elif role == 'onDelete':
            del written.x
          else:
            _ = written.x
          value = {'onGet': (0,), 'preSet': (7,), 'onSet': (7,)}
          expected = value[role] if valued else ()
          receiver = {None: written, classmethod: Written}
          receiver[staticmethod] = None
          self.assertEqual(log, [(receiver[kind], *expected)])

  def test_written_wrongly(self) -> None:
    Model = self._makeModel('onSet', True, None, 1)
    with self.assertRaises(WrongImplementation) as context:
      class Wrong(Model):
        def react(self) -> None: ...
    self.assertEqual(context.exception.className, 'Wrong')
    self.assertEqual(context.exception.name, 'react')
    self.assertEqual(context.exception.declared,
                     'a method taking 1 by position')
    self.assertEqual(context.exception.written,
                     'a method taking 0 by position')
    self.assertIn("'react' wrongly", str(context.exception))

  def test_two_descriptors_one_callback(self) -> None:
    log = []

    class Model(ABCObject):
      x = AttriBox[int](0)
      y = AttriBox[int](0)

      @x.onSet
      @abstract
      @y.onSet
      def _react(self, value: int) -> None: ...

    class Written(Model):
      def _react(self, value: int) -> None:
        log.append(value)

    written = Written()
    written.x = 1
    written.y = 2
    self.assertEqual(log, [1, 2])

  def test_private_name_mangled(self) -> None:
    class Above(ABCObject):
      x = AttriBox[int](0)

      @x.onSet
      @abstract
      def __react(self, value: int) -> None: ...

    class Below(ABCObject):
      x = AttriBox[int](0)

      @abstract
      @x.onSet
      def __react(self, value: int) -> None: ...

    self.assertEqual(Above.__dict__['x']._getOnSetKeys(),
                     ('_Above__react',))
    self.assertEqual(Above.__missing_implementations__, ('_Above__react',))
    self.assertEqual(Below.__dict__['x']._getOnSetKeys(),
                     ('_Below__react',))
    self.assertEqual(Below.__missing_implementations__, ('_Below__react',))

  def test_nameless_record_refused(self) -> None:
    box = AttriBox[int](0)
    record = abstract(lambda self, value: None)
    with self.assertRaises(NamelessCallback) as context:
      box.onSet(record)
    self.assertIs(context.exception.desc, box)
    self.assertEqual(context.exception.role, 'onSet')
    self.assertIs(context.exception.callback, record)
    self.assertIn("received '<lambda>'", str(context.exception))
    self.assertEqual(box._getOnSetKeys(), ())

  def test_abstract_needs_an_abstract_class(self) -> None:
    for index in (0, 1):
      with self.subTest(index=index):
        box = AttriBox[int](0)
        func = makeBlank(None, True)
        record = makeStacks(None, box.onSet)[index](func)
        with self.assertRaises((TypeError, RuntimeError)) as context:
          class Plain:
            x = box
            react = record
        exception = context.exception.__cause__ or context.exception
        self.assertIsInstance(exception, TypeError)
        self.assertIn("declares 'react' abstract", str(exception))

  def test_set_name_callback_while_abstract(self) -> None:
    for kind, label in self.__kind_labels__:
      for index in range(2 if kind is None else 6):
        with self.subTest(kind=kind, index=index):
          Model = self._makeModel('setName', True, kind, index)
          self.assertEqual(Model.__missing_implementations__, (label,))
          log = []
          #  A clone placed on the subclass calls what the subclass wrote.

          def react(self, value: int) -> None:
            log.append((self, value))

          if kind is staticmethod:
            def react(value: int) -> None:
              log.append((None, value))

          def watch(self, value: int) -> None:
            """Registered through 'THIS', which takes the clone."""

          written = react if kind is None else kind(react)
          body = {'react': written, 'watch': THIS[Model].x.onSet(watch)}
          Written = type(Model)('Written', (Model,), body)
          receiver = None if kind is staticmethod else Written
          self.assertEqual(log, [(receiver, Written.__dict__['x'])])
