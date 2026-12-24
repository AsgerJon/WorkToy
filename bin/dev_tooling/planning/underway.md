# Planned work: `UNDERWAY`

Brought up to date: 2026-12-24.

The items of planned work that stand at `UNDERWAY`: being built. It is
in the tree and in no build.

The items are written by `item_template.md`, beside this file, and
`planned_items.md` lists the files of the other statuses. An item that
changes its status is moved, whole, to the file of the new one, under
the heading of its area.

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

- Status: UNDERWAY
- Level: minor
- Scale: medium
- Release: 1.3.0
- Next: published with the next dev build of 1.3.0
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

## Testing and mutation testing

---

### Sweep `dispatch` and `mcls` whole

The sweeps of 1.2.3 ran over the files whose code changed, each whole.
The two packages as a whole were last swept on 2026-11-06, before
several kinds of method and the two fallbacks changed how their files
work together. A test added for one file may also have left an older
line without one, with coverage still complete.

- Status: UNDERWAY
- Level: none
- Scale: medium
- Release: 1.3.0
- Next: published with the next dev build of 1.3.0
- History:
  - 2026-11-22 UNDECIDED. Left undone in each sweep of 1.2.3.
  - 2026-12-24 UNDERWAY. The author asked for mutation testing. Swept
    whole by Cosmic Ray: `core`, `dispatch`, `desc` and `mcls`, and every
    leaf file whose code changed since 1.2.3, 5393 mutants. 286 survived,
    each read against its code: 38 were gaps in the tests, 37 of them
    recorded as equivalent before, and tests close them all. The files
    whose code or tests changed were swept again.
