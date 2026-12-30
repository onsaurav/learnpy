# Day 56: Zero-Search Algorithm Katas

**Time:** 2–3 sittings of about 45 min

| Sitting | You do |
|---|---|
| 1 | Warm-up, Level 1 and Level 2 (patterns), Kata 1 |
| 2 | Level 3 (intervals, graphs), Kata 2 |
| 3 | Level 4, Kata 3, the shared test file |

**Today you will:**
- Learn 4 patterns that solve most "interview-style" problems: hash maps, sliding windows, sorting + sweeping, graph search.
- Write each kata from a blank file, with **no search and no AI**, using only the REPL and `help()`.
- Test your solutions with `pytest`, including edge cases.

> Same rules as Day 42: lessons are closed while you write the katas. Read the patterns first, close this page, then write.

---

## Warm-up (5 min, from Days 01–55, answer before opening)
1. Big-O of `x in some_dict`?
2. What does `collections.deque` give that a list doesn't?
3. Write a `defaultdict` that builds a dict of lists.
4. What does `sorted(pairs, key=lambda p: p[0])` sort by?
5. What does `heapq.heappop(h)` return?

<details><summary>Answers</summary>

1. O(1) on average.
2. O(1) adds and removes at **both** ends (`appendleft`, `popleft`).
3. `groups: defaultdict[str, list[int]] = defaultdict(list)`.
4. The first item of each pair.
5. The smallest item, removed from the heap.
</details>

---

## Level 1: Beginner: hash maps

### Words you need today
| Word | Meaning in plain language |
|---|---|
| **Pattern** | A reusable way of thinking about a family of problems. |
| **Two pointers / window** | Two indexes moving through a sequence, marking a range. |
| **Interval** | A range with a start and an end, e.g. `(9, 12)` for 9:00–12:00. |
| **Graph** | Nodes connected by edges, e.g. courses and "requires" links. |
| **BFS / DFS** | Breadth-first search (level by level, with a queue) / depth-first (as deep as possible, with recursion or a stack). |
| **Topological order** | An order of nodes where every dependency comes before what needs it. |

### The idea
"Have I seen this before?" or "how many times?" → a **dict** or **set** turns an O(n²) double loop into one O(n) pass.

### Example: two numbers that add up to a target
Plain words: walk the list once. For each number, ask "have I already seen `target - number`?". If yes, done. If not, remember this number and its index.
```python
seen: dict[int, int] = {}          # value → index
```
✅ One pass, O(n). Try writing it in the REPL now, from this description.

### Other hash-map problems
- First character that never repeats → `Counter` then one more pass.
- Group words that are anagrams → key = `"".join(sorted(word))`.
- Does any value appear twice? → `len(set(xs)) != len(xs)`.

---

## Level 2: Intermediate: sliding window

### The idea
For "the longest/shortest **contiguous** part that satisfies a rule": keep a window `[left, right]`. Move `right` forward one step at a time.
When the window breaks the rule, move `left` forward until it's valid again. Each index enters and leaves once → O(n).

### Shape in words
```
left = 0
for right, item in enumerate(items):
    add item to the window state
    while the window is invalid:
        remove items[left] from the state; left += 1
    update the best answer with (right - left + 1)
```
"Window state" is often a `set`, a `Counter` or a running sum.

### Example problems
- Longest substring without repeated characters (Kata 1).
- Smallest subarray with sum ≥ target (positive numbers).
- Max sum of any `k` consecutive items (a fixed-size window: add the new one, subtract the old one).

---

## Level 3: Advanced: intervals and graphs

### Intervals: sort, then sweep
Sort by start. Walk once, comparing each interval with the **last one you kept**:
- overlaps (`start <= last_end`) → extend `last_end = max(last_end, end)`,
- doesn't → start a new one.
Sorting is O(n log n); the sweep is O(n).

Related: meeting rooms needed at once → sort starts and ends separately, or use a min-heap of end times.

### Graphs: adjacency lists
```python
graph: defaultdict[str, list[str]] = defaultdict(list)
for before, after in edges:
    graph[before].append(after)
```
- **BFS** with a `deque`: shortest path in steps, levels.
- **DFS** with recursion or a list as a stack: reachability, cycles.
- **Topological sort (Kahn's algorithm):** count incoming edges for each node; queue the nodes with 0; repeatedly pop one, add it to the order,
  and lower its neighbours' counts, queueing any that reach 0. If the order is shorter than the node count → there's a **cycle**.

The standard library has one too: `graphlib.TopologicalSorter` (raises `CycleError: nodes are in a cycle`). Write your own in the kata; use the library in real code.

---

## Level 4: Expert: how to approach any problem
1. **Restate** it in your own words, with a tiny example worked by hand.
2. **Edge cases first:** empty input, one item, all equal, already sorted, negative numbers, huge input.
3. **Brute force** in words and its big-O. It's a correct baseline (and a test oracle!).
4. **Find the pattern:** lookup → hash map; contiguous range → window; overlapping ranges → sort + sweep; dependencies/paths → graph; "top k" → heap; sorted data + search → binary search (`bisect`).
5. **Write it**, then **test** against the brute force on random inputs.
6. **State time and space** complexity at the end.

> 🧠 Testing a fast solution against a slow, obviously-correct one on many random inputs is a professional technique, not just for katas.

---

## Pitfalls
- **Off-by-one in windows** → the length is `right - left + 1`.
- **Merging intervals without sorting first** → wrong results on unsorted input.
- **Touching edges (`[1, 3]` and `[3, 5]`)** → decide: merge or not? Write the rule in the docstring and test it.
- **Recursion depth** in DFS on big graphs → `RecursionError` (default limit about 1000). Use an explicit stack.
- **Mutating the input** (e.g. sorting it in place) → surprises the caller. Use `sorted()`.
- **Forgetting nodes with no edges** in topological sort → they disappear from the result.

---

## Cheat sheet (review this tomorrow morning)
| Pattern | Signal | Tool | Cost |
|---|---|---|---|
| Hash map | "seen before?", "how many?" | `dict`, `set`, `Counter` | O(n) |
| Sliding window | longest/shortest contiguous part | two indexes + set/Counter/sum | O(n) |
| Sort + sweep | overlapping ranges | `sorted(key=...)` + one pass | O(n log n) |
| BFS | fewest steps, levels | `deque` | O(V + E) |
| DFS | reach, cycles | recursion / list stack | O(V + E) |
| Topological | dependencies order | in-degree counts + `deque` | O(V + E) |
| Top k | k largest/smallest | `heapq` | O(n log k) |

---

## REPL explorations
1. `"".join(sorted("listen")) == "".join(sorted("silent"))`?
2. `bisect.bisect_left([1, 3, 5, 7], 4)`?
3. `sys.getrecursionlimit()`?
4. `list(graphlib.TopologicalSorter({"b": {"a"}, "c": {"b"}}).static_order())`?
5. What does `heapq.heapify(xs)` do to `xs`, and in what time?

<details><summary>Answers</summary>

1. `True`: both are `"eilnst"`.
2. `2`: 4 would be inserted at index 2 to keep the list sorted.
3. Usually `1000`.
4. `['a', 'b', 'c']`.
5. Rearranges the list in place into a heap, in O(n).
</details>

---

## Katas (write every line yourself, no copy-paste, lessons closed)

All files go in `practice/day56/`. Each function has type hints, a docstring stating its big-O, and handles the edge cases.

### Kata 1 (beginner, 25 min): `longest_unique.py`
`longest_unique(s: str) -> int`: the length of the longest substring with no repeated character.
```
"abcabcbb" → 3   ("abc")
"bbbbb"    → 1
"pwwkew"   → 3   ("wke")
""         → 0
```
Bonus: `longest_unique_text(s) -> str` returning the substring itself (first one if there's a tie).

<details><summary>Hint 1</summary>It's a sliding window. The window state can be a `set` of characters inside the window.</details>
<details><summary>Hint 2</summary>When `s[right]` is already in the set, remove `s[left]` and move `left`, until it isn't.</details>
<details><summary>Hint 3</summary>A faster variant stores the **last index** of each character in a dict and jumps `left` directly.</details>

### Kata 2 (intermediate, 30 min): `merge_intervals.py`
`merge(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]`: merge overlapping intervals. Touching intervals (`(1, 3)` and `(3, 5)`) **are** merged.
```
[(1, 3), (2, 6), (8, 10), (15, 18)] → [(1, 6), (8, 10), (15, 18)]
[(1, 4), (4, 5)]                     → [(1, 5)]
[(5, 7), (1, 2)]                     → [(1, 2), (5, 7)]
[]                                   → []
```
Bonus: `free_slots(busy, day_start, day_end)` returning the gaps (e.g. free meeting times).

<details><summary>Hint 1</summary>Sort by start first.</details>
<details><summary>Hint 2</summary>Keep a result list; compare each interval with `result[-1]`.</details>
<details><summary>Hint 3</summary>Invalid input (`start > end`): decide and document (raise `ValueError`).</details>

### Kata 3 (advanced, 40 min): `course_order.py`
`course_order(courses: list[str], prerequisites: list[tuple[str, str]]) -> list[str]`: an order to take all courses, where `(a, b)` means "a before b".
Raise `ValueError("cycle detected: ...")` naming at least one course in the cycle, if impossible.
```
courses = ["python", "sql", "fastapi", "capstone"]
prereqs = [("python", "fastapi"), ("sql", "capstone"), ("fastapi", "capstone")]
→ a valid order, e.g. ["python", "sql", "fastapi", "capstone"]
```
Write Kahn's algorithm yourself. Make the output **deterministic** (when several courses are ready, take them alphabetically).

<details><summary>Hint 1</summary>A dict of in-degree counts, starting at 0 for **every** course (not only those in edges).</details>
<details><summary>Hint 2</summary>For alphabetical order among ready courses, use a heap instead of a deque.</details>
<details><summary>Hint 3</summary>Courses left with in-degree > 0 at the end are in (or behind) a cycle.</details>

### Tests: `test_katas.py`
- At least 5 tests per kata, including all the edge cases above.
- For Kata 1 and 2: a **brute-force** version inside the test file, compared with your solution on 200 random inputs (`random.Random(seed)`).
- For Kata 3: check the result is valid (every prerequisite comes before its course), rather than one exact order; and compare with `graphlib.TopologicalSorter` on random acyclic graphs.

### Expert stretch goals (optional)
1. Kata 4: the number of islands in a grid of `"1"`/`"0"` (BFS), from a blank file, in 30 minutes.
2. Kata 5: an LRU cache class with `get`/`put` in O(1) using `OrderedDict`, then without it.
3. Time all your katas on inputs of size 10⁶ and confirm the big-O you wrote.

---

## Self-check (tick honestly before saying "done")
- [ ] I wrote each kata with lessons, search and AI closed.
- [ ] I can name the pattern for a new problem and say its big-O.
- [ ] My tests include edge cases and a brute-force comparison.
- [ ] I wrote down what I had to look up with `help()` (for Weak Spots).
- [ ] Kata 1 done. (Katas 2–3 are a bonus.)

**Next:** [Day 57: Structured LLM workflows](day-57-llm-structured-output.md)
