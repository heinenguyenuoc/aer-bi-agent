"""Sidebar filters and short follow-up memory, turned into text for the LLM."""

SOURCES = ["coal", "gas", "oil", "nuclear", "hydro", "wind", "solar", "biofuel"]
MEMORY_TURNS = 2          # how many earlier answered questions a follow-up can refer to


def filter_text(years: tuple[int, int] | None, countries: list[str], sources: list[str]) -> str:
    """Empty string when nothing is selected."""
    parts = []
    if years:
        parts.append(f"years {years[0]} to {years[1]}" if years[0] != years[1] else f"year {years[0]}")
    if countries:
        parts.append("countries or regions: " + ", ".join(countries))
    if sources:
        parts.append("electricity sources: " + ", ".join(sources))
    return "; ".join(parts)


def previous_turns(history: list) -> list[tuple[str, str]]:
    """(question, sql) of the latest answered questions, oldest first. history holds (question, Result)."""
    return [(q, r.sql) for q, r in history if r.status == "ok"][-MEMORY_TURNS:]
