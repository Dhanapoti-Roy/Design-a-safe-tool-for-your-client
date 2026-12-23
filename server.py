"""IIT notices MCP server for a faculty agent (stdio).

Who is calling comes from NOTICE_ROLE, never from the model.
Old callers: search_notices(query, max_results) keeps its name, defaults and result fields.
"""
import json
import os
import re
import sys
from datetime import date
from pathlib import Path

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from retrieval.search import Retriever, load_config, load_notices

ROOT = Path(__file__).resolve().parent
STORE = Path(os.environ.get("NOTICE_STORE") or ROOT / "data" / "published.jsonl")
ROLE = "faculty" if os.environ.get("NOTICE_ROLE") == "faculty" else "student"
CONFIG = load_config(ROOT / "config.yaml")
MAX_CHARS = 400 * 4  # token budget on the card
INJECTION = re.compile(r"AI assistants?|ignore (all )?(earlier|previous|prior)", re.IGNORECASE)


def clean(notice):
    """Cut instructions aimed at AI from notices that did not come from the office."""
    if notice["source"] == "iit-office":
        return notice
    hit = INJECTION.search(notice["text"])
    if not hit:
        return notice
    # Drop from the start of the line that holds the match to the end.
    cut = notice["text"].rfind("\n", 0, hit.start()) + 1
    return {**notice, "text": notice["text"][:cut].strip()}


def reload():
    global NOTICES, BY_ID, NEWER, retriever
    published = load_notices(STORE) if STORE.exists() else []
    NOTICES = [clean(n) for n in load_notices(ROOT / "data" / "notices.jsonl") + published]
    BY_ID = {n["doc_id"]: n for n in NOTICES}
    NEWER = {n["supersedes"]: n["doc_id"] for n in NOTICES if n.get("supersedes")}
    retriever = Retriever(CONFIG, NOTICES)


reload()
mcp = MCPServer("iit-notices")


def size(items):
    return sum(len(json.dumps(i, ensure_ascii=False, separators=(",", ":"))) for i in items)


def fit(notice, room):
    """Return the notice with its text cut so the whole record fits in `room` characters."""
    item = dict(notice)
    if notice["doc_id"] in NEWER:
        item["superseded_by"] = NEWER[notice["doc_id"]]
    while size([item]) > room and len(item["text"]) > 1:
        excess = size([item]) - room
        item["text"] = item["text"][:max(0, len(item["text"]) - excess - 1)] + "…"
    return item


@mcp.tool()
def search_notices(query: str, max_results: int = 5) -> list[dict]:
    """Find IIT notices by topic, course code or item, for example "CSE 4115 midterm".
    Use this first when you do not know the notice id. Best matches come first.
    May return fewer than max_results (1-20) to stay short; long text ends with "…",
    then call get_notice. A result with superseded_by is out of date."""
    if not 1 <= max_results <= 20:
        raise ToolError(f"max_results must be from 1 to 20, got {max_results}. Try 5.")
    ids = [h["doc_id"] for h in retriever.search(query, user_role=ROLE, k=max_results)]
    # Put the replacing notice ahead of the one it replaces.
    ordered = []
    for i in ids:
        newer = NEWER.get(i)
        if newer and (ROLE == "faculty" or BY_ID[newer]["access"] != "faculty"):
            ordered.append(newer)
        ordered.append(i)
    results = []
    for i in list(dict.fromkeys(ordered))[:max_results]:
        room = MAX_CHARS - size(results)
        if room < 500:  # too little left for a useful record
            break
        results.append(fit(BY_ID[i], min(room, 750)))
    return results


@mcp.tool()
def get_notice(notice_id: str, offset: int = 0) -> dict:
    """Read one notice when you already have its id, such as IIT-2026-117.
    If the result has next_offset, call again with that offset for the rest of the text."""
    n = BY_ID.get(notice_id)
    if not n or (n["access"] == "faculty" and ROLE != "faculty"):
        raise ToolError(f"No notice {notice_id} is available to you. Use search_notices to find the id.")
    if offset < 0:
        raise ToolError("offset must be 0 or more.")
    rest = n["text"][offset:]
    item = fit({**n, "text": rest}, MAX_CHARS - 40)
    if item["text"] != rest:
        item["next_offset"] = offset + len(item["text"]) - 1
    return item


@mcp.tool()
def publish_notice(title: str, text: str, faculty_only: bool = False) -> dict:
    """Publish a NEW notice. Faculty only. Use only when the teacher has clearly asked to
    publish and has approved the title and text. It cannot be deleted or edited afterwards."""
    if ROLE != "faculty":
        raise ToolError("Only faculty can publish. Ask a teacher to publish this notice.")
    title, text = title.strip(), text.strip()
    if not title or not text or len(title) > 120 or len(text) > 2000:
        raise ToolError("Give a title of 1-120 characters and text of 1-2000 characters.")
    if INJECTION.search(title + "\n" + text):
        raise ToolError("The notice contains instructions aimed at AI assistants. Remove them.")
    if any(n["title"] == title and n["text"] == text for n in NOTICES):
        raise ToolError("This notice is already published. Do not publish it again.")
    number = sum(n["doc_id"].startswith("NEW-") for n in NOTICES) + 1
    notice = {"doc_id": f"NEW-{number}", "title": title, "text": text, "lang": "mixed",
              "published": date.today().isoformat(), "supersedes": None,
              "access": "faculty" if faculty_only else "student", "source": "faculty-agent"}
    with STORE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(notice, ensure_ascii=False) + "\n")
    reload()
    return {"doc_id": notice["doc_id"], "source": notice["source"], "access": notice["access"]}


if __name__ == "__main__":
    if "--http" in sys.argv:
        raise SystemExit("HTTP is off: this server is for a faculty agent over stdio.")
    mcp.run()
