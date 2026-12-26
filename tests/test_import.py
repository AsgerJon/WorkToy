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
from worktoy import waitaminute
from worktoy.work_test import BaseTest


class TestImport(BaseTest):
  """
  Every program using worktoy imports it, and few of them test themselves
  or write placeholder text, and not all have an enumeration or a
  dataclass. The packages for that, 'work_test', 'lorem_ipsum', 'keenum'
  and 'ezdata', must cost nothing until they are used, and must be there
  as before the moment they are, their exceptions as well.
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
names = ('worktoy.work_test', 'worktoy.lorem_ipsum', 'unittest', 'dis',
         'worktoy.keenum', 'worktoy.ezdata', 'worktoy.waitaminute.keenum',
         'worktoy.waitaminute.ezdata')
print([name for name in names if name in sys.modules])
from worktoy.mcls import BaseObject
from worktoy.desc import AttriBox
from worktoy.waitaminute import TypeException
print([name for name in names if name in sys.modules])"""
    self.assertEqual(self._runs(code).split(), ['[]', '[]'])

  def test_enumerations_and_dataclasses_at_first_use(self) -> None:
    code = """import sys, worktoy
print(worktoy.keenum.KeeNum.__name__, worktoy.ezdata.EZData.__name__)
print('worktoy.waitaminute.ezdata' in sys.modules)"""
    self.assertEqual(self._runs(code).split(), ['KeeNum', 'EZData', 'True'])
    code = """import sys, worktoy
print(worktoy.waitaminute.keenum.KeeResolveError.__name__)
print(worktoy.waitaminute.ezdata.DuplicateError.__name__)
print('worktoy.keenum' in sys.modules, 'worktoy.ezdata' in sys.modules)"""
    self.assertEqual(self._runs(code).split(),
                     ['KeeResolveError', 'DuplicateError', 'False', 'False'])

  def test_exceptions_in_every_way(self) -> None:
    for line in (
        'from worktoy.waitaminute import keenum, ezdata',
        'from worktoy.waitaminute import *',
        'import worktoy.waitaminute.keenum, worktoy.waitaminute.ezdata; '
        'from worktoy.waitaminute import keenum, ezdata',
    ):
      with self.subTest(line=line):
        code = '%s\nprint(keenum.__name__, ezdata.__name__)' % line
        self.assertEqual(
            self._runs(code),
            'worktoy.waitaminute.keenum worktoy.waitaminute.ezdata',
        )
    code = """from worktoy import waitaminute
names = dir(waitaminute)
print(sorted({*waitaminute.__all__} - {*names}))"""
    self.assertEqual(self._runs(code), '[]')
    self.assertIs(waitaminute.__getattr__('keenum'),
                  sys.modules['worktoy.waitaminute.keenum'])
    self.assertIn('ezdata', waitaminute.__dir__())
    with self.assertRaises(AttributeError) as context:
      _ = waitaminute.nope
    self.assertEqual(str(context.exception),
                     "module 'worktoy.waitaminute' has no attribute 'nope'")

  def test_late_packages_at_first_use(self) -> None:
    code = """import worktoy
print(worktoy.work_test.BaseTest.__name__)
print(worktoy.lorem_ipsum.Sentence.__name__)
print('work_test' in vars(worktoy), 'lorem_ipsum' in vars(worktoy))"""
    self.assertEqual(self._runs(code).split(),
                     ['BaseTest', 'Sentence', 'True', 'True'])

  def test_every_way_of_importing(self) -> None:
    for line in (
        'from worktoy import work_test, lorem_ipsum, keenum, ezdata',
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
