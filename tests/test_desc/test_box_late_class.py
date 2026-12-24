"""
TestBoxLateClass tests what the boxes of 'worktoy.desc' do with 'WAIT' of
'BaseMeta' as their field type.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from worktoy.desc import AttriBox, FastBox, FixBox
from worktoy.mcls import BaseMeta, BaseObject
from . import DescTest


class TestBoxLateClass(DescTest):
  """
  'WAIT' stands in a signature of '@overload' for a class made later. A
  box holding such a stand-in as its field type would refuse every value,
  one of the very class included, so it is refused at the subscript. A
  'WAIT' that gives the class, since it is made, is a class as any other.
  """

  def test_refused_before_the_class(self) -> None:
    late = BaseMeta.WAIT['BoxLateA']
    for box in (AttriBox, FixBox, FastBox):
      with self.subTest(box=box.__name__):
        with self.assertRaises(TypeError) as context:
          _ = box[late]
        text = str(context.exception)
        self.assertIn("The subscript '%s[BoxLateA]'" % box.__name__, text)
        self.assertIn("names BaseMeta.WAIT['BoxLateA']", text)
        self.assertIn('not made', text)
        self.assertIn("a signature of '@overload'", text)
        self.assertIn('A box takes a class that is made', text)

  def test_refused_when_read_too_soon(self) -> None:
    late = BaseMeta.WAIT['BoxLateB']

    class BoxLateB(BaseObject):
      pass

    with self.assertRaises(TypeError) as context:
      _ = AttriBox[late]
    self.assertIn("names BaseMeta.WAIT['BoxLateB']", str(context.exception))
    self.assertIs(AttriBox[BaseMeta.WAIT['BoxLateB']].getFieldType(),
                  BoxLateB)

  def test_a_made_class(self) -> None:
    class BoxLateC(BaseObject):
      pass

    class Holder(BaseObject):
      soft = AttriBox[BaseMeta.WAIT['BoxLateC']]()
      fixed = FixBox[BaseMeta.WAIT['BoxLateC']]()
      fast = FastBox[BaseMeta.WAIT['BoxLateC']]()

    holder = Holder()
    for name in ('soft', 'fixed', 'fast'):
      with self.subTest(name=name):
        self.assertIsInstance(getattr(holder, name), BoxLateC)
