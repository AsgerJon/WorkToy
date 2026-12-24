"""
TestClassKeywords tests which keywords the class statement of a class of
'worktoy.core' may carry.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from types import new_class

from worktoy.core import MetaType
from worktoy.core.control_flow import ControlFlow
from worktoy.core.sentinels import Sentinel
from . import CoreTest, Keyed


class TestClassKeywords(CoreTest):
  """
  A base takes keywords from the class statements of its subclasses
  through '__init_subclass__', and plain Python lets it call them
  whatever it likes, 'name' among them, the usual keyword of a plugin.
  The methods of a metaclass take the name, the bases and the body of the
  class beside those keywords, so a keyword called as one of them was
  refused before the base was asked. The tests give each of the five to a
  plain class first and then to every kind of class 'worktoy.core'
  builds.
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
        class Made(Keyed, **{key: 'csv'}):
          pass

        self.assertEqual(Made.received, {key: 'csv'})

  def test_class_of_meta_type(self) -> None:
    for key in self.keys:
      with self.subTest(key=key):
        class Made(Keyed, metaclass=MetaType, **{key: 'csv'}):
          pass

        self.assertEqual(Made.received, {key: 'csv'})
        self.assertEqual(Made.__name__, 'Made')

  def test_all_at_once(self) -> None:
    given = {key: key.upper() for key in self.keys}

    class Made(Keyed, metaclass=MetaType, **given):
      pass

    self.assertEqual(Made.received, given)

  def test_base_equal_to_everything(self) -> None:
    class YesMeta(type):
      """Its classes answer every question of equality with 'True'."""

      def __eq__(cls, other: object) -> bool:
        return True

      __hash__ = type.__hash__

    class BothMeta(MetaType, YesMeta):
      pass

    class Yes(metaclass=YesMeta):
      pass

    class Reader(Yes, metaclass=BothMeta, name='csv'):
      pass

    self.assertTrue(Yes == object)
    self.assertIs(Reader.__bases__[0], Yes)
    self.assertEqual(Reader.__name__, 'Reader')

  def test_meta_type_called(self) -> None:
    for key in self.keys:
      with self.subTest(key=key):
        Made = MetaType('Made', (Keyed,), {'x': 1}, **{key: 'csv'})
        self.assertEqual(Made.received, {key: 'csv'})
        self.assertEqual((Made.__name__, Made.x), ('Made', 1))

  def test_sentinel(self) -> None:
    for key in self.keys:
      with self.subTest(key=key):
        name = 'KEYED_%s' % key.upper()
        made = new_class(name, (Keyed, Sentinel), {key: 'csv'})
        self.assertEqual(made.received, {key: 'csv'})
        self.assertEqual(str(made), "<Sentinel: '%s'>" % name)

  def test_control_flow_signal(self) -> None:
    for key in self.keys:
      with self.subTest(key=key):
        class Stop(Keyed, ControlFlow, **{key: 'csv'}):
          pass

        self.assertEqual(Stop.received, {key: 'csv'})
        self.assertEqual(str(Stop), '<ControlFlow: Stop>')
