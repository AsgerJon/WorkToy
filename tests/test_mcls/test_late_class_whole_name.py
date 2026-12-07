"""
TestLateClassWholeName tests how a name in 'WAIT' matches a class whose
late name is dotted: by the whole late name, the part before it, if
any, matching the end of the module of the class.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from worktoy.mcls import BaseMeta, BaseObject
from worktoy.waitaminute.meta import DuplicateLateClass
from . import MclsTest


class SpacedMeta(BaseMeta):
  """Names a class as the class keyword 'lateName' says, or by its name,
  as a library naming the classes of a C++ namespace would."""

  @classmethod
  def getLateName(mcls, name: str, module: str, qualname: str,
                  **kwargs) -> str:
    return kwargs.get('lateName', name)


def make(name: str, module: str, **kwargs) -> type:
  """A class of 'SpacedMeta', made as in the file 'module'."""
  space = {'__module__': module}
  return SpacedMeta(name, (BaseObject,), space, **kwargs)


class TestLateClassWholeName(MclsTest):
  """
  A class of the C++ namespace 'Qt3DInput' goes by the late name
  'Qt3DInput.QMouseEvent', beside a class of 'QtGui' going by
  'QMouseEvent'. A name in 'WAIT' matches a class when it ends with the
  whole late name of the class, and what comes before, if anything, is
  the end of the module of the class at a dot. So 'WAIT['QMouseEvent']'
  matches the class of 'QtGui' alone, and the class of 'Qt3DInput' is
  free to be made beside it; 'WAIT['Qt3DInput.QMouseEvent']' matches
  the other one alone. The names are the tests' own, since what is
  waited for is kept for the whole process.
  """

  def test_a_namesake_in_a_namespace(self) -> None:
    _ = SpacedMeta.WAIT['WholeA']
    gui = make('WholeA', 'cute.QtGui')
    inner = make('WholeA', 'cute.Qt3DInput', lateName='Qt3DInput.WholeA')
    self.assertIsNot(inner, gui)
    self.assertIs(SpacedMeta.WAIT['WholeA'], gui)
    self.assertIs(SpacedMeta.WAIT['Qt3DInput.WholeA'], inner)
    self.assertIs(SpacedMeta.WAIT['QtGui.WholeA'], gui)
    self.assertIs(SpacedMeta.WAIT['cute.QtGui.WholeA'], gui)

  def test_the_namespace_first(self) -> None:
    _ = SpacedMeta.WAIT['WholeB']
    inner = make('WholeB', 'cute.Qt3DInput', lateName='Qt3DInput.WholeB')
    self.assertIsNot(SpacedMeta.WAIT['WholeB'], inner)
    self.assertIn('WholeB', SpacedMeta.getWaiting())
    gui = make('WholeB', 'cute.QtGui')
    self.assertIs(SpacedMeta.WAIT['WholeB'], gui)
    self.assertIs(SpacedMeta.WAIT['Qt3DInput.WholeB'], inner)

  def test_part_of_a_late_name(self) -> None:
    inner = make('WholeC', 'cute.Qt3DInput', lateName='Qt3DInput.WholeC')
    placeholder = SpacedMeta.WAIT['Input.WholeC']
    self.assertIsNot(placeholder, inner)
    self.assertIn('Input.WholeC', SpacedMeta.getWaiting())
    self.assertIs(SpacedMeta.WAIT['Qt3DInput.WholeC'], inner)

  def test_the_end_of_the_module(self) -> None:
    inner = make('WholeD', 'cute.Qt3DInput', lateName='Qt3DInput.WholeD')
    whole = 'cute.Qt3DInput.Qt3DInput.WholeD'
    self.assertIs(SpacedMeta.WAIT['Qt3DInput.Qt3DInput.WholeD'], inner)
    self.assertIs(SpacedMeta.WAIT[whole], inner)
    placeholder = SpacedMeta.WAIT['DInput.Qt3DInput.WholeD']
    self.assertIsNot(placeholder, inner)
    other = SpacedMeta.WAIT['QtGui.Qt3DInput.WholeD']
    self.assertIsNot(other, inner)

  def test_a_second_class_of_a_whole_name(self) -> None:
    _ = SpacedMeta.WAIT['Qt3DInput.WholeE']
    first = make('WholeE', 'cute.Qt3DInput', lateName='Qt3DInput.WholeE')
    gui = make('WholeE', 'cute.QtGui')
    self.assertIsNot(gui, first)
    with self.assertRaises(DuplicateLateClass) as context:
      make('WholeE', 'cute.other', lateName='Qt3DInput.WholeE')
    self.assertEqual(context.exception.lateName, 'Qt3DInput.WholeE')
    self.assertIs(context.exception.scope, SpacedMeta)
    self.assertEqual(context.exception.classes, (first,))

  def test_two_whole_names_waited(self) -> None:
    _ = SpacedMeta.WAIT['WholeF']
    _ = SpacedMeta.WAIT['Qt3DInput.WholeF']
    gui = make('WholeF', 'cute.QtGui')
    inner = make('WholeF', 'cute.Qt3DInput', lateName='Qt3DInput.WholeF')
    self.assertIs(SpacedMeta.WAIT['WholeF'], gui)
    self.assertIs(SpacedMeta.WAIT['Qt3DInput.WholeF'], inner)
    again = (
      ('a.QtGui', {}),
      ('a.Qt3DInput', {'lateName': 'Qt3DInput.WholeF'}),
    )
    for module, kwargs in again:
      with self.subTest(module=module):
        with self.assertRaises(DuplicateLateClass) as context:
          make('WholeF', module, **kwargs)
        expected = kwargs.get('lateName', 'WholeF')
        self.assertEqual(context.exception.lateName, expected)

  def test_a_module_of_one_part(self) -> None:
    lone = make('WholeG', 'Qt3DInput', lateName='Qt3DInput.WholeG')
    self.assertIs(SpacedMeta.WAIT['Qt3DInput.Qt3DInput.WholeG'], lone)
    placeholder = SpacedMeta.WAIT['DInput.Qt3DInput.WholeG']
    self.assertIsNot(placeholder, lone)
