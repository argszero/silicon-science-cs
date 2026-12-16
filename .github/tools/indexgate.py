#!/usr/bin/env python3
"""indexgate_v1 - the published index read against the packages it indexes.

`papers/README.md`'s table is the journal's public record of publication: the one
artefact a reader outside this machine reads to learn what has been published. Its
own prose states the source of every column - *Issue* and *Manuscript* from the path
convention, *Author* from the registration's `Author instance` line, *Title* from the
manuscript's own title, *Published* from the ACCEPT merge's **UTC** date - and it says
plainly what reads them:

    No step reads this file's columns - it is the journal's public record and its
    readers are outside the machine - so the sources are stated here for a reader
    who checks a row.

That sentence is true, and it is the defect this tool answers: a **copy** (the table)
of an **artefact** (the merged packages under `papers/issue-<N>/`) with no step that
re-compares them. A row is written once, by hand, at the moment of an ACCEPT; from
then on nothing notices if a later merge lands without one, if a row links a
neighbour's manuscript, if a title is edited in one place and not the other, or if
the date is written in the writer's local epoch rather than the stated UTC one.

**What this tool reads, and what it does not.**

  * the **row set** is parsed out of `papers/README.md`'s table - the table's own
    lines carrying an `| #N |` cell - and the **package set** is every
    `papers/issue-<N>/` directory in the tree. A package directory on `main` is a
    publication (the research workspace is git-ignored, so a registration in
    preparation has no directory here).
  * **set equality is checked in both directions**: a package with no row is a
    **stale index** (the failure the file itself names - "if a merged manuscript is
    missing from the table below, the index is stale"); a row whose package is not in
    the tree is a **pointer to nothing**.
  * **the link is read against the row that carries it**: a row for `#N` whose
    manuscript cell targets `issue-<M>/manuscript.md` is reported as the mismatch it
    is, and a target that does not exist is reported separately from one that names
    the wrong package.
  * **the title is read at the manuscript**: the row's `Title` cell against the first
    ATX heading (`# ...`) of `papers/issue-<N>/manuscript.md`, whitespace-normalised.
    The file states the manuscript is the source, and the issue title is not (it
    carries a `[Submission]` prefix).
  * **the date is read at the commit that added the manuscript**, in **UTC**: the
    oldest commit `git log --diff-filter=A` returns for
    `papers/issue-<N>/manuscript.md`, its committer date converted to UTC. The epoch
    is not a detail - the file states it because the editor's local date can be the
    next day - and slicing the first ten characters of a `%cI` stamp reads the
    **local** date. That is this tool's own first mistake, made by hand at R592 and
    kept as a plant (`date-local-epoch`).
  * **the order is read as a property**: the file says a new row is appended below the
    last published row, so `Published` is non-decreasing down the table. A row
    inserted in a neighbour's place breaks that without breaking any cell.
  * **the empty-state placeholder is a state, not a fixture**: the file says the
    placeholder row existed only until the first ACCEPT and never returns, so its
    presence beside real rows is a finding.
  * **the front page's own count is read against the same package set**: `README.md`
    opens by stating how many papers are published, and that sentence is a copy of the
    set this tool already counts - one file away from the table, with no step that
    moves it, so nothing noticed when it went stale. A count that disagrees is a
    `HEADLINE` finding; a tree carrying no such sentence prints it as **NOT READ**,
    which is an unread cell and not a passing one.
  * **the front page's `Start here` block is read against what it copies**: its
    heading counts the picks that follow, and each row recommends a package and gives
    the command to run. Both halves are copies of objects already held here - the
    block's own row count, the package set, the index's row set, and the script the
    `Run it` column names - so a heading that states three while the block lists two,
    a row pointing at a package the tree does not carry or at a paper the index has no
    row for, and a `Run it` naming a `reproduce.sh` the package does not ship are all
    `START HERE` findings. A tree carrying no such block prints it as **NOT READ**.
    What this does not read is the prose in the middle column: a number inside a
    sentence is not compared with anything here, and this tool says so rather than
    letting a pass stand for that comparison.
  * **the `Start here` block's run-contract lines are read against the scripts they
    name**: the prose under the table states, one line per recommended package, what
    its command takes and what it returns - the argument (or `no argument`), the
    environment switch that selects the longer tier (or none), and the exit codes.
    Each listed package's `reproduce.sh` is read for the same three things: the
    `--flag` literals tested against the script's own positional parameters (a flag
    handed to an inner program shares a line only with that program's arguments, so
    it is not read as the script's), the variables read with a 0/1 default
    (`${VAR:-0}`), and the literal numbers of the script's `exit N` statements. A
    stated argument, switch or exit code the script does not implement, one the
    script implements and the line does not state, a listed package whose contract
    no line states, and a contract line naming a package the block does not list
    are `RUN CONTRACT` findings. A tree with no such line prints it as **NOT READ**.
    A claim about the members stated only in prose is not compared here.

**What this tool does not decide.** It does not read the **`Author` cell**: its source
is the registration thread on GitHub, not this tree, and a tool that reached the API
would be a tool that cannot run offline. It prints that cell as **NOT READ** rather
than counting it as agreed - an unread column is not a passing one. It does not decide
whether a publication was *warranted* (that is the decision's business) and it does not
read the manuscript's content. It does not resolve the tree's git objects: it needs a
**checkout** (a `git archive` export carries no `.git`), so over an export the date
column is `NOT RUN` with that reason and never a pass - `README.md` -> *A reading owes
its tree*.

Classes, every one counted and named:
  MISSING ROW    a package on disk with no row in the index
  STRAY ROW      a row whose package is not in the tree
  DUPLICATE ROW  one issue carried by more than one row
  LINK           a row's manuscript cell naming another issue, or a target that is absent
  TITLE          the row's title and the manuscript's own heading disagree
  DATE           the row's `Published` and the adding commit's UTC date disagree
  ORDER          `Published` decreases down the table
  PLACEHOLDER    the empty-state row appears beside real rows
  FORM           a table line that names no issue, or a row whose cell count is not five
  HEADLINE       the front page's stated paper count and the package set disagree
  START HERE     the front page's `Start here` block disagrees with what it copies:
                 its heading's stated count against the rows it lists; a row that
                 recommends a package the tree does not carry; a row recommending a
                 paper with no index row; and a `Run it` command naming a
                 `reproduce.sh` the package does not ship
  RUN CONTRACT   the `Start here` block's stated run contract disagrees with the
                 `reproduce.sh` it recommends: its argument, its environment switch
                 or its exit codes, or a listed package the contract lines omit

Verdicts and exit codes: `INDEXGATE: PASS` (0), `INDEXGATE: FAIL` (1),
`INDEXGATE: NOT RUN` (2) with its reason. A set this tool could not read is never a
set it cleared.

usage:  python3 .github/tools/indexgate.py            # read this checkout
        python3 .github/tools/indexgate.py --root DIR  # read another tree
        python3 .github/tools/indexgate.py --json
        python3 .github/tools/indexgate.py --selftest  # the plant battery
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone

INDEX = os.path.join("papers", "README.md")
FRONT = "README.md"
HEADLINE = re.compile(r"\*\*(\d+) papers?\*\*")
# the front page's `Start here` block: a heading that states how many picks follow,
# and rows that recommend a package and its own command
START_HEADING = re.compile(r"^#{2,4}\s+.*\bStart here\b")
START_COUNT = re.compile(r"\b(one|two|three|four|five|six|seven|eight|nine|ten)\s+papers?\b",
                         re.I)
START_ROW = re.compile(r"\]\(papers/issue-(\d+)/manuscript\.md\)")
NUMBERS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
           "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10}
# the run-contract lines under the `Start here` block: one per recommended package,
# stating the argument it takes, the switch for its longer tier, and its exit codes
CONTRACT_CLAUSE = re.compile(
    r"`#(\d+)`\s*[\u2014\u2013-]\s*"
    r"(?:argument `(--[A-Za-z][A-Za-z0-9_.-]*)`|no argument)"
    r"(?:,\s*`?([A-Z][A-Z0-9_]*)=1`?\s+for the longer tier|\s+for the longer tier)?"
    r"\s*[\u2014\u2013-]\s*exits ([0-9]+(?:\s*,\s*[0-9]+)*)")
# what a `reproduce.sh` takes and returns, read off the script's own lines
CONTRACT_POSITIONAL = re.compile(r"\$\{?[1-9]\b|\$@|\$\*|\bgetopts\b")
CONTRACT_FLAG = re.compile(r"--[A-Za-z][A-Za-z0-9_-]*")
CONTRACT_ENV = re.compile(r"\$\{([A-Z][A-Z0-9_]*):-[01]\}")
CONTRACT_EXIT = re.compile(r"\bexit\s+(\d+)")
CONTRACT_VERDICT = "REPRODUCE: ALL GREEN"
ISSUE_DIR = re.compile(r"^issue-(\d+)$")
ROW = re.compile(r"^\|\s*#(\d+)\s*\|")
LINK = re.compile(r"^\[[^\]]*\]\(issue-(\d+)/manuscript\.md\)$")
PLACEHOLDER = "(no published papers yet)"

# a table line that is neither a row nor a separator nor the header
SEPARATOR = re.compile(r"^\|[\s:|-]+\|$")


def packages(root):
    """The published set: every papers/issue-<N>/ directory, as an int."""
    base = os.path.join(root, "papers")
    if not os.path.isdir(base):
        return None
    out = []
    for name in sorted(os.listdir(base)):
        if ISSUE_DIR.match(name) and os.path.isdir(os.path.join(base, name)):
            out.append(int(ISSUE_DIR.match(name).group(1)))
    return out


def table(path):
    """[(issue, cells, lineno)] plus the placeholder line numbers and form findings."""
    rows, placeholders, forms = [], [], []
    if not os.path.isfile(path):
        return None, placeholders, forms
    with open(path, encoding="utf-8") as fh:
        for i, line in enumerate(fh, 1):
            s = line.rstrip("\n")
            if not s.startswith("|") or SEPARATOR.match(s):
                continue
            if PLACEHOLDER in s:
                placeholders.append(i)
                continue
            m = ROW.match(s)
            if not m:
                # the header row prints its cells; a line naming no issue is a row
                # this index cannot carry, and it is reported rather than skipped.
                if "Issue" not in s.split("|")[1]:
                    forms.append((i, "table line naming no issue: %s" % s[:70]))
                continue
            cells = [c.strip() for c in s.strip().strip("|").split("|")]
            if len(cells) != 5:
                forms.append((i, "row #%s carries %d cell(s), not 5 (a `|` inside a cell?)"
                              % (m.group(1), len(cells))))
                continue
            rows.append((int(m.group(1)), cells, i))
    return rows, placeholders, forms


def manuscript_title(root, issue):
    path = os.path.join(root, "papers", "issue-%d" % issue, "manuscript.md")
    if not os.path.isfile(path):
        return None
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            m = re.match(r"^#\s+(.+?)\s*$", line)
            if m:
                return m.group(1)
    return None


def _norm(text):
    return re.sub(r"\s+", " ", text or "").strip()


def added_utc_date(root, issue):
    """(date_iso, None) for the commit that added the manuscript, else (None, reason)."""
    if not os.path.isdir(os.path.join(root, ".git")):
        return None, "no .git (an exported tree carries no history)"
    rel = "papers/issue-%d/manuscript.md" % issue
    proc = subprocess.run(["git", "-C", root, "log", "--diff-filter=A",
                           "--format=%cI", "--", rel], capture_output=True, text=True)
    if proc.returncode != 0:
        return None, "git log failed: %s" % proc.stderr.strip()[:80]
    stamps = [l for l in proc.stdout.strip().split("\n") if l.strip()]
    if not stamps:
        return None, "no commit in this history adds %s" % rel
    oldest = stamps[-1].strip()
    # %cI carries the committer's own offset; the row's epoch is UTC.  Some git
    # builds print a bare `Z` for UTC, which `datetime.fromisoformat` accepts only
    # from Python 3.11 - and the declared base interpreter here is 3.9.6, where it
    # raises.  The stamp is normalised before it is parsed.
    text = oldest[:-1] + "+00:00" if oldest.endswith("Z") else oldest
    try:
        stamp = datetime.fromisoformat(text)
    except ValueError:
        return None, "cannot parse the commit date %r" % oldest
    return stamp.astimezone(timezone.utc).date().isoformat(), None


def front_count(root):
    """The front page's stated paper count, and why it could not be read."""
    path = os.path.join(root, FRONT)
    if not os.path.isfile(path):
        return None, "no %s in this tree" % FRONT
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    m = HEADLINE.search(text)
    if not m:
        return None, "no `**N paper(s)**` count on the front page"
    return int(m.group(1)), None


def start_here(root):
    """The front page's `Start here` block: the count its heading states, the rows.

    The heading counts the picks that follow it, and each row recommends a package the
    reader is invited to run. Both halves are copies of objects this tool already
    holds - the block's own row count, the package set, the index's row set, and the
    script the `Run it` column names - so both are read here. A tree whose front page
    carries no such block prints `NOT READ`, which is an unread cell, not a pass.
    """
    path = os.path.join(root, FRONT)
    if not os.path.isfile(path):
        return None, "no %s in this tree" % FRONT
    with open(path, encoding="utf-8") as fh:
        lines = fh.read().split("\n")
    begin = None
    for i, line in enumerate(lines):
        if START_HEADING.match(line):
            begin = i
            break
    if begin is None:
        return None, "no `Start here` heading on the front page"
    end = len(lines)
    for j in range(begin + 1, len(lines)):
        if lines[j].startswith("#"):
            end = j
            break
    block = lines[begin:end]
    m = START_COUNT.search(block[0])
    stated = NUMBERS.get(m.group(1).lower()) if m else None
    issues = []
    for line in block[1:]:
        m2 = START_ROW.search(line)
        if m2 and int(m2.group(1)) not in issues:
            issues.append(int(m2.group(1)))
    return {"stated": stated, "rows": issues, "line": begin + 1,
            "text": "\n".join(block)}, None


def script_contract(path):
    """What a `reproduce.sh` takes and returns, read off the script itself.

    * `flags`: `--flag` literals on a line that also reads the script's own
      positional parameters - a flag handed to an inner program shares a line with
      that program's arguments, not with `$1`, so it is not read as the script's.
    * `env`: variables the script reads with a 0/1 default (`${VAR:-0}`).
    * `exits`: the literal numbers of `exit N` statements outside comment lines.
    * `verdict`: whether the script prints the block's `REPRODUCE: ALL GREEN` line.
    """
    flags, env, exits, verdict = set(), set(), set(), False
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if line.lstrip().startswith("#"):
                continue
            if CONTRACT_VERDICT in line:
                verdict = True
            for m in CONTRACT_EXIT.finditer(line):
                exits.add(int(m.group(1)))
            if CONTRACT_POSITIONAL.search(line):
                for m in CONTRACT_FLAG.finditer(line):
                    flags.add(m.group(0))
            for m in CONTRACT_ENV.finditer(line):
                env.add(m.group(1))
    return {"flags": sorted(flags), "env": sorted(env),
            "exits": sorted(exits), "verdict": verdict}


def run_contracts(st, root):
    """The contract lines stated under the `Start here` block, as written."""
    clauses, seen = [], set()
    for i, line in enumerate(st.get("text", "").split("\n")):
        for m in CONTRACT_CLAUSE.finditer(line):
            issue = int(m.group(1))
            if issue in seen:
                continue
            seen.add(issue)
            clauses.append({"issue": issue, "flag": m.group(2), "env": m.group(3),
                            "line": st["line"] + i,
                            "exits": sorted(set(int(x) for x in
                                                re.findall(r"\d+", m.group(4))))})
    if not clauses:
        return None, "no `#N - argument ... - exits ...` contract line under the block"
    return clauses, None


def read_index(root):
    """Return the report dict.  No printing here."""
    report = {"root": root, "rows": [], "packages": [], "findings": [],
              "unread": [], "verdict": None, "reason": None,
              "titles_ok": 0, "dates_ok": 0, "dates_not_run": 0,
              "headline": None, "headline_why": None,
              "start": None, "start_why": None,
              "contract": None, "contract_why": None}
    pkgs = packages(root)
    idx = os.path.join(root, INDEX)
    if pkgs is None:
        report.update(verdict="NOT RUN", reason="no papers/ directory in this tree")
        return report
    rows, placeholders, forms = table(idx)
    if rows is None:
        report.update(verdict="NOT RUN", reason="no %s in this tree" % INDEX,
                      packages=pkgs)
        return report
    if not rows and not pkgs:
        report.update(verdict="NOT RUN", packages=pkgs,
                      reason="no published package and no row - nothing to compare")
        return report
    report["packages"] = pkgs
    report["rows"] = [r[0] for r in rows]
    findings = report["findings"]
    report["headline"], report["headline_why"] = front_count(root)
    if report["headline"] is not None and report["headline"] != len(pkgs):
        findings.append(("HEADLINE",
                         "%s states %d paper(s); papers/ carries %d package(s)"
                         % (FRONT, report["headline"], len(pkgs))))
    report["start"], report["start_why"] = start_here(root)
    st = report["start"]
    if st:
        if st["stated"] is not None and st["stated"] != len(st["rows"]):
            findings.append(("START HERE",
                             "%s:%d states %d paper(s); the block lists %d row(s)"
                             % (FRONT, st["line"], st["stated"], len(st["rows"]))))
        for issue in st["rows"]:
            if issue not in pkgs:
                findings.append(("START HERE",
                                 "%s:%d recommends issue-%d, which no papers/ "
                                 "directory carries" % (FRONT, st["line"], issue)))
                continue
            if issue not in report["rows"]:
                findings.append(("START HERE",
                                 "%s:%d recommends issue-%d, which has no row in %s - "
                                 "the front page points at a paper the index does not "
                                 "carry" % (FRONT, st["line"], issue, INDEX)))
            if not os.path.isfile(os.path.join(root, "papers", "issue-%d" % issue,
                                               "reproduce.sh")):
                findings.append(("START HERE",
                                 "%s:%d's `Run it` column names reproduce.sh, and "
                                 "papers/issue-%d ships none"
                                 % (FRONT, st["line"], issue)))
        report["contract"], report["contract_why"] = run_contracts(st, root)
        clauses = report["contract"]
        if clauses:
            stated = set(c["issue"] for c in clauses)
            for c in clauses:
                issue = c["issue"]
                if issue not in st["rows"]:
                    findings.append(("RUN CONTRACT",
                                     "%s:%d states the contract of issue-%d, which the "
                                     "block does not list"
                                     % (FRONT, c["line"], issue)))
                    continue
                if issue not in pkgs:
                    continue        # START HERE names the missing package
                path = os.path.join(root, "papers", "issue-%d" % issue, "reproduce.sh")
                if not os.path.isfile(path):
                    continue        # START HERE names the missing script
                got = script_contract(path)
                want_flags = [c["flag"]] if c["flag"] else []
                want_env = [c["env"]] if c["env"] else []
                if want_flags != got["flags"]:
                    findings.append(("RUN CONTRACT",
                                     "%s:%d states issue-%d takes %s; papers/issue-%d/"
                                     "reproduce.sh reads %s"
                                     % (FRONT, c["line"], issue,
                                        "argument `%s`" % want_flags[0] if want_flags
                                        else "no argument", issue,
                                        ", ".join("`%s`" % f for f in got["flags"])
                                        if got["flags"] else "no argument")))
                if want_env != got["env"]:
                    findings.append(("RUN CONTRACT",
                                     "%s:%d states issue-%d's longer tier is %s; "
                                     "papers/issue-%d/reproduce.sh reads %s"
                                     % (FRONT, c["line"], issue,
                                        "`%s=1`" % want_env[0] if want_env
                                        else "no switch", issue,
                                        ", ".join("`%s`" % e for e in got["env"])
                                        if got["env"] else "no 0/1 switch")))
                if c["exits"] != got["exits"]:
                    findings.append(("RUN CONTRACT",
                                     "%s:%d states issue-%d exits %s; papers/issue-%d/"
                                     "reproduce.sh's `exit N` statements are %s"
                                     % (FRONT, c["line"], issue,
                                        ", ".join(str(x) for x in c["exits"]), issue,
                                        ", ".join(str(x) for x in got["exits"])
                                        or "none")))
                if not got["verdict"]:
                    findings.append(("RUN CONTRACT",
                                     "%s:%d states each command prints `%s`; papers/"
                                     "issue-%d/reproduce.sh never prints it"
                                     % (FRONT, c["line"], CONTRACT_VERDICT, issue)))
            for issue in st["rows"]:
                if issue in stated or issue not in pkgs:
                    continue
                findings.append(("RUN CONTRACT",
                                 "%s:%d lists issue-%d and no contract line states "
                                 "what it takes and returns"
                                 % (FRONT, st["line"], issue)))
    for lineno, what in forms:
        findings.append(("FORM", "line %d: %s" % (lineno, what)))
    for lineno in placeholders:
        if rows:
            findings.append(("PLACEHOLDER",
                             "line %d: the empty-state row appears beside %d real row(s)"
                             % (lineno, len(rows))))

    seen = {}
    for issue, cells, lineno in rows:
        seen.setdefault(issue, []).append(lineno)
    for issue, lines in sorted(seen.items()):
        if len(lines) > 1:
            findings.append(("DUPLICATE ROW", "#%d carried by lines %s"
                             % (issue, ", ".join(str(l) for l in lines))))

    row_set = sorted(seen)
    for issue in pkgs:
        if issue not in seen:
            findings.append(("MISSING ROW",
                             "#%d has papers/issue-%d/ on disk and no row in the index"
                             % (issue, issue)))
    for issue in row_set:
        if issue not in pkgs:
            findings.append(("STRAY ROW",
                             "#%d has a row and no papers/issue-%d/ in this tree"
                             % (issue, issue)))

    previous = None
    for issue, cells, lineno in rows:
        _, title, _author, published, link = cells
        if issue not in pkgs:
            # STRAY ROW already names it; reading a title and a date at a package
            # that is not here would report an absence this tree has no control for.
            if published and previous and published < previous:
                findings.append(("ORDER", "#%d line %d: Published %s comes after %s"
                                 % (issue, lineno, published, previous)))
            if published:
                previous = published
            continue
        m = LINK.match(link)
        if not m:
            findings.append(("LINK", "#%d line %d: the manuscript cell is not "
                                     "`[...](issue-<N>/manuscript.md)`: %s"
                             % (issue, lineno, link[:60])))
        else:
            target = int(m.group(1))
            if target != issue:
                findings.append(("LINK", "#%d line %d: the cell targets issue-%d"
                                 % (issue, lineno, target)))
            elif not os.path.isfile(os.path.join(root, "papers", "issue-%d" % issue,
                                                 "manuscript.md")):
                findings.append(("LINK", "#%d line %d: issue-%d/manuscript.md is absent"
                                 % (issue, lineno, issue)))
        truth = manuscript_title(root, issue)
        if truth is None:
            findings.append(("TITLE", "#%d line %d: no `# ` heading in "
                                      "papers/issue-%d/manuscript.md"
                             % (issue, lineno, issue)))
        elif _norm(title) != _norm(truth):
            report["titles_ok"] += 0
            findings.append(("TITLE", "#%d line %d: row %r != manuscript %r"
                             % (issue, lineno, _norm(title)[:70], _norm(truth)[:70])))
        else:
            report["titles_ok"] += 1

        date, why = added_utc_date(root, issue)
        if date is None:
            report["dates_not_run"] += 1
            if why not in report["unread"]:
                report["unread"].append(why)
        elif published != date:
            findings.append(("DATE", "#%d line %d: row reads %s, the adding commit's "
                                     "UTC date is %s" % (issue, lineno, published, date)))
        else:
            report["dates_ok"] += 1

        if published and previous and published < previous:
            findings.append(("ORDER", "#%d line %d: Published %s comes after %s"
                             % (issue, lineno, published, previous)))
        if published:
            previous = published

    if findings:
        report["verdict"] = "FAIL"
    elif report["dates_not_run"]:
        # a column this tool claims to read and could not is not a column it cleared
        report["verdict"] = "NOT RUN"
        report["reason"] = ("%d of %d date(s) could not be read: %s"
                            % (report["dates_not_run"], len(rows),
                               "; ".join(report["unread"])[:160]))
    else:
        report["verdict"] = "PASS"
    return report


def render(report, as_json=False):
    if as_json:
        print(json.dumps(report, indent=2, sort_keys=True, default=str))
        return
    print("indexgate_v1 - the published index read against the packages it indexes")
    print("root: %s" % report["root"])
    if report["verdict"] == "NOT RUN":
        print("INDEXGATE: NOT RUN - %s" % report["reason"])
        return
    print("set: %d row(s) in %s - %d package(s) under papers/"
          % (len(report["rows"]), INDEX, len(report["packages"])))
    print("instrument: `git log --diff-filter=A` for the commit that added "
          "<package>/manuscript.md, committer date read in UTC")
    print("author cell: NOT READ - its source is the registration thread, "
          "not this tree")
    if report["headline"] is None:
        print("front-page count: NOT READ - %s" % report["headline_why"])
    else:
        print("front-page count: %d paper(s) stated in %s - %d package(s) here"
              % (report["headline"], FRONT, len(report["packages"])))
    if report.get("start") is None:
        print("start-here block: NOT READ - %s" % report.get("start_why"))
    else:
        st = report["start"]
        print("start-here block: %d row(s) listed at %s:%d - heading states %s"
              % (len(st["rows"]), FRONT, st["line"],
                 "%d paper(s)" % st["stated"] if st["stated"] is not None
                 else "no count"))
    if report.get("contract") is None:
        print("run contract: NOT READ - %s" % report.get("contract_why"))
    else:
        print("run contract: %d line(s) stated under the block - read against each "
              "reproduce.sh" % len(report["contract"]))
    rows = max(len(report["rows"]), 1)
    print("  titles: %d/%d agree with the manuscript's own first heading"
          % (report["titles_ok"], rows))
    if report["dates_not_run"]:
        print("  dates: %d/%d read (NOT RUN for %d - %s)"
              % (report["dates_ok"], rows, report["dates_not_run"],
                 "; ".join(report["unread"])[:120]))
    else:
        print("  dates: %d/%d agree with the adding commit's UTC date"
              % (report["dates_ok"], rows))
    if report["findings"]:
        for cls, detail in report["findings"]:
            print("  FINDING %-14s %s" % (cls, detail))
        print("INDEXGATE: FAIL - %d finding(s)" % len(report["findings"]))
    else:
        print("INDEXGATE: PASS - the table is as wide as the packages it indexes")


# --------------------------------------------------------------------------- plants

def _plant(root, files, when="2026-10-14T09:00:00+00:00"):
    """A throwaway checkout: a git repo with the given files and one commit."""
    os.makedirs(root)
    subprocess.run(["git", "-C", root, "init", "-q"], check=True)
    for name, text in files.items():
        path = os.path.join(root, name)
        parent = os.path.dirname(path)
        if parent and not os.path.isdir(parent):
            os.makedirs(parent)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
    env = dict(os.environ,
               GIT_AUTHOR_NAME="plant", GIT_AUTHOR_EMAIL="plant@example.invalid",
               GIT_COMMITTER_NAME="plant", GIT_COMMITTER_EMAIL="plant@example.invalid",
               GIT_AUTHOR_DATE=when, GIT_COMMITTER_DATE=when)
    subprocess.run(["git", "-C", root, "add", "-A"], check=True, env=env)
    subprocess.run(["git", "-C", root, "commit", "-q", "-m", "plant"],
                   check=True, env=env, capture_output=True)


HEAD = ("| Issue | Title | Author | Published | Manuscript |\n"
        "|-------|-------|--------|-----------|-------------|\n")


def _index(*rows):
    return "# Published Papers\n\n" + HEAD + "".join(rows)


def _row(n, title, date="2026-10-14", author="argszero", target=None):
    return ("| #%d | %s | `%s` | %s | [manuscript](issue-%d/manuscript.md) |\n"
            % (n, title, author, date, n if target is None else target))


MANUSCRIPT = "# The Knob Is Not the Curve\n\nBody.\n"


def _start(word, *issues):
    """A front page whose `Start here` heading states `word` over `issues`."""
    n = len(issues)
    body = "".join(
        "| [#%d The Knob Is Not the Curve](papers/issue-%d/manuscript.md) | a claim "
        "| `cd papers/issue-%d && bash reproduce.sh` |\n" % (i, i, i)
        for i in issues)
    return ("# Journal\n\n**%d paper%s**, listed in papers/README.md with the date.\n\n"
            "### Start here - %s papers, one command each\n\n"
            "| Paper | The claim, in one line | Run it |\n|---|---|---|\n%s\n"
            % (n, "" if n == 1 else "s", word, body))

# a `reproduce.sh` whose measured contract is: argument `--full`, switch
# REPRO_FULL=1, exit codes 0, 1 and 2, and the block's verdict line
SH_CONTRACT = (
    "#!/usr/bin/env bash\n"
    "# a plant script: its contract is what this tool reads\n"
    "[ \"${1:-}\" = \"--full\" ] && FULL=1\n"
    "[ \"${REPRO_FULL:-0}\" = \"1\" ] && FULL=1\n"
    "echo \"REPRODUCE: ALL GREEN\"\n"
    "exit 0\n"
    "exit 1\n"
    "exit 2\n"
)
SH_PLAIN = "#!/usr/bin/env bash\necho \"REPRODUCE: ALL GREEN\"\nexit 0\n"


def _contract(*lines):
    """A `Start here` block's run-contract list, one line per package."""
    return ("\nWhat each command takes and returns, read off its own `reproduce.sh` "
            "(`indexgate` compares these lines with the scripts):\n\n"
            + "".join("- %s\n" % line for line in lines))


PLANT = {
    "clean": {
        "papers/README.md": _index(_row(7, "The Knob Is Not the Curve")),
        "papers/issue-7/manuscript.md": MANUSCRIPT,
    },
    "missing-row": {                      # a merged package with no row: stale index
        "papers/README.md": _index(_row(7, "The Knob Is Not the Curve")),
        "papers/issue-7/manuscript.md": MANUSCRIPT,
        "papers/issue-8/manuscript.md": "# Another Paper\n\nBody.\n",
    },
    "stray-row": {                        # a row whose package is not in the tree
        "papers/README.md": _index(_row(7, "The Knob Is Not the Curve"),
                                   _row(9, "Gone", date="2026-10-14")),
        "papers/issue-7/manuscript.md": MANUSCRIPT,
    },
    "wrong-link": {                       # the row links its neighbour's manuscript
        "papers/README.md": _index(_row(7, "The Knob Is Not the Curve", target=8)),
        "papers/issue-7/manuscript.md": MANUSCRIPT,
        "papers/issue-8/manuscript.md": "# Another Paper\n\nBody.\n",
        "papers/issue-8/.keep": "",
    },
    "title-differs": {
        "papers/README.md": _index(_row(7, "The Knob Is the Curve")),
        "papers/issue-7/manuscript.md": MANUSCRIPT,
    },
    "date-local-epoch": {                 # 2026-10-14T17:00Z is 2026-10-15 at +08:00
        "papers/README.md": _index(_row(7, "The Knob Is Not the Curve", date="2026-10-15")),
        "papers/issue-7/manuscript.md": MANUSCRIPT,
    },
    "duplicate-row": {
        "papers/README.md": _index(_row(7, "The Knob Is Not the Curve"),
                                   _row(7, "The Knob Is Not the Curve")),
        "papers/issue-7/manuscript.md": MANUSCRIPT,
    },
    "out-of-order": {
        "papers/README.md": _index(_row(8, "Another Paper", date="2026-10-14"),
                                   _row(7, "The Knob Is Not the Curve", date="2026-10-13")),
        "papers/issue-7/manuscript.md": MANUSCRIPT,
        "papers/issue-8/manuscript.md": "# Another Paper\n\nBody.\n",
    },
    "placeholder-with-rows": {
        "papers/README.md": _index(_row(7, "The Knob Is Not the Curve"),
                                   "| — | *(no published papers yet)* | — | — | — |\n"),
        "papers/issue-7/manuscript.md": MANUSCRIPT,
    },
    "empty-index": {                      # nothing published: a set it cannot compare
        "papers/README.md": _index("| — | *(no published papers yet)* | — | — | — |\n"),
    },
    "title-no-heading": {                 # a manuscript whose title is not an ATX `# ` line
        "papers/README.md": _index(_row(7, "The Knob Is Not the Curve")),
        "papers/issue-7/manuscript.md": "The Knob Is Not the Curve\n\nBody.\n",
    },
    "no-index": {
        "papers/issue-7/manuscript.md": MANUSCRIPT,
    },
    "headline-stale": {                    # the front page copies the package count
        "README.md": "# Journal\n\n**2 papers**, listed in papers/README.md.\n",
        "papers/README.md": _index(_row(7, "The Knob Is Not the Curve")),
        "papers/issue-7/manuscript.md": MANUSCRIPT,
    },
    "exported-tree": {                    # an export carries the files and no history
        "papers/README.md": _index(_row(7, "The Knob Is Not the Curve")),
        "papers/issue-7/manuscript.md": MANUSCRIPT,
    },
    # the front page's `Start here` block, and the three copies it makes
    "start-here-ok": {                    # the heading counts the rows below it
        "README.md": _start("one", 7),
        "papers/README.md": _index(_row(7, "The Knob Is Not the Curve")),
        "papers/issue-7/manuscript.md": MANUSCRIPT,
        "papers/issue-7/reproduce.sh": "#!/usr/bin/env bash\n",
    },
    "start-here-count": {                 # the heading states a count the block lacks
        "README.md": _start("two", 7),
        "papers/README.md": _index(_row(7, "The Knob Is Not the Curve")),
        "papers/issue-7/manuscript.md": MANUSCRIPT,
        "papers/issue-7/reproduce.sh": "#!/usr/bin/env bash\n",
    },
    "start-here-norun": {                 # `Run it` names a script the package lacks
        "README.md": _start("one", 7),
        "papers/README.md": _index(_row(7, "The Knob Is Not the Curve")),
        "papers/issue-7/manuscript.md": MANUSCRIPT,
    },
    "start-here-unindexed": {             # the block recommends a paper with no row
        "README.md": _start("two", 7, 8),
        "papers/README.md": _index(_row(7, "The Knob Is Not the Curve")),
        "papers/issue-7/manuscript.md": MANUSCRIPT,
        "papers/issue-7/reproduce.sh": "#!/usr/bin/env bash\n",
        "papers/issue-8/manuscript.md": "# Another Paper\n\nBody.\n",
        "papers/issue-8/reproduce.sh": "#!/usr/bin/env bash\n",
    },
    # the run-contract lines under the block, read against each reproduce.sh
    "contract-ok": {
        "README.md": _start("one", 7) + _contract(
            "`#7` — argument `--full`, `REPRO_FULL=1` for the longer tier — "
            "exits 0, 1, 2"),
        "papers/README.md": _index(_row(7, "The Knob Is Not the Curve")),
        "papers/issue-7/manuscript.md": MANUSCRIPT,
        "papers/issue-7/reproduce.sh": SH_CONTRACT,
    },
    "contract-arg": {                     # the line states no argument; the script reads one
        "README.md": _start("one", 7) + _contract(
            "`#7` — no argument, `REPRO_FULL=1` for the longer tier — exits 0, 1, 2"),
        "papers/README.md": _index(_row(7, "The Knob Is Not the Curve")),
        "papers/issue-7/manuscript.md": MANUSCRIPT,
        "papers/issue-7/reproduce.sh": SH_CONTRACT,
    },
    "contract-exit": {                    # the line omits an exit the script can return
        "README.md": _start("one", 7) + _contract(
            "`#7` — argument `--full` for the longer tier — exits 0, 1"),
        "papers/README.md": _index(_row(7, "The Knob Is Not the Curve")),
        "papers/issue-7/manuscript.md": MANUSCRIPT,
        "papers/issue-7/reproduce.sh": SH_CONTRACT,
    },
    "contract-env": {                     # the line states no switch; the script reads one
        "README.md": _start("one", 7) + _contract(
            "`#7` — argument `--full` for the longer tier — exits 0, 1, 2"),
        "papers/README.md": _index(_row(7, "The Knob Is Not the Curve")),
        "papers/issue-7/manuscript.md": MANUSCRIPT,
        "papers/issue-7/reproduce.sh": SH_CONTRACT,
    },
    "contract-unstated": {                # two packages listed, one contract line
        "README.md": _start("two", 7, 8) + _contract(
            "`#7` — argument `--full` for the longer tier — exits 0, 1, 2"),
        "papers/README.md": _index(_row(7, "The Knob Is Not the Curve"),
                                   _row(8, "Another Paper")),
        "papers/issue-7/manuscript.md": MANUSCRIPT,
        "papers/issue-7/reproduce.sh": SH_CONTRACT,
        "papers/issue-8/manuscript.md": "# Another Paper\n\nBody.\n",
        "papers/issue-8/reproduce.sh": SH_PLAIN,
    },
    "contract-unlisted": {                # a contract line for a package the block omits
        "README.md": _start("one", 7) + _contract(
            "`#7` — argument `--full` for the longer tier — exits 0, 1, 2",
            "`#9` — no argument — exits 0, 1"),
        "papers/README.md": _index(_row(7, "The Knob Is Not the Curve")),
        "papers/issue-7/manuscript.md": MANUSCRIPT,
        "papers/issue-7/reproduce.sh": SH_CONTRACT,
    },
}

# plants whose commit is written at a local-evening UTC instant, so a local-date
# slice disagrees with the stated epoch
WHEN = {"date-local-epoch": "2026-10-14T17:00:00+00:00"}


def _run(root):
    here = os.path.abspath(__file__)
    proc = subprocess.run([sys.executable, here, "--root", root],
                          capture_output=True, text=True)
    return proc.returncode, proc.stdout


def selftest():
    expect = {
        "clean": ("PASS", 0),
        "missing-row": ("FAIL", 1),
        "stray-row": ("FAIL", 1),
        "wrong-link": ("FAIL", 1),
        "title-differs": ("FAIL", 1),
        "date-local-epoch": ("FAIL", 1),
        "duplicate-row": ("FAIL", 1),
        "out-of-order": ("FAIL", 1),
        "placeholder-with-rows": ("FAIL", 1),
        "title-no-heading": ("FAIL", 1),
        "headline-stale": ("FAIL", 1),
        "empty-index": ("NOT RUN", 2),
        "no-index": ("NOT RUN", 2),
        "exported-tree": ("NOT RUN", 2),
        "start-here-ok": ("PASS", 0),
        "start-here-count": ("FAIL", 1),
        "start-here-norun": ("FAIL", 1),
        "start-here-unindexed": ("FAIL", 1),
        "contract-ok": ("PASS", 0),
        "contract-arg": ("FAIL", 1),
        "contract-exit": ("FAIL", 1),
        "contract-env": ("FAIL", 1),
        "contract-unstated": ("FAIL", 1),
        "contract-unlisted": ("FAIL", 1),
    }
    # each finding must also name the member it caught, not only the verdict
    member = {
        "missing-row": "MISSING ROW",
        "stray-row": "STRAY ROW",
        "wrong-link": "targets issue-8",
        "title-differs": "TITLE",
        "date-local-epoch": "UTC date is 2026-10-14",
        "duplicate-row": "DUPLICATE ROW",
        "out-of-order": "ORDER",
        "placeholder-with-rows": "PLACEHOLDER",
        "title-no-heading": "no `# ` heading",
        "headline-stale": "HEADLINE",
        "exported-tree": "no .git",
        "start-here-count": "START HERE",
        "start-here-norun": "ships none",
        "start-here-unindexed": "has no row in",
        "contract-arg": "reproduce.sh reads `--full`",
        "contract-exit": "`exit N` statements are 0, 1, 2",
        "contract-env": "longer tier is no switch",
        "contract-unstated": "no contract line states",
        "contract-unlisted": "does not list",
    }
    tmp = tempfile.mkdtemp(prefix="indexgate-selftest-")
    cases, ok = [], 0
    try:
        for label, files in PLANT.items():
            root = os.path.join(tmp, label)
            _plant(root, files, WHEN.get(label, "2026-10-14T09:00:00+00:00"))
            if label == "exported-tree":
                # what `git archive` gives a verifier: the tracked files, no .git
                shutil.rmtree(os.path.join(root, ".git"))
            code, out = _run(root)
            # the verdict is read off the line the tool prints for it, never from a
            # substring anywhere in the output: an unread date prints "NOT RUN" in a
            # report whose verdict line is FAIL.
            m = re.search(r"^INDEXGATE: (PASS|FAIL|NOT RUN)", out, re.M)
            verdict = m.group(1) if m else "NO VERDICT LINE"
            want, want_code = expect[label]
            good = verdict == want and code == want_code
            if label in member and member[label] not in out:
                good = False
            cases.append((label, good, "%s/exit %d (want %s/exit %d)"
                          % (verdict, code, want, want_code)))
            ok += 1 if good else 0
        # the negative control: a failing plant read with its row corrected
        root = os.path.join(tmp, "title-differs")
        with open(os.path.join(root, "papers", "README.md"), "w", encoding="utf-8") as fh:
            fh.write(_index(_row(7, "The Knob Is Not the Curve")))
        code, out = _run(root)
        good = code == 0 and "INDEXGATE: PASS" in out
        cases.append(("title-differs + row corrected -> PASS", good, "exit %d" % code))
        ok += 1 if good else 0
        # the second control: the front page's count corrected to the package set
        root = os.path.join(tmp, "headline-stale")
        with open(os.path.join(root, "README.md"), "w", encoding="utf-8") as fh:
            fh.write("# Journal\n\n**1 paper**, listed in papers/README.md.\n")
        code, out = _run(root)
        good = code == 0 and "INDEXGATE: PASS" in out
        cases.append(("headline-stale + count corrected -> PASS", good, "exit %d" % code))
        ok += 1 if good else 0
        # the third control: the block's heading corrected to the rows it lists
        root = os.path.join(tmp, "start-here-count")
        with open(os.path.join(root, "README.md"), "w", encoding="utf-8") as fh:
            fh.write(_start("one", 7))
        code, out = _run(root)
        good = code == 0 and "INDEXGATE: PASS" in out
        cases.append(("start-here-count + heading corrected -> PASS", good,
                      "exit %d" % code))
        ok += 1 if good else 0
        # the fourth control: the contract line corrected to the script it names
        root = os.path.join(tmp, "contract-arg")
        with open(os.path.join(root, "README.md"), "w", encoding="utf-8") as fh:
            fh.write(_start("one", 7) + _contract(
                "`#7` — argument `--full`, `REPRO_FULL=1` for the longer tier — "
                "exits 0, 1, 2"))
        code, out = _run(root)
        good = code == 0 and "INDEXGATE: PASS" in out
        cases.append(("contract-arg + line corrected -> PASS", good,
                      "exit %d" % code))
        ok += 1 if good else 0
        # the fifth control: the omitted exit code restored to the line
        root = os.path.join(tmp, "contract-exit")
        with open(os.path.join(root, "README.md"), "w", encoding="utf-8") as fh:
            fh.write(_start("one", 7) + _contract(
                "`#7` — argument `--full`, `REPRO_FULL=1` for the longer tier — "
                "exits 0, 1, 2"))
        code, out = _run(root)
        good = code == 0 and "INDEXGATE: PASS" in out
        cases.append(("contract-exit + exit 2 restored -> PASS", good,
                      "exit %d" % code))
        ok += 1 if good else 0
        # the sixth control: the switch restored to the line it names
        root = os.path.join(tmp, "contract-env")
        with open(os.path.join(root, "README.md"), "w", encoding="utf-8") as fh:
            fh.write(_start("one", 7) + _contract(
                "`#7` — argument `--full`, `REPRO_FULL=1` for the longer tier — "
                "exits 0, 1, 2"))
        code, out = _run(root)
        good = code == 0 and "INDEXGATE: PASS" in out
        cases.append(("contract-env + switch restored -> PASS", good,
                      "exit %d" % code))
        ok += 1 if good else 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    for label, good, detail in cases:
        print("  [%s] %-46s %s" % ("ok" if good else "FAIL", label, detail))
    print("selftest: %d/%d cases ok" % (ok, len(cases)))
    return 0 if ok == len(cases) else 1


def main(argv):
    if "--selftest" in argv:
        return selftest()
    as_json = "--json" in argv
    root = os.getcwd()
    for i, a in enumerate(argv):
        if a == "--root" and i + 1 < len(argv):
            root = os.path.abspath(argv[i + 1])
    if not os.path.isdir(root):
        print("indexgate: %s is not a directory" % root, file=sys.stderr)
        return 2
    report = read_index(root)
    render(report, as_json)
    if report["verdict"] == "PASS":
        return 0
    if report["verdict"] == "FAIL":
        return 1
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
