"""
TestLateClassNames tests 'getLateName' of 'BaseMeta', the name a class
goes by for 'WAIT'.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from worktoy.mcls import BaseMeta, BaseObject
from worktoy.waitaminute.meta import DuplicateLateClass
from . import MclsTest


class PartMeta(BaseMeta):
  """Names a class by the second part of its module and its own name,
  as a library of several parts would, 'Core.Entity' for the class
  'Entity' of the module 'lib.Core._entity'."""

  @classmethod
  def getLateName(mcls, name: str, module: str, qualname: str,
                  **kwargs) -> str:
    return '%s.%s' % (module.split('.')[1], name)


class QualMeta(BaseMeta):
  """Names a class by its qualified name."""

  @classmethod
  def getLateName(mcls, name: str, module: str, qualname: str,
                  **kwargs) -> str:
    return qualname


def make(mcls: type, name: str, module: str, qualname: str) -> type:
  """A class of 'mcls', made as in the file 'module'."""
  space = {'__module__': module, '__qualname__': qualname}
  return mcls(name, (BaseObject,), space)


class TestLateClassNames(MclsTest):
  """
  A metaclass says through 'getLateName' which name a class goes by,
  from its name, its module, its qualified name and its class keywords,
  and the full path of the class is its module and that name. The
  default is the name. The guard reads all of them at the binding of
  '__qualname__', which Python makes right after '__module__', before
  any line of the body, and reads nothing at any other binding.
  """

  def test_the_default(self) -> None:
    name = BaseMeta.getLateName('Entity', 'lib.Core._entity', 'A.Entity')
    self.assertEqual(name, 'Entity')

  def test_what_it_receives(self) -> None:
    seen = []

    class SeeingMeta(BaseMeta):
      @classmethod
      def getLateName(mcls, name: str, module: str, qualname: str,
                      **kwargs) -> str:
        seen.append((name, module, qualname, kwargs))
        return name

    class NameSeenA(BaseObject, metaclass=SeeingMeta, part='Core'):
      pass

    expected = (
      'NameSeenA', type(self).__module__, NameSeenA.__qualname__,
      {'part': 'Core'},
    )
    self.assertEqual(seen, [expected, expected])

  def test_a_name_from_the_module(self) -> None:
    waited = PartMeta.WAIT['Core.NameEntity']
    made = make(PartMeta, 'NameEntity', 'lib.Core._entity', 'NameEntity')
    other = make(PartMeta, 'NameEntity', 'lib.Render._entity',
                 'NameEntity')
    self.assertIsNot(waited, made)
    self.assertIs(PartMeta.WAIT['Core.NameEntity'], made)
    self.assertIs(PartMeta.WAIT['Render.NameEntity'], other)
    with self.assertRaises(DuplicateLateClass) as context:
      make(PartMeta, 'NameEntity', 'lib.Core._other', 'NameEntity')
    self.assertEqual(context.exception.lateName, 'Core.NameEntity')
    self.assertEqual(context.exception.classes, (made,))

  def test_a_name_from_the_qualified_name(self) -> None:
    _ = QualMeta.WAIT['Outer.NameInner']
    made = make(QualMeta, 'NameInner', 'lib', 'Outer.NameInner')
    free = make(QualMeta, 'NameInner', 'lib', 'Other.NameInner')
    self.assertIs(QualMeta.WAIT['Outer.NameInner'], made)
    self.assertIsNot(free, made)

  def test_before_the_body(self) -> None:
    local = '%s.test_before_the_body.<locals>.NameAgain'
    _ = QualMeta.WAIT[local % type(self).__name__]

    class NameAgain(BaseObject, metaclass=QualMeta):
      pass

    first = NameAgain
    ran = []
    with self.assertRaises(DuplicateLateClass) as context:
      class NameAgain(BaseObject, metaclass=QualMeta):
        ran.append(True)  # pragma: no cover, no mutate
    self.assertEqual(ran, [])
    self.assertEqual(context.exception.classes, (first,))

  def test_only_the_qualname_binding(self) -> None:
    _ = QualMeta.WAIT['NameTaken']
    taken = make(QualMeta, 'NameTaken', 'lib', 'NameTaken')

    class NameFree(BaseObject, metaclass=QualMeta):
      ZZ = 'NameTaken'
      zz = 'NameTaken'

    self.assertIsNot(NameFree, taken)
    self.assertEqual((NameFree.ZZ, NameFree.zz), ('NameTaken',) * 2)
