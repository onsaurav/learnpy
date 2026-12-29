"""Day 01, Drills 2 and 3: explore the public methods of built-in types."""

BUILTIN_TYPES: tuple[type, ...] = (str, list, dict, set, tuple)


# ---------- Drill 2 ----------

def public_methods(t: type) -> list[str]:
    """Return the sorted attribute names of `t` that don't start with an underscore."""
    names: list[str] = []
    for name in dir(t):
        if not name.startswith("_"):
            names.append(name)
    return sorted(names)


def print_method_counts() -> None:
    for t in BUILTIN_TYPES:
        count = len(public_methods(t))
        print(f"{t.__name__:<8}{count:>3} public methods")


# ---------- Drill 3 ----------

def print_list_vs_tuple() -> None:
    list_methods = set(public_methods(list))
    tuple_methods = set(public_methods(tuple))

    shared = sorted(list_methods & tuple_methods)  # & = in both sets
    only_list = sorted(list_methods - tuple_methods)  # - = in the first, not the second

    print(f"Shared by list & tuple: {', '.join(shared)}")
    # A tuple can't be changed after creation, so it has no methods that modify it.
    print(f"Only list: {', '.join(only_list)}")


def first_doc_line(obj: object) -> str:
    """Return the first line of an object's docstring, or a placeholder if it has none."""
    doc = obj.__doc__
    if not doc:  # None or "" are both falsy
        return "(no documentation)"
    return doc.strip().split("\n")[0]


def print_dict_docs() -> None:
    names = public_methods(dict)
    width = max(len(name) for name in names)  # longest name sets the column width

    for name in names:
        method = getattr(dict, name)  # look up an attribute by its string name
        print(f"{name:<{width}}  →  {first_doc_line(method)}")


def main() -> None:
    print_method_counts()
    print()
    print_list_vs_tuple()
    print()
    print_dict_docs()


if __name__ == "__main__":
    main()
