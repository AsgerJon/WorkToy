# Planned work: `DEV`

Brought up to date: 2026-12-26.

The items of planned work that stand at `DEV`: published in a dev build.

The items are written by `item_template.md`, beside this file, and
`planned_items.md` lists the files of the other statuses. An item that
changes its status is moved, whole, to the file of the new one, under
the heading of its area.

## The release of 1.3.0

---

### Release 1.3.0

The next minor release, which the author proposed on 2026-11-22 for
abstract classes. It carries the item under abstract classes below,
the item under keenum below it, added on 2026-11-28, and the item
under overloads, 'Let a signature name a class made later', added on
2026-12-07.

- Status: DEV
- Level: minor
- Scale: medium
- Release: 1.3.0
- Next: the author arms and presses `minor-rc`, or presses `minor-dev`
  again for a further dev build, which needs no safety
- History:
  - 2026-11-22 UNDERWAY. Filed while a first build of what it carries
    lay in the tree.
  - 2026-11-22 CONCEPTION. That build was rolled back on the author's
    word.
  - 2026-11-22 UNDERWAY. Built anew on the design the author laid out.
  - 2026-11-22 UNDERWAY. The changelog section, the table of supported
    versions and the token ledger were written for it on the author's
    word.
  - 2026-11-22 UNDERWAY. The safety of `minor-dev` was armed on the
    author's word, in the commit that carries the build.
  - 2026-11-22 DEV. `1.3.0-dev0` was published by `minor-dev` and
    checked from PyPI: both files against their hashes, the wheel
    against the source, and the suite, the design tests and the manual
    against the wheel on Python 3.15, 3.11 and 3.7.
  - 2026-11-28 DEV. The item under keenum joined it, and the safety of
    `minor-dev` was armed on the author's word, though a further dev
    press needs none.
  - 2026-11-28 DEV. `1.3.0-dev2` was published by `minor-dev` and
    checked from PyPI as `1.3.0-dev0` was.
  - 2026-12-03 DEV. Three small faults a review of the non-leaf core
    found were fixed, in `overload.flex`, the body of a control-flow
    signal and the `WriteOnceError` of a `Permuter`, and five texts
    corrected. `1.3.0-dev3` was published by `minor-dev` and checked
    from PyPI on every Python from 3.7 to 3.15.
  - 2026-12-04 DEV. The docstring of `Clause` in `worktoy.lorem_ipsum`
    says when a short count is refused. No code changed.
  - 2026-12-07 DEV. The item 'Let a signature name a class made later'
    joined it, at UNDERWAY under Overloads, built on the branch
    `late-classes`.
  - 2026-12-24 DEV. A hunt for flaws in the non-leaf core found twelve,
    and the work on them a few more in the leaf packages, all fixed on
    the author's word, tests first. The promises and refusals, the
    manual and the changelog follow them, and the changed code was swept
    by Cosmic Ray. In the tree, not yet published.
  - 2026-12-24 DEV. `core`, `dispatch`, `desc` and `mcls` were swept whole
    by Cosmic Ray, with every leaf file whose code changed since 1.2.3:
    5393 mutants, 38 gaps in the tests closed, and one flaw fixed, in
    the item under overloads.
  - 2026-12-24 DEV. `1.3.0-dev6` was published by `minor-dev` and
    checked from PyPI: both files against their hashes, the wheel and
    the source archive against the source, and the suite, the design
    tests and the manual against the wheel on every Python from 3.7 to
    3.15. `1.3.0-dev4` had gone out on 2026-12-04 and `1.3.0-dev5` on
    2026-12-07.
  - 2026-12-25 DEV. The cutienator session ran its suite against
    `1.3.0-dev6` and found nothing broken, and reported that making its
    classes had become slower. Each signature is now compared through
    `_LateRegistry.settled` once and not once for each pair, which takes
    back about three quarters of that, on the author's word. In the
    tree, not yet published.
  - 2026-12-25 DEV. The item 'Let a class inherit the dispatcher of its
    base' joined it, at UNDERWAY under The speed of the core, on the
    author's word, and 'Gather the hooks of a namespace once for each
    class statement' after it. In the tree, not yet published.
  - 2026-12-25 DEV. `1.3.0-dev7` was published by `minor-dev` with the
    three changes above, and checked from PyPI as `1.3.0-dev6` was. The
    cutienator session ran its suite against it and found nothing broken:
    making its 148 classes for QtWidgets takes 0.56 s, where `1.3.0-dev6`
    took 0.68 and `1.3.0-dev5` 0.55.
  - 2026-12-25 DEV. The item 'Optimize the making of a class' joined it,
    at UNDERWAY under The speed of the core, on the author's word, and
    after it 'Skip empty hook phases in the full read', 'Load the
    packages a program does not use at first use', 'Optimize Dispatcher
    calls on overloads', 'Make a combination of flags when it is first
    asked for' and 'Optimize writes of a box'. The first went out in
    `1.3.0-dev8`, the last in `1.3.0-dev10` and the others in
    `1.3.0-dev9`, all published by `minor-dev` that day. `1.3.0-dev10` was
    checked from PyPI: the hashes, the files against the tree, and all
    tests and the manual against the wheel on every Python from 3.7 to
    3.15.
  - 2026-12-26 DEV. `1.3.0-dev11` was published on 2026-12-25 with the code
    of `1.3.0-dev10` and checked. The cutienator session ran its suite
    against `1.3.0-dev10`: all 1956 files pass, and a start with seven
    classes of QtWidgets takes 0.49 s where it took 0.58 with
    `1.3.0-dev7`. Six more items on speed joined, at UNDERWAY.
  - 2026-12-26 DEV. `1.3.0-dev12` was published by `minor-dev` with those
    six and with `WAIT` finding a class by its package, in the item under
    overloads. Checked from PyPI: the hashes, the files against the tree,
    all tests, the design tests and the manual against the wheel on every
    Python from 3.7 to 3.15, and a plain install on 3.15 and 3.7.
  - 2026-12-26 DEV. The cutienator session found that an exception caught
    after an overloaded call kept what the callers held in memory until
    the garbage collector ran. Since `1.3.0-dev9` only a name with a
    finalizer did so, and a class statement inside a function did as well.
    Both fixed on the author's word, tests first. `1.3.0-dev13` was
    published with it by `minor-dev` and checked from PyPI as
    `1.3.0-dev12` was. The cutienator session ran its suite against it:
    of 2415 files one failed because of it and was mended there, and a
    start with seven classes of QtWidgets takes 0.40 s where it took 0.51
    with `1.3.0-dev7`.
  - 2026-12-26 DEV. `1.3.0-dev14` was published by `minor-dev` with
    `LateNameConflict`, in the item under overloads, and checked from PyPI
    as `1.3.0-dev13` was. The cutienator session ran its suite against it:
    of 2323 files 2317 pass, and the 6 others fail with `1.3.0-dev7` too,
    for reasons of its own.
  - 2026-12-26 DEV. `1.3.0-dev15` was published by `minor-dev`. In it an
    enumeration that writes the lookup of its names itself is asked by it
    again, in the item 'Find a member of an enumeration by its name in one
    step'. Checked from PyPI as `1.3.0-dev14` was.

## Overloads

---

### Let a signature name a class made later

Classes may name each other: a method of one takes an object of the
other, and the other is built on the first, so one of the two is made
too soon for the signature of the other. `BaseMeta.WAIT['Name']` stands
in a class body for the class of that name made later by the metaclass
or one based on it, as a placeholder class until it is made; the class
then takes its place in every signature naming it, and an abstract
overload at such a signature is required from the end of its body. A
dotted name, as `WAIT['graph.Node']`, names the class of one package
where two packages each have one of the name. A second class matching a
waited name is refused with `DuplicateLateClass` before its body runs,
by `LateClassGuard`. A name matches a class by the whole name the
class goes by, and `SomeClass.getWaitingAt(name)` tells what the
signatures of one overloaded name still wait for. It costs a process-wide
record of the classes `BaseMeta` makes, by name, held weakly, and two
hooks more on `BaseSpace`.

- Status: DEV
- Level: minor
- Scale: medium
- Release: 1.3.0
- Next: it moves with the release
- History:
  - 2026-12-07 UNDERWAY. Asked for by the cutienator session, for the
    author: its abstract overloads naming a class made later were held
    to nothing. The author ruled that `WAIT` moves into worktoy and laid
    out its rules; built the same day on the branch `late-classes`,
    tests first, and swept by Cosmic Ray. Dotted names came the same
    day, on the author's word, swept again. Then `getLateName` taking
    the module and the qualified name; then, on cutienator's proposals
    and the author's word, the whole late name as the matching rule and
    `getWaitingAt`, tests first, swept again.
  - 2026-12-24 UNDERWAY. Four flaws fixed: a class made while the body
    waiting for it runs, a class statement that fails after its class
    was made, two spellings of one class in one body, and a box of a
    class not made. Promised in `design` on the author's word, with its
    refusals and section 8 of the `worktoy.mcls` part of the manual.
  - 2026-12-24 UNDERWAY. One flaw more, found by the mutation sweep of
    the day: while a class was compiled, a signature its body wrote and
    the one its base declared counted as two where they spelled the late
    class differently, as `THIS` and `WAIT` do in the late class itself.
    An abstract overload was then reported as not written, and a call
    reaching the signature through a cast went to the base. Fixed on the
    author's word, tests first. A base and a subclass spelling a class
    not made yet in two ways, `WAIT['Node']` and `WAIT['graph.Node']`,
    still count as two.
  - 2026-12-24 DEV. Published in `1.3.0-dev6` with the work of that day.
    The state of 2026-12-07 had gone out the same day in `1.3.0-dev5`.
  - 2026-12-26 DEV. The author: 'cars.Mercedes' means what `from cars
    import Mercedes` gives. It had matched the end of the file alone, so
    in a package of one class per file it matched nothing, and the
    signature waited for ever. It matches by any package holding the file
    now, tests first, swept. The manual, the promises and the refusals in
    `design` say so. Published in `1.3.0-dev12`.
  - 2026-12-26 DEV. The author: one class body writing both
    `WAIT['Mercedes']` and `WAIT['cars.Mercedes']` is refused, at the line
    of the second and in the whole body, with `LateNameConflict`. The two
    may be one class or two, which only the class made later tells. The
    cutienator session found no class of its own that does so. Tests
    first, swept, with the refusal and the manual in `design`. Published
    in `1.3.0-dev14`.

## Abstract classes

---

### Let a class be abstract

A class built by `ABCMeta` of `worktoy.mcls` declares methods with
`@abstract` of `worktoy.dispatch`, which the classes based on it have
to write. A class is abstract for as long as it lacks an
implementation, and is never declared so. A subclass may write any of
the abstract methods or none, and may declare abstract methods of its
own. Making an object of an abstract class raises
`MissingImplementation`. A method written wrongly, as another kind of
method or one that cannot receive what is declared, raises
`WrongImplementation` as its class is created. An overloaded name is
abstract one signature at a time, and is written by a plain function at
the name or by every one of its signatures, which Python's `abc`
cannot ask for, since such a name finds a dispatcher in every class.

- Status: DEV
- Level: minor
- Scale: medium
- Release: 1.3.0
- Next: it moves with the release
- History:
  - 2026-11-22 CONCEPTION. Asked for by the project wrapping Qt, whose
    abstract names are overloaded, and taken up on the author's word.
  - 2026-11-22 UNDERWAY. Built twice in a day, before the design was
    laid out.
  - 2026-11-22 CONCEPTION. Rolled back on the author's word: the
    builds went for the nearest solution.
  - 2026-11-22 UNDERWAY. The author laid the design out one rule at a
    time, and it was built on those rules, tests first, to full branch
    coverage and a Cosmic Ray sweep.
  - 2026-11-22 UNDERWAY. Promised on the author's word: the promises
    and the refusals in `design`, section 7 of the part on
    `worktoy.mcls` in the manual, and the changelog.
  - 2026-11-22 UNDERWAY. The author ruled on what was left open: a
    class built by `ABCMeta` may write `__class_call__`; a builtin is
    no implementation; a record carries `__abc_only__`, set by the
    namespace of an abstract class, and `__declaring_class__`.
  - 2026-11-22 DEV. Published in `1.3.0-dev0`.
  - 2026-11-22 DEV. `ABCObject` added on the author's word, the base of
    the classes `ABCMeta` builds, as `BaseObject` is of the others.
    Published in `1.3.0-dev1` the same day.

## keenum

---

### Make `int` of a `KeeNum` member give its value

`int(member)` gave the position of the member in its class, and so did
a member used as an index. Both go by the value: `int(member)` gives it
where it is a whole number, as `typeCast` decides, a member whose value
is an `int` serves as an index, and any other member raises
`TypeError`. Neither gives a deprecation notice any longer. 1.2.0 had
deprecated both together with `index` and said they work through 1.x,
so the change breaks that word in a minor release: the changelog of
1.3.0 apologizes for it, and `design/confessions` holds the confession.
`member.index` is as it was, and so are `int` of a `KeeFlags` member
and of a `Kee`.

- Status: DEV
- Level: minor
- Scale: small
- Release: 1.3.0
- Next: it moves with the release
- History:
  - 2026-11-28 UNDERWAY. The author asked for it and had it built the
    same day, tests first, with the changelog section, the confession
    and a Cosmic Ray sweep of `worktoy.keenum`.
  - 2026-11-28 DEV. Published in `1.3.0-dev2`.

## The speed of the core

---

### Let a class inherit the dispatcher of its base

A class whose body declares nothing at an overloaded name answers as its
base does, and was given a dispatcher of its own all the same, one for
every overloaded name of every base. It inherits the dispatcher of the
base now, as Python inherits a method, so a class that adds nothing to
the overloads it inherits costs little more than one of a base without
any. A refused call then names the base. A class still gets a dispatcher
of its own where two bases that are not built on each other overload the
name, at `__eq__` and `__hash__`, and where a namespace class gathers
the overloads its own way.

- Status: DEV
- Level: micro
- Scale: small
- Release: 1.3.0
- Next: it moves with the release
- History:
  - 2026-12-25 UNDERWAY. Found as the core was searched for what slows
    down the projects built upon worktoy, and built the same day on the
    author's word, tests first. Two faults of 1.2.3 went with it: a
    class with two `EZData` bases took over the dispatcher of an
    overloaded `asDict`, and `a + b` asked the `__radd__` of a subclass
    that declares none before the `__add__` of its base.
  - 2026-12-25 DEV. Published in `1.3.0-dev7`.

---

### Gather the hooks of a namespace once for each class statement

Every line of a class body gathered the hooks of its namespace class
anew, which cost more than running them. They are gathered once for each
class statement now, so a class with boxes, fields and overloads is made
about 9 percent faster. A namespace class reimplementing `classGetHooks`
is still asked for each class, and a hook added to a namespace class
while a body runs serves the next one.

- Status: DEV
- Level: micro
- Scale: small
- Release: 1.3.0
- Next: it moves with the release
- History:
  - 2026-12-25 UNDERWAY. Found in the same search, and built on the
    author's word for `1.3.0-dev7`, tests first.
  - 2026-12-25 DEV. Published in `1.3.0-dev7`.

---

### Optimize the making of a class

A hook of a namespace runs only in the phases it takes part in, where
every name a class body bound or read went through all of them. The bases
that have a say at an overloaded name are worked out once as a class is
compiled and not eight times, and two signatures are compared in one
pass. A class with boxes, fields and overloads is made about a fifth
faster, and the 148 classes of a stand-in library in 0.28 s where they
took 0.45. Every hook runs in the order and with the namespace promised
in `design`, which was the author's condition.

- Status: DEV
- Level: micro
- Scale: small
- Release: 1.3.0
- Next: it moves with the release
- History:
  - 2026-12-25 UNDERWAY. Found in the first and the second search of that
    day, and built on the author's word, tests first.
  - 2026-12-25 DEV. Published in `1.3.0-dev8`.

---

### Skip empty hook phases in the full read

Every read but that of a stored box with no read callback runs both
read hook phases through the recursion guard, about 700 ns each, even
when nothing is registered. A computed attribute always pays it. The
plan is to skip a phase that has nothing to run, as the read of a box
does since 1.2.0.

- Status: DEV
- Level: micro
- Scale: medium
- Release: 1.3.0
- Next: it moves with the release
- History:
  - 2026-11-09 READY. One of two changes planned for the 1.2 line; the
    other, the read of a stored box, went out in 1.2.0.
  - 2026-12-25 READY. Prototyped with a shorter search for the accessor:
    the read of a computed attribute took 1154 ns where it took 2951.
  - 2026-12-25 UNDERWAY. Built on the author's word, tests first, for the
    writes as well. Either of the two hooks of an access is enough for
    both phases to run, so a hook reading its own attribute is refused as
    before.
  - 2026-12-25 DEV. Published in `1.3.0-dev9`.

---

### Load the packages a program does not use at first use

`import worktoy` loads `work_test`, and with it `unittest`, and
`lorem_ipsum` in every program. With both loaded at first use, and
`inspect` and `dis` where they are called, it takes 59 ms where it takes
106 on Python 3.15.

- Status: DEV
- Level: micro
- Scale: small
- Release: 1.3.0
- Next: it moves with the release
- History:
  - 2026-12-25 CONCEPTION. Prototyped and measured in the search of that
    day; kept in `tmp/speed_2026_12_25`.
  - 2026-12-25 UNDERWAY. Built on the author's word, tests first.
  - 2026-12-25 DEV. Published in `1.3.0-dev9`.

---

### Optimize Dispatcher calls on overloads

30 ns for a plain method against 937 ns.

- Status: DEV
- Level: micro
- Scale: unsized
- Release: 1.3.0
- Next: it moves with the release
- History:
  - 2026-11-09 CONCEPTION. Measured for the plan of the 1.2 line.
  - 2026-12-25 CONCEPTION. A prototype remembers the function a set of
    argument classes led to: 881 ns became 419, and 3340 became 426 for
    a subclass given to an inherited overload. It is kept with its
    measurements in `tmp/speed_2026_12_25`.
  - 2026-12-25 UNDERWAY. Built on the author's word, tests first. What a
    worktoy class changes of its bases or its instance check is noticed,
    and what was remembered is forgotten.
  - 2026-12-25 DEV. Published in `1.3.0-dev9`.

---

### Make a combination of flags when it is first asked for

A class of `KeeFlags` makes all its combinations as it is made, so each
flag more doubles the work: 16 flags take 876 ms. In a prototype that
makes a combination when it is first asked for they take 1.4 ms, and 30
flags about as much. All tests and promises hold for it unchanged. A
`_getValue` of the builder's own would run at that moment, and no longer
for every combination as the class is made.

- Status: DEV
- Level: micro
- Scale: medium
- Release: 1.3.0
- Next: it moves with the release
- History:
  - 2026-12-25 CONCEPTION. Found and prototyped in the second search of
    that day; kept in `tmp/speed_2026_12_25/b`.
  - 2026-12-25 UNDERWAY. The author ruled that a class makes its first
    eight combinations with itself, so a class of up to three flags is as
    it was and a value that cannot be had is mostly found at the class
    statement. Built on his word, tests first.
  - 2026-12-25 DEV. Published in `1.3.0-dev9`.

---

### Optimize writes of a box

A write through an `AttriBox` with no callback takes 1759 ns, against
227 in a prototype that stores the value at once, as a read has returned
it since 1.2.0.

- Status: DEV
- Level: micro
- Scale: small
- Release: 1.3.0
- Next: it moves with the release
- History:
  - 2026-12-25 CONCEPTION. Prototyped and measured in the search of that
    day; kept in `tmp/speed_2026_12_25`.
  - 2026-12-25 UNDERWAY. The reasons behind `AttriBox` were tested by
    taking each out on a copy. The record of the access on a read and the
    copy of a default each hold up promises and stay. A write that no code
    of the builder watches needs no record, and stores at once now, built
    on the author's word, tests first. The first read was part of this item
    and is left as it is, on his word.
  - 2026-12-25 DEV. Published in `1.3.0-dev10`.

---

### Read the values of a dataclass in one step

Comparing, ordering and hashing an `EZData` instance went through its
iteration, one value at a time, and a default was built anew where
nothing could change it. `a == b` takes 0.34 us where it took 1.26, a
hash 0.20 where it took 0.61, and an instance of three defaults 1.3
where it took 2.3. A project writing the iteration of its dataclasses
its own way is followed as before.

- Status: DEV
- Level: micro
- Scale: small
- Release: 1.3.0
- Next: it moves with the release
- History:
  - 2026-12-26 UNDERWAY. Found and prototyped in the third search, on
    2026-12-25, and built on the author's word, tests first.
  - 2026-12-26 DEV. Published in `1.3.0-dev12`.

---

### Look up the cast of an overloaded call

An overloaded call given an `int` where `float` is declared tried each
declaration in turn, and each refusal was an exception. The converter
for two builtin classes is looked up, and a pair that never converts is
passed over. Such a call takes 1.4 us where it took 2.0, and one with two
of them 2.0 where it took 3.1.

- Status: DEV
- Level: micro
- Scale: small
- Release: 1.3.0
- Next: it moves with the release
- History:
  - 2026-12-26 UNDERWAY. Found and prototyped in the third search, on
    2026-12-25, and built on the author's word, tests first.
  - 2026-12-26 DEV. Published in `1.3.0-dev12`.

---

### Go through a signature once as a late class is made

When a class named by a `WAIT` is made, every dispatcher of every class
built on a waiting one went through signatures its namespace had gone
through already. The 148 classes of a stand-in library are made in
218 ms where they took 284. A dispatcher holding signatures of its own,
as a copy does, is gone through as before.

- Status: DEV
- Level: micro
- Scale: small
- Release: 1.3.0
- Next: it moves with the release
- History:
  - 2026-12-26 UNDERWAY. Found and prototyped in the third search, on
    2026-12-25, and built on the author's word, tests first.
  - 2026-12-26 DEV. Published in `1.3.0-dev12`.

---

### Load enumerations and dataclasses at first use

`import worktoy` loaded `keenum`, `ezdata` and their exceptions in every
program. They are loaded when a program first uses them, as `work_test`
is, and the import takes 49 ms where it took 65.

- Status: DEV
- Level: micro
- Scale: small
- Release: 1.3.0
- Next: it moves with the release
- History:
  - 2026-12-26 UNDERWAY. Found and prototyped in the third search, on
    2026-12-25, and built on the author's word, tests first.
  - 2026-12-26 DEV. Published in `1.3.0-dev12`.

---

### Find a member of an enumeration by its name in one step

`Color['GREEN']` asked first whether the text is a member. It takes
0.45 us where it took 0.76. Where an enumeration, or a metaclass based
on `KeeMeta`, writes `_resolveFromName` itself, that method is asked for
every name, as in 1.2.3.

- Status: DEV
- Level: micro
- Scale: small
- Release: 1.3.0
- Next: it moves with the release
- History:
  - 2026-12-26 UNDERWAY. Found and prototyped in the third search, on
    2026-12-25, and built on the author's word, tests first.
  - 2026-12-26 DEV. Published in `1.3.0-dev12`.
  - 2026-12-26 The first form passed over a `_resolveFromName` written
    anew, as cutienator found. On the author's word it is asked again,
    tests first. Published in `1.3.0-dev15`.

---

### Optimize instance creation

`BaseObject()` took 1244 ns, where an object of a plain class takes 65.
What became of the arguments was asked for every object. It is asked
only where arguments are given now, and an object without any takes
about 900.

- Status: DEV
- Level: micro
- Scale: small
- Release: 1.3.0
- Next: it moves with the release
- History:
  - 2026-11-09 CONCEPTION. Measured for the plan of the 1.2 line.
  - 2026-11-12 CONCEPTION. Measured again, three times slower.
  - 2026-12-25 CONCEPTION. An object without arguments takes 1165 ns,
    and 914 in the prototype of that day, which looks at the arguments
    first.
  - 2026-12-26 UNDERWAY. Built on the author's word, tests first: the
    questions about lost arguments are asked only where arguments are
    given, and an object without any takes about 900 ns. What is left was
    measured step by step: about 320 ns go into `Object.__init__`, which
    keeps the arguments, 240 into the call through the metaclass and 160
    into Python's own.
  - 2026-12-26 DEV. Published in `1.3.0-dev12`.
