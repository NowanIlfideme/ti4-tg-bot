"""Set up the data."""

from functools import lru_cache
from pathlib import Path
from typing import Iterable

from pydantic_yaml import parse_yaml_file_as

from .models import ContentPack, Expansion, GameInfo

__all__ = [
    "data_path",
    "content_packs",
    "load_game_info",
    "GAME_PRESETS",
    "base_game",
]

data_path = Path(__file__).parent

content_packs: dict[Expansion, ContentPack] = {
    Expansion.BASE: parse_yaml_file_as(ContentPack, data_path / "base_game.yaml"),
    Expansion.POK: parse_yaml_file_as(ContentPack, data_path / "pok.yaml"),
    Expansion.TE: parse_yaml_file_as(ContentPack, data_path / "thunders_edge.yaml"),
}


@lru_cache
def _load_game_info(expansions: frozenset[Expansion]) -> GameInfo:
    order = [e for e in Expansion if e in expansions and e != Expansion.BASE]
    return GameInfo.combine(
        content_packs[Expansion.BASE], [content_packs[e] for e in order]
    )


def load_game_info(expansions: Iterable[Expansion] = ()) -> GameInfo:
    """Get game info for the base game plus the given expansions.

    A deep copy is returned, so callers may modify it freely.
    """
    return _load_game_info(frozenset(expansions)).model_copy(deep=True)


GAME_PRESETS: dict[str, tuple[Expansion, ...]] = {
    "Base Game": (),
    "Prophecy of Kings": (Expansion.POK,),
    "Thunder's Edge": (Expansion.TE,),
    "PoK + Thunder's Edge": (Expansion.POK, Expansion.TE),
}
"""Named content combinations to choose from when setting up a game."""

base_game: GameInfo = load_game_info()
