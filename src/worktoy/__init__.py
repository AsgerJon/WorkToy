"""
The 'worktoy' package adds runtime type enforcement, declarative
attributes, function overloading, and custom-metaclass infrastructure on
top of stock Python. It targets Python 3.7 through 3.15.

The package is layered: each package depends only on the packages listed
before it, and the import order below is the canonical dependency order.
Code added to a package should import only from earlier packages in this
chain. 'import worktoy' loads them up to 'mcls'. The four after it, which
not every program uses, are loaded when a program first uses them.

- utilities: Leaf-level helpers with no other 'worktoy' dependencies,
  such as 'maybe', 'textFmt', 'unpack', 'typeCast', and the
  'combinatorics' subpackage.
- waitaminute: Every custom exception in the library, grouped into
  subpackages by the layer that raises it. The philosophy is fail-fast:
  a silent fallback is treated as a bug.
- core: The most primitive runtime types, including 'Object' (the
  contextual descriptor base), 'MetaType', and the 'sentinels' such as
  'THIS', 'OWNER', and 'DESC'.
- dispatch: The '@overload' decorator and its supporting machinery
  ('Dispatcher', 'TypeSig', 'Permuter', 'flexCall') providing
  type-signature based function overloading.
- desc: The descriptor protocol layer, providing 'BaseDescriptor',
  'Field', 'AttriBox', 'FixBox', 'FastBox', 'Alias', and
  'SymbolicName'.
- mcls: The metaclass framework, providing 'AbstractMetaclass',
  'BaseMeta', and 'BaseObject', the common base class that enables
  overloading and 'AttriBox' support.
- lorem_ipsum: Stochastic placeholder-text generation ('Paragraph',
  'Sentence', 'Clause', 'StochasticWord').
- keenum: The enumeration framework, providing 'KeeNum', the 'Kee'
  member descriptor, and the bitmask-flag 'KeeFlags'.
- ezdata: The 'EZData' dataclass, built on its own metaclass and field
  descriptors.
- work_test: Testing support, providing 'BaseTest' and the random-data
  samplers used across the test suite.

Nested classes: 'worktoy' is designed around custom metaclasses and the
class statements they build, not around classes nested in the body of
another class. A nested class may well work, but some edge cases are not
supported. One example is a nested class with the same base as the
enclosing class: a 'THIS[Parent]' reference in the enclosing body places
its clone on the next subclass created of the class holding the
descriptor, 'Parent' or a base of it, which is then the nested class,
and the enclosing class is left without the decoration.
"""
#  Apache-2.0 license
#  Copyright (c) 2025-2026 Asger Jon Vistisen
from __future__ import annotations

__version__ = '1.3.0-dev16'

from importlib import import_module
from typing import TYPE_CHECKING

from . import utilities
from . import waitaminute
from . import core
from . import dispatch
from . import desc
from . import mcls

if TYPE_CHECKING:  # pragma: no cover, no mutate
  from typing import Any

  from . import lorem_ipsum
  from . import keenum
  from . import ezdata
  from . import work_test

__all__ = [
  'utilities',
  'waitaminute',
  'core',
  'dispatch',
  'desc',
  'mcls',
  'lorem_ipsum',
  'keenum',
  'ezdata',
  'work_test',
]

#  Loaded at first use, see '__getattr__'.
_LATE_PACKAGES: tuple = ('lorem_ipsum', 'keenum', 'ezdata', 'work_test')


def __getattr__(name: str) -> Any:
  """
  Every program using worktoy imports it, and few of them write
  placeholder text or test themselves with it, and not all have an
  enumeration or a dataclass. 'lorem_ipsum', 'keenum', 'ezdata' and
  'work_test', which loads 'unittest', must cost a program without them
  nothing, and 'worktoy.keenum' must still be there after 'import
  worktoy'.

  Implementation
  --------------

  Python calls this function for a name the package does not hold. One of
  the four packages is imported, which places it in the package, so the
  function is asked for each once.

  Parameters
  ----------

  name : str
    The missing name.

  Returns
  -------

  Any
    The package.

  Raises
  ------

  AttributeError
    'name' is none of the four, in the words of Python.
  """
  if name in _LATE_PACKAGES:
    return import_module('%s.%s' % (__name__, name))
  infoSpec = """module '%s' has no attribute '%s'"""
  raise AttributeError(infoSpec % (__name__, name))


def __dir__() -> list[str]:
  """
  'dir(worktoy)', and with it the completion of an editor, must list the
  late packages before they are loaded.
  """
  return sorted({*globals(), *_LATE_PACKAGES})
