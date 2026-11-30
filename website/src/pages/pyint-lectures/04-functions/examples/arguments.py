def configure(name, /, theme="light", *items, debug=False, **extra):
    return name, theme, debug, len(items) + len(extra)


name, theme, debug, count = configure(
    "Ada", "dark", "editor", "terminal", debug=True, font="large"
)
print(name, theme, debug, count)
