"""
Blank functions to declare abstract, one for each shape a callback of a
descriptor is called in.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

from typing import TYPE_CHECKING

from worktoy.dispatch import abstract

if TYPE_CHECKING:  # pragma: no cover, no mutate
  from typing import Any, Callable, Optional


def makeBlank(kind: Optional[type], valued: bool) -> Callable:
  """
  A callback is recorded by the name of its function, so the function a
  test decorates must be named as the class binds it, 'react', and take
  what a callback of its kind is passed: a receiver unless it is a
  staticmethod, and a value where there is one. Each call gives a new
  function, since '@abstract' keeps the one it is given.
  """

  if kind is staticmethod and valued:
    def react(value: Any) -> None: ...
  elif kind is staticmethod:
    def react() -> None: ...
  elif valued:
    def react(self, value: Any) -> None: ...
  else:
    def react(self) -> None: ...
  return react


def makeStacks(kind: Optional[type], register: Callable) -> list:
  """
  '@abstract', the decorator of a descriptor and the kind of method may
  be written in any order. Each entry stacks the three over the function
  it is given, in one of those orders; 'kind' is 'classmethod',
  'staticmethod', or 'None' for a bound method, which has two orders.
  """
  if kind is None:
    return [
      lambda func: register(abstract(func)),
      lambda func: abstract(register(func)),
    ]
  return [
    lambda func: register(abstract(kind(func))),
    lambda func: register(kind(abstract(func))),
    lambda func: abstract(register(kind(func))),
    lambda func: abstract(kind(register(func))),
    lambda func: kind(register(abstract(func))),
    lambda func: kind(abstract(register(func))),
  ]
