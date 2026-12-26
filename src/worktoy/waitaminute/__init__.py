"""The 'worktoy.waitaminute' package collects every custom exception in
the library. Exceptions are grouped into subpackages by the layer that
raises them ('desc', 'meta', 'dispatch', 'keenum' and 'ezdata'), with a
handful of cross-cutting exceptions
('TypeException', 'MissingVariable', and others) defined at the top level.

The guiding philosophy is fail-fast: 'worktoy' raises a specific, typed
exception rather than falling back silently or returning a sentinel a
caller might overlook. Each exception subclasses the built-in that best
matches its meaning ('TypeError', 'ValueError', 'AttributeError', and so
on) so existing 'except' clauses keep working. Every exception but the
control-flow signals is also a 'WorkToyException', the common base, so
one 'except WorkToyException' catches every exception of the library.

The package also holds the warnings of the library, which are few. A
warning does not stop anything: what it warns about is carried out as
promised. 'WorkToyWarning' is their common base and the one place a
warning is given, at the line the user wrote. 'DeprecatedPromise' is
the deprecation notice, a 'FutureWarning'; 'RiskWarning' and
'AlternativeWarning' say that something promised is risky, or has a
better way beside it; 'RedundantKeyword' says that a function received
a keyword it does not read and went on without it. All five are
offered to the projects built upon 'worktoy', which give warnings of
their own through them.

The 'control_flow' subpackage is a thin re-export kept for the 1.x
releases: the control-flow signals moved to 'worktoy.core.control_flow',
beside the sentinels, and 'ControlClassError' to 'meta'. It is
deprecated, and gives a 'DeprecatedPromise' for each name read from it.

'import worktoy' loads the exceptions of the packages it loads. Those of
'keenum' and 'ezdata' are loaded with their packages, or when a program
first uses them.
"""
#  Apache-2.0 license
#  Copyright (c) 2025-2026 Asger Jon Vistisen
from __future__ import annotations

from importlib import import_module
from typing import TYPE_CHECKING

from ._work_toy_exception import WorkToyException
from ._type_exception import TypeException
from ._uncheckable_type import UncheckableType
from ._variable_not_none import VariableNotNone
from ._unpack_exception import UnpackException
from ._subclass_exception import SubclassException
from ._missing_variable import MissingVariable
from ._work_toy_warning import WorkToyWarning
from ._deprecated_promise import DeprecatedPromise
from ._risk_warning import RiskWarning
from ._alternative_warning import AlternativeWarning
from ._redundant_keyword import RedundantKeyword
from . import desc
from . import meta
from . import dispatch
from . import control_flow

if TYPE_CHECKING:  # pragma: no cover, no mutate
  from typing import Any

  from . import keenum
  from . import ezdata

__all__ = [
  'WorkToyException',
  'TypeException',
  'UncheckableType',
  'VariableNotNone',
  'UnpackException',
  'SubclassException',
  'MissingVariable',
  'WorkToyWarning',
  'DeprecatedPromise',
  'RiskWarning',
  'AlternativeWarning',
  'RedundantKeyword',
  'desc',
  'meta',
  'dispatch',
  'keenum',
  'ezdata',
  'control_flow',
]

#  Loaded at first use, see '__getattr__'.
_LATE_PACKAGES: tuple = ('keenum', 'ezdata')


def __getattr__(name: str) -> Any:
  """
  A program without an enumeration or a dataclass never meets their
  exceptions, and must not load them. 'worktoy.waitaminute.keenum' must
  still be there after 'import worktoy'.

  Implementation
  --------------

  As '__getattr__' of 'worktoy': one of the two packages is imported,
  which places it in this one.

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
    'name' is neither of the two, in the words of Python.
  """
  if name in _LATE_PACKAGES:
    return import_module('%s.%s' % (__name__, name))
  infoSpec = """module '%s' has no attribute '%s'"""
  raise AttributeError(infoSpec % (__name__, name))


def __dir__() -> list[str]:
  """
  'dir' of the package, and with it the completion of an editor, must list
  the two late packages before they are loaded.
  """
  return sorted({*globals(), *_LATE_PACKAGES})
