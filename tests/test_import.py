"""
TestImport tests what 'import worktoy' loads.
"""
#  Apache-2.0 license
#  Copyright (c) 2026 Asger Jon Vistisen
from __future__ import annotations

import os
import subprocess
import sys

import worktoy
from worktoy.work_test import BaseTest


class TestImport(BaseTest):
  """
  Every program using worktoy imports it, and few of them test themselves
  or write placeholder text. The packages for that, 'work_test' and
  'lorem_ipsum', must cost nothing until they are used, and must be there
  as before the moment they are.
  """

  def _runs(self, code: str) -> str:
    src = os.path.dirname(os.path.dirname(worktoy.__file__))
    env = dict(os.environ, PYTHONPATH=src, PYTHONDONTWRITEBYTECODE='1')
    done = subprocess.run(
        [sys.executable, '-B', '-c', code],
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    self.assertEqual(done.stderr.decode(), '')
    return done.stdout.decode().strip()

  def test_what_an_import_leaves_out(self) -> None:
    code = """import sys, worktoy
names = ('worktoy.work_test', 'worktoy.lorem_ipsum', 'unittest', 'dis')
print([name for name in names if name in sys.modules])"""
    self.assertEqual(self._runs(code), '[]')

  def test_late_packages_at_first_use(self) -> None:
    code = """import worktoy
print(worktoy.work_test.BaseTest.__name__)
print(worktoy.lorem_ipsum.Sentence.__name__)
print('work_test' in vars(worktoy), 'lorem_ipsum' in vars(worktoy))"""
    self.assertEqual(self._runs(code).split(),
                     ['BaseTest', 'Sentence', 'True', 'True'])

  def test_every_way_of_importing(self) -> None:
    for line in (
        'from worktoy import work_test, lorem_ipsum',
        'from worktoy import *',
        'import worktoy.work_test, worktoy.lorem_ipsum; '
        'from worktoy import work_test, lorem_ipsum',
    ):
      with self.subTest(line=line):
        code = '%s\nprint(work_test.__name__, lorem_ipsum.__name__)' % line
        self.assertEqual(self._runs(code),
                         'worktoy.work_test worktoy.lorem_ipsum')

  def test_names_listed_before_they_are_loaded(self) -> None:
    code = """import worktoy
names = dir(worktoy)
print(sorted({*worktoy.__all__} - {*names}), '__version__' in names)"""
    self.assertEqual(self._runs(code), '[] True')

  def test_late_package_through_the_hook(self) -> None:
    self.assertIs(worktoy.__getattr__('work_test'),
                  sys.modules['worktoy.work_test'])
    self.assertIn('lorem_ipsum', worktoy.__dir__())

  def test_missing_name(self) -> None:
    self.assertFalse(hasattr(worktoy, 'nope'))
    with self.assertRaises(AttributeError) as context:
      _ = worktoy.nope
    self.assertEqual(str(context.exception),
                     "module 'worktoy' has no attribute 'nope'")
