# Logbook

What was done in each working session on *worktoy*, the newest first. An
entry is added to as the session goes and finished before it ends. It
says what was done, what was published, what the author decided and what
is left open, in a line or two each, day by day where a session lasts
several days.

The details are elsewhere: `changelog.md` says what changes for who uses
the library, and `planning`, beside this file, holds each piece of work
from the first idea to its release.

The book was begun on 2026-12-26. Everything before the session of that
day was written in afterwards, from what was kept: the commit messages,
the record of decisions, the notes and hand-offs of the sessions, the
planning and the upload times on PyPI. The further back, the less there
is. From 2026-11-25 on the sessions themselves are on record, before that
the days, and before October 2026 little but the releases. Days are those
of the author's clock.

---

## Session of 2026-12-24 to 2026-12-26

### 2026-12-24

- Done: read the whole library and hunted for flaws in `core`,
  `dispatch`, `desc` and `mcls`. Twelve were found and fixed, and a few
  more in the other packages. The promises, the refusals, the manual and
  the changelog were brought in step, and `WAIT` became a promise.
- Done: the four packages and every other file changed since 1.2.3 swept
  whole by Cosmic Ray, 5393 mutants. 38 gaps in the tests closed, 37 of
  them recorded as harmless before, and one more flaw fixed: a class body
  naming one late class in two ways.
- Published: `1.3.0-dev6`.

### 2026-12-25

- Done: a search for speed. A class inherits the dispatcher of its base,
  classes are made faster, an overloaded call remembers which function
  takes a subclass, `Field` and `AttriBox` skip the steps nobody uses,
  the combinations of a `KeeFlags` are made when they are asked for, and
  `import worktoy` loads less.
- Published: `1.3.0-dev7` to `1.3.0-dev11`. The last has the code of the
  one before it.
- Decided: speed never costs a promise.

### 2026-12-26

- Done: six more speed-ups, in `EZData`, casts, new objects, late
  classes, the import and the lookup of an enumeration by name.
- Done: `WAIT['cars.Mercedes']` finds what `from cars import Mercedes`
  gives.
- Done: a caught exception that came through an overloaded name with a
  finalizer, or through a class statement inside a function, no longer
  keeps anything alive. The cutienator session found it.
- Done: a class body writing both `WAIT['Mercedes']` and
  `WAIT['cars.Mercedes']` is refused at the line of the second, with
  `LateNameConflict`.
- Done: an enumeration, or its metaclass, that writes `_resolveFromName`
  itself is asked by it again, which dev12 had passed over.
- Published: `1.3.0-dev12` with the first two, and `1.3.0-dev13`,
  `1.3.0-dev14` and `1.3.0-dev15` with one each of the others.
- Checked: each of the four was fetched from PyPI and tested on every
  Python from 3.7 to 3.15. The tests grew from 1834 at dev6 to 2024 at
  dev15, at 100 percent coverage. cutienator runs its suite on dev14 with
  no failure that comes from *worktoy*.
- Decided: a mistake in a class body fails at its line where it can be
  seen there. A method a project writes itself is always asked, a private
  one too. Long runs use one core. This logbook is kept.
- Done: this logbook, filled in back to the first upload of 2023, and the
  date of 1.0.0 put right in the changelog, 2026-06-14.
- Open: faster `overload.flex` calls, building a dispatcher at its first
  use, a faster hash of a class, and a `Clause` copied from another
  leaving out a `stochWord` assigned to it. Each waits for the word of the
  author.

---

## Session of 2026-12-04 to 2026-12-07

### 2026-12-04

- Done: a pass over four files by another assistant, meant as cosmetic,
  was checked. The better docstring of `Clause` was kept. The other three
  files were put back, since two exceptions could no longer be copied.
- Published: `1.3.0-dev4`.

### 2026-12-07

- Done: `BaseMeta.WAIT['Name']`, by which a signature names a class made
  later. The cutienator session had found the need: two classes of Qt may
  each take an object of the other.
- Done: a name in `WAIT` may carry its package, a metaclass may say which
  name a class goes by (`getLateName`), and `getWaitingAt` tells what an
  overloaded name still waits for. cutienator checked each step.
- Published: `1.3.0-dev5`.
- Decided: a name that is waited for belongs to one class, and a second
  one is refused before its body runs. A hook that can only do nothing or
  raise is named a guard.

---

## Sessions of 2026-12-03

- Done: two sessions read the four packages of the core. A third read
  them again and went through twelve places that surprised it: seven were
  no concern, one was left as it is, and the rest were put right.
- Done: `overload.flex` takes any callable, the body of a control-flow
  signal takes only what the manual says, and the refusal of a second
  arrangement of a `Permuter` names the right place.
- Done: in the afternoon the source was read twice more, and one review
  of the core and one of the other packages were written.
- Published: `1.3.0-dev3`.

---

## Session of 2026-11-28

- Done: `int` of a `KeeNum` member gives its value, where it gave its
  position. This breaks a word given in 1.2.0, so the changelog begs
  forgiveness and a confession is written.
- Published: `1.3.0-dev2`.

---

## Session of 2026-11-25

- Done: the manual was read against the code of 1.3 and put right, with
  the order in which a call finds its overload. Three behaviours became
  promises, and the README shows abstract classes.
- Decided: a refusal is no promise. A project that needs its hooks in
  another order reimplements `classGetHooks`.

---

## 2026-11-21 and 2026-11-22

- Done: one overloaded name may hold bound methods, classmethods and
  staticmethods together. A first build was erased, and the second
  follows the rule of the author. A name may hold two fallbacks, one for
  each way of reaching it.
- Done: the folder `design`, with the promises, the refusals, the
  confessions and one manual in a single file that opens with the README.
- Done: abstract classes, with `ABCMeta`, `@abstract` and `ABCObject`. Two
  builds were rolled back, and the third stands on rules the author laid
  out one at a time.
- Published: `1.2.3-dev0`, `1.2.3-dev1`, `1.2.3-rc0`, `1.2.3`,
  `1.3.0-dev0` and `1.3.0-dev1`.
- Decided: a new concept gets no code until its rules are laid out. The
  exception a refusal raises is named as of a version and not promised.

---

## 2026-11-15 and 2026-11-16

- Done: the class keyword `strictCase=False`, by which a `KeeNum` names
  its members in any case. Two names that differ by case alone are
  refused, and so is a member at a name the class has already.
- Published: `1.2.2-dev0`, `1.2.2-rc0` and `1.2.2`, within one night.

---

## 2026-11-09 to 2026-11-13

### 2026-11-13

- Done: the whole source was read before the release, and the changelog
  and `CONTRIBUTING.md` were put right.
- Done: the planning was made as it is now, one item for each piece of
  work and one file for each status. The folder `archive` became `tmp`.
- Published: `1.2.1-dev2`, `1.2.1-dev3`, `1.2.1-rc0` and `1.2.1`.

### 2026-11-12

- Done: all ten packages were read against their docstrings, with 27
  findings. The worst: a test whose `subTest` block failed counted as
  passed where its class wrote a `tearDown`. 1.2.0 was hurried for it.
- Done: 1.2.0 broke test bases with a metaclass of their own, which
  showed the same day. The repair went into 1.2.1.
- Done: `ezdata` was read against the core. Eleven findings were dealt
  with, and its instances are made and compared faster.
- Published: `1.2.0-rc0`, `1.2.0`, `1.2.1-dev0` and `1.2.1-dev1`.
- Decided: `core`, `dispatch`, `desc` and `mcls` are read whole in every
  session. An older line of releases gets no repairs.

### 2026-11-11

- Done: the family of warnings, with `DeprecatedPromise` for what goes
  with the next major version.
- Done: `keenum` was built anew, so that one object stands for a member
  in every class of its line, and an enumeration may be based on several.
- Done: four promises that contradicted others were taken back in the
  open, the first confessions.
- Published: `1.2.0-dev1`.
- Decided: only a sweep by Cosmic Ray counts as mutation testing.

### 2026-11-10

- Done: the promises were written down, 381 of them, for all ten
  packages. A second session, shown nothing else, asked 611 questions as
  a newcomer would, and they shaped a manual of ten chapters.
- Published: `1.2.0-dev0`, half an hour past midnight.

### 2026-11-09

- Done: `keenum` answers from tables made with the class. A member as a
  key of a dictionary went from 15.5 us to 78 ns, and a class of 16 flags
  from about 50 seconds to 0.34.
- Done: the release tooling as it is now, nine buttons for three levels
  and three kinds, all on `main`.

---

## 2026-11-03 to 2026-11-07

### 2026-11-07

- Done: a descriptor and a namespace hook keep what they work on for each
  thread apart, so two threads no longer see each other's.
- Published: `1.1.0-dev1` to `1.1.0-dev4`, `1.1.0-rc0` and `1.1.0`.

### 2026-11-06

- Done: the tests of all ten packages were written anew to full coverage,
  1316 of them. Each package was swept twice by Cosmic Ray.
- Done: Python 3.15 joined the versions the tests run on.
- Published: `1.1.0-dev0`.
- Decided: before every release, what changed since the last one is swept,
  and every mutant left is killed by a test or explained. A test of an
  exception checks its message and everything it carries.

### 2026-11-05

- Done: `lorem_ipsum`, `keenum`, `ezdata` and `work_test` were reworked,
  each in a session of its own.
- Done: a first try at new tests, for `utilities`, `core` and
  `waitaminute`. The author stopped the last, since it showed no progress,
  and the next day began afresh.

### 2026-11-04

- Done: the core was read four times and its open questions worked off. A
  `Dispatcher` comes from the namespace of its class alone and is no
  longer put there by hand. In a diamond, a plain method hides overloads
  on its own branch alone.

### 2026-11-03

- Done: the core was read three times. A class gives its own annotations
  and never those of its metaclass, and a box declared without
  parentheses is refused.

---

## October 2026

- 2026-10-29: the core was read three times. The form of the docstrings
  was settled, and the record of decisions begun. Decided: `FastBox`
  stays strict, and the other packages wait until the core is done.
- 2026-10-21: the core was read line by line, and work began on taking
  out what made a wrong shape work anyway. It refuses now instead. The
  binding of keywords by name, two days old, went with it.
- 2026-10-18 and 2026-10-19: the core was reviewed and every open point
  settled, and the other packages were reviewed. Every exception got the
  common base `WorkToyException`, and the control-flow signals moved to
  `core`.
- 2026-10-16: an audit of the source.
- 2026-10-03: buttons for minor and major releases, and the safety files
  that a release needs. Pickling is no longer refused.

---

## 2026-09-25 to 2026-09-29

- Done: an audit of the source, and the first repairs from it. The next
  release became 1.1.0, where 1.0.1 was meant.
- Published: `1.0.1-dev0` and `1.0.1-dev1`.

---

## 2026-05-24 to 2026-06-14: the way to 1.0.0

- Done: releases by the press of a button, from 2026-05-24.
- Done: the license changed from AGPL-3.0 to Apache-2.0, as of
  `1.0.0-rc7` on 2026-05-29.
- Done: two silent faults, fixed in `1.0.0-rc12` on 2026-06-08. A plain
  method written over inherited overloads was dropped, and one mutable
  default was shared by every instance.
- Done: the generator of the documentation became a package of its own,
  `markwork`, on 2026-06-11.
- Published: two dev builds, the candidates `rc0` to `rc20`, and `1.0.0`
  on 2026-06-14.

---

## Before that

What was done is not on record here. PyPI has the versions:

| when | versions | uploads |
| --- | --- | ---: |
| April and May 2023 | `0.0.0` to `0.31.2` | 10 |
| September 2023 | `0.40.0` to `0.40.28` | 11 |
| July to November 2024 | `0.49.6` to `0.99.73` | 69 |
| April to December 2025 | `0.99.74` to `0.99.116` | 43 |
| January to May 2026 | `0.99.117` to `0.99.140` | 24 |
