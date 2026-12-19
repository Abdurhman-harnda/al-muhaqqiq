import json
from pathlib import Path

from mcp.server.mcpserver import MCPServer

mcp = MCPServer("al-muhaqqiq")

CASE = Path(__file__).parent.parent / "app" / "case.json"


def load():
    with open(CASE, encoding="utf-8") as f:
        return json.load(f)


def save(facts):
    with open(CASE, "w", encoding="utf-8") as f:
        json.dump(facts, f, ensure_ascii=False, indent=4)


@mcp.tool()
def add_clue(fact: str, words: list[str]) -> str:
    """Add a new fact to the case file, with keywords a detective might use to ask about it."""
    facts = load()
    facts.append({"fact": fact, "words": [w.lower() for w in words]})
    save(facts)
    return f"Added. The case now has {len(facts)} facts."


@mcp.tool()
def list_clues() -> list[str]:
    """Show all facts in the case file."""
    return [item["fact"] for item in load()]


@mcp.tool()
def search_clues(word: str) -> list[str]:
    """Search the case file for facts containing a word or one of its keywords."""
    facts = load()
    result = []
    for item in facts:
        if word.lower() in item["fact"].lower() or any(
            word.lower() == w for w in item["words"]
        ):
            result.append(item["fact"])
    return result


if __name__ == "__main__":
    mcp.run()
