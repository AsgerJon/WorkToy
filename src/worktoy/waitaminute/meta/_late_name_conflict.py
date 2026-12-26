"""
LateNameConflict is raised when one class body names a class made later in
two ways.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from ...utilities import textFmt
from .. import WorkToyException


class LateNameConflict(WorkToyException, SyntaxError):
  """
  LateNameConflict is raised when one class body writes both a name and a
  longer one ending in it in 'WAIT', as 'WAIT['Mercedes']' and
  'WAIT['cars.Mercedes']'. The two may be one class or two, which only the
  class made in the end tells, perhaps in another file, and a call would
  then reach the wrong method or none. The class body fails at the line
  writing the second instead, whichever of the two comes first and
  whichever methods they stand at. A body that means one class writes one
  of the two throughout, and a body that means two writes the package of
  each. It subclasses 'SyntaxError', as the other refusals of a class-body
  line do.

  Attributes
  ----------
  className : str
    The name of the class under construction.
  firstName : str
    The name the class body wrote first.
  newName : str
    The name it wrote after that.
  """

  __slots__ = ('className', 'firstName', 'newName',)

  def __init__(self, className: str, firstName: str, newName: str) -> None:
    self.className = className
    self.firstName = firstName
    self.newName = newName
    SyntaxError.__init__(self, )
    #  The traceback of a 'SyntaxError' shows 'msg' rather than 'str()'.
    self.msg = str(self)

  def __str__(self) -> str:
    spec = """The class body of '%s' names a class made later in two ways,
    '%s' and then '%s', which may be one class or two. For one class, write
    one of the two throughout the class body. For two, write the package of
    each before its name."""
    return textFmt(spec % (self.className, self.firstName, self.newName))

  __repr__ = __str__
