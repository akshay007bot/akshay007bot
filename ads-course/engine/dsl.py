"""Tiny helpers for writing video scripts.

A scene is S(label, narration, *actions). Actions drive the replica UI.
"""


def S(label, say, *actions):
    return {"label": label, "say": " ".join(say.split()), "actions": list(actions)}


def page(url, js=None, fade=0.4):
    return {"a": "page", "url": url, "js": js, "fade": fade}


def js(code, fade=0.0):
    return {"a": "js", "code": code, "fade": fade}


def click(sel, js=None, at=None):
    return {"a": "click", "sel": sel, "js": js, "at": at}


def hover(sel):
    return {"a": "hover", "sel": sel}


def typ(sel, text, clear=True):
    return {"a": "type", "sel": sel, "text": text, "clear": clear}


def zoom(sel=None, pad=60, mx=2.2, box=None):
    return {"a": "zoom", "sel": sel, "pad": pad, "max": mx, "box": box}


def unzoom():
    return {"a": "unzoom"}


def mark(*sels):
    return {"a": "mark", "sel": list(sels)}


def unmark():
    return {"a": "unmark"}


def scroll(cont, sel=None, off=16):
    return {"a": "scroll", "cont": cont, "sel": sel, "off": off}


def pause(t):
    return {"a": "pause", "t": t}


def slide(data, fade=0.5):
    """Show a teaching slide (title, diagram, checklist...) on slides.html."""
    import json as _j
    return {"a": "page", "url": "slides.html", "js": f"render({_j.dumps(data)})", "fade": fade}


def step(n, fade=0.35):
    """Reveal the next build step of the current slide."""
    return {"a": "js", "code": f"reveal({n})", "fade": fade}
