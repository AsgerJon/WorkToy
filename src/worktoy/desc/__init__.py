"""
The 'worktoy.desc' package provides the base descriptor classes. It
introduces the descriptor-context: during an access the active
'(instance, owner)' pair is recorded for the descriptor, in the thread
making the access, so accessor hooks can read the current instance and
owner instead of receiving them as arguments. A read that runs no code
but that of 'AttriBox' makes no record: with no read callback
registered and none of 'hookPreGet', 'hookOnGet' and '__instance_get__'
overridden, a value already stored is returned as it is. Neither does a
write that runs none: with no write callback registered and none of
'hookPreSet', 'hookOnSet' and '__instance_set__' overridden, a value whose
class is the field type itself is stored as it is.

Accessed through the owning class, a descriptor returns itself.
Accessed through an instance, it runs the accessor appropriate for
that instance. See 'Object' in 'worktoy.core' for the full
descriptor-context machinery.

A placed box pickles by reference to the box its owner declares, so an
object whose fields a box created keeps naming that box after a round
trip; copying a box gives the box itself. See 'AttriBox.__reduce__' and
'AttriBox.__deepcopy__'. 'FastBox' creates no tags and follows the
default protocol.

- FastBox
- BaseDescriptor
- Alias
- Field
- AttriBox
- FixBox
- SymbolicName

Private, importable but not intended for public use:

- _RootAlias
"""
#  Apache-2.0 license
#  Copyright (c) 2025-2026 Asger Jon Vistisen
from __future__ import annotations

#  Private, and imported first, since 'FastBox' and 'AttriBox' both need it
from ._root_alias import _RootAlias
from ._fast_box import FastBox
from ._base_descriptor import BaseDescriptor
from ._alias import Alias
from ._field import Field
from ._attri_box import AttriBox
from ._fix_box import FixBox
from ._symbolic_name import SymbolicName

__all__ = [
  'FastBox',
  'BaseDescriptor',
  'Alias',
  'Field',
  'AttriBox',
  'FixBox',
  'SymbolicName',
]
