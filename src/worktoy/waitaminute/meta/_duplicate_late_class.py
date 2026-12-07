"""
DuplicateLateClass is raised when a name some 'WAIT' names would belong
to a second class.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from ...utilities import textFmt, joinWords
from .. import WorkToyException


class DuplicateLateClass(WorkToyException, TypeError):
  """
  DuplicateLateClass is raised when a name that 'SomeMeta.WAIT[name]'
  names would belong to a second class of the family of 'SomeMeta', the
  metaclass and those based on it. A 'WAIT' stands for the one class of
  its name, so two of them leave it unknown which one is meant, and which
  one it settles on would depend on the order the files are imported in.
  It is raised for a second class statement at the name, before its
  body runs, and for a 'WAIT' at a name two classes of the family have
  already. A program that needs several classes of one name writes a
  metaclass of its own that tells them apart. It subclasses 'TypeError',
  as 'DuplicateSentinel' does for a second sentinel at a taken name.

  Attributes
  ----------
  lateName : str
    The name the 'WAIT' names.
  scope : type
    The metaclass the 'WAIT' was read through.
  classes : tuple[type, ...]
    The classes of the family that have the name already.
  """

  __slots__ = ('lateName', 'scope', 'classes')

  def __init__(self, lateName: str, scope: type, *classes: type) -> None:
    self.lateName = lateName
    self.scope = scope
    self.classes = classes
    TypeError.__init__(self, )

  def __str__(self) -> str:
    spec = """The name '%s' is waited for through '%s.WAIT', so one class
    made by '%s' or a metaclass based on it may have it, and %s has it
    already. A program that needs several classes of one name writes a
    metaclass of its own that tells them apart."""
    places = ["""'%s.%s'""" % (cls.__module__, cls.__qualname__) for cls in
              self.classes]
    if len(places) == 1:
      holders = 'the class %s' % places[0]
    else:
      holders = 'each of the classes %s' % joinWords(*places)
    scopeName = self.scope.__name__
    info = spec % (self.lateName, scopeName, scopeName, holders)
    return textFmt(info)

  __repr__ = __str__
