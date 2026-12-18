import json

from mcp.server.mcpserver import MCPServer

mcp = MCPServer("al-muhaqqiq")


def load():
    with open("../case.json", encoding="utf-8") as f:
        return json.load(f)


def save(facts):
    with open("../case.json", "w", encoding="utf-8") as f:
        json.dump(facts, f, ensure_ascii=False, indent=4)


@mcp.tool()
def add_clue(fact: str) -> str:
    facts = load()
    facts.append(fact)
    save(facts)
    return f"Added. The case now has {len(facts)} facts."


@mcp.tool()
def list_clues() -> list[str]:
    return load()


@mcp.tool()
def search_clues(word: str) -> list[str]:
    facts = load()
    result = []
    for fact in facts:
        if word.lower() in fact.lower():
            result.append(fact)
    return result


if __name__ == "__main__":
    mcp.run()
