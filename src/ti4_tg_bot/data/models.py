"""Data models."""

from enum import Enum
from typing import Iterable

from pydantic import BaseModel, HttpUrl, model_validator


class Expansion(str, Enum):
    """Content source: the base game or an expansion."""

    BASE = "BASE"
    POK = "POK"  # Prophecy of Kings
    TE = "TE"  # Thunder's Edge


class Wormhole(str, Enum):
    """Wormhole type."""

    NO_WORMHOLE = "NO_WORMHOLE"
    ALPHA = "ALPHA"
    BETA = "BETA"
    GAMMA = "GAMMA"
    DELTA = "DELTA"
    EPSILON = "EPSILON"


class Anomaly(str, Enum):
    """Anomaly type."""

    GRAVITY_RIFT = "GRAVITY_RIFT"
    NEBULA = "NEBULA"
    ASTEROID_FIELD = "ASTEROID_FIELD"
    SUPERNOVA = "SUPERNOVA"
    ENTROPIC_SCAR = "ENTROPIC_SCAR"


class PlanetTrait(str, Enum):
    """Planet trait."""

    CULTURAL = "CULTURAL"
    HAZARDOUS = "HAZARDOUS"
    INDUSTRIAL = "INDUSTRIAL"


class TechSpecialty(str, Enum):
    """Tech specialty (skip)."""

    GREEN = "GREEN"
    RED = "RED"
    YELLOW = "YELLOW"
    BLUE = "BLUE"


MECATOL_TILE_NUMBERS = frozenset({18, 112})
"""Tile numbers of Mecatol Rex: base game (18) and Thunder's Edge (112)."""


class TileColor(str, Enum):
    """Color of a tile's back, i.e. which pool it belongs to."""

    BLUE = "BLUE"
    RED = "RED"
    HOME = "HOME"
    MECATOL = "MECATOL"


class Planet(BaseModel):
    """Planet information. Space stations are modelled as planets."""

    name: str
    resources: int
    influence: int
    traits: list[PlanetTrait] = []  # Thunder's Edge planets can have several
    techs: list[TechSpecialty] = []  # ... and several tech specialties
    legendary: bool = False
    space_station: bool = False


class Tile(BaseModel):
    """Tile information."""

    number: int
    race: str | None = None  # for home worlds
    wormhole: Wormhole = Wormhole.NO_WORMHOLE
    anomalies: list[Anomaly] = []  # e.g. The Watchtower is both a rift and asteroids
    planets: list[Planet] = []
    color: TileColor | None = None  # set by the TileSet holding the tile

    @property
    def is_empty(self) -> bool:
        """Whether the tile has no planets."""
        return len(self.planets) == 0


class TileSet(BaseModel):
    """Tile set."""

    mecatol: Tile
    blue_tiles: list[Tile]
    red_tiles: list[Tile]
    home_tiles: list[Tile]

    @model_validator(mode="after")
    def _set_colors(self) -> "TileSet":
        """Mark each tile with the pool it belongs to."""
        self.mecatol.color = TileColor.MECATOL
        for tiles, color in [
            (self.blue_tiles, TileColor.BLUE),
            (self.red_tiles, TileColor.RED),
            (self.home_tiles, TileColor.HOME),
        ]:
            for tile in tiles:
                tile.color = color
        return self

    @model_validator(mode="after")
    def _chk_unique_numbers(self) -> "TileSet":
        """Ensure tile numbers are unique."""
        nums = [t.number for t in self.all_tiles]
        dupes = sorted({n for n in nums if nums.count(n) > 1})
        if dupes:
            raise ValueError(f"Duplicate tile numbers: {dupes}")
        return self

    @property
    def all_tiles(self) -> list[Tile]:
        """Get all tiles as a list, sorted by number."""
        raw = [self.mecatol] + self.blue_tiles + self.red_tiles + self.home_tiles
        res = sorted(raw, key=lambda x: x.number)
        return res

    def get_faction_home(self, faction_name: str) -> Tile:
        """Get the home tile for some faction."""
        found = [ht for ht in self.home_tiles if ht.race == faction_name]
        if len(found) != 1:
            raise ValueError(f"Unknown or ambigious faction name: {faction_name}")
        return found[0]

    def get_by_number(self, num: int) -> Tile:
        """Get a tile by number."""
        for tile in self.all_tiles:
            if tile.number == num:
                return tile
        raise ValueError(f"No tile exists for number: {num}")

    def __getitem__(self, val: int) -> Tile:
        """Get a tile by number (dict style)."""
        try:
            return self.get_by_number(val)
        except ValueError as ve:
            raise KeyError(val) from ve


class Faction(BaseModel):
    """Faction information."""

    name: str
    wiki: HttpUrl
    home_options: list[str] = []
    """Factions whose home system this faction uses instead of its own.

    Empty for almost every faction. The Council Keleres has no home tile:
    it uses the home system of one of these factions that is not in play.
    """

    @property
    def borrows_home(self) -> bool:
        """Whether this faction uses another faction's home system."""
        return len(self.home_options) > 0


class PartialTileSet(BaseModel):
    """Tiles added by one content source."""

    mecatol: Tile | None = None  # if set, replaces the current Mecatol Rex
    blue_tiles: list[Tile] = []
    red_tiles: list[Tile] = []
    home_tiles: list[Tile] = []


class ContentPack(BaseModel):
    """Content of the base game or of a single expansion."""

    name: str
    expansion: Expansion
    requires: list[Expansion] = []
    factions: list[Faction] = []
    tiles: PartialTileSet = PartialTileSet()


class GameInfo(BaseModel):
    """Game setup info."""

    name: str = "Base Game"
    expansions: list[Expansion] = []
    min_players: int
    max_players: int
    factions: list[Faction]
    tiles: TileSet

    @property
    def faction_names(self) -> list[str]:
        """Faction names."""
        return [x.name for x in self.factions]

    def get_faction(self, name: str) -> Faction:
        """Get a faction by name."""
        for fac in self.factions:
            if fac.name == name:
                return fac
        raise ValueError(f"Unknown faction: {name}")

    @model_validator(mode="after")
    def _chk_faction_tiles(self) -> "GameInfo":
        """Ensure faction tiles correspond to the factions."""
        tile_races = {ht.race for ht in self.tiles.home_tiles}
        fns = {f.name for f in self.factions if not f.borrows_home}
        if tile_races != fns:
            raise ValueError(
                f"Faction mismatch: {tile_races - fns}, {fns - tile_races}"
            )
        for fac in self.factions:
            bad = [o for o in fac.home_options if o not in fns]
            if bad:
                raise ValueError(
                    f"{fac.name} borrows homes of factions without one: {bad}"
                )

        return self

    def free_home_options(
        self, faction_name: str, in_play: Iterable[str] = ()
    ) -> list[str]:
        """Home options of a faction whose factions are not in play."""
        taken = set(in_play)
        return [
            o for o in self.get_faction(faction_name).home_options if o not in taken
        ]

    def pickable_factions(
        self, available: Iterable[str], picked: Iterable[str]
    ) -> list[str]:
        """Of the available factions, those that can be picked now.

        Picking must leave every picked faction that borrows a home with a free
        option, and a faction that borrows a home needs a free option itself.
        """
        picked = list(picked)
        res: list[str] = []
        for name in available:
            after = [*picked, name]
            ok = all(
                self.free_home_options(f, after)
                for f in after
                if self.get_faction(f).borrows_home
            )
            if ok:
                res.append(name)
        return res

    @classmethod
    def combine(
        cls,
        base: ContentPack,
        expansions: Iterable[ContentPack] = (),
        *,
        min_players: int = 1,
        max_players: int = 6,
    ) -> "GameInfo":
        """Combine the base game with expansions into a single game setup."""
        exps = list(expansions)
        if base.tiles.mecatol is None:
            raise ValueError("The base content must define Mecatol Rex.")
        present = {base.expansion, *[e.expansion for e in exps]}
        for pack in exps:
            missing = set(pack.requires) - present
            if missing:
                raise ValueError(f"{pack.name} requires: {sorted(missing)}")

        packs = [base, *exps]
        mecatol = base.tiles.mecatol
        for pack in exps:
            if pack.tiles.mecatol is not None:
                mecatol = pack.tiles.mecatol
        tiles = TileSet(
            mecatol=mecatol.model_copy(deep=True),
            blue_tiles=[
                t.model_copy(deep=True) for p in packs for t in p.tiles.blue_tiles
            ],
            red_tiles=[
                t.model_copy(deep=True) for p in packs for t in p.tiles.red_tiles
            ],
            home_tiles=[
                t.model_copy(deep=True) for p in packs for t in p.tiles.home_tiles
            ],
        )
        return cls(
            name=" + ".join(p.name for p in packs),
            expansions=[e.expansion for e in exps],
            min_players=min_players,
            max_players=max_players,
            factions=[f for p in packs for f in p.factions],
            tiles=tiles,
        )
