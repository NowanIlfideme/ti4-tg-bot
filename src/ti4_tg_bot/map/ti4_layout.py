"""Layout for a TI4 map (to generate)."""

from pydantic import BaseModel, Field, TypeAdapter, ValidationInfo, field_validator
from typing_extensions import Annotated

from ti4_tg_bot.data.models import MECATOL_TILE_NUMBERS, GameInfo, Tile

from .annots import TextMapAnnotation
from .hexes import HexCoord
from .ti4_map import PlaceholderTile, TIMaybeMap

N_MIN_PLAYERS = 1  # FIXME at least 3 players

CoordLike = HexCoord | tuple[int, int] | tuple[int, int, int]
to_coord = TypeAdapter(HexCoord).validate_python


class CoordWithAnnotation(BaseModel):
    """Coordinate with additional annotation."""

    at: HexCoord
    name: str
    annot: str | None = None

    @property
    def full_annotation(self) -> str:
        """Full annotation, including name."""
        if self.annot is None:
            return self.name
        return f"{self.name} {self.annot}"


class TILayout(BaseModel):
    """Layout definition, with proper types."""

    name: str
    players: Annotated[int, Field(ge=N_MIN_PLAYERS)]
    fixed_tiles: dict[HexCoord, int] = {}
    home_tiles: list[CoordWithAnnotation]
    free_tiles: list[HexCoord]

    @field_validator("home_tiles", mode="after")
    @classmethod
    def _check_home_tiles(
        cls, v: list[HexCoord], info: ValidationInfo
    ) -> list[HexCoord]:
        """Ensure home tiles are correct."""
        players = info.data["players"]
        if len(v) != players:
            raise ValueError(f"Expected {players} home tiles, got: {len(v)}")
        return v

    def to_maybe_map(self, game_info: GameInfo) -> TIMaybeMap:
        """Convert to map."""
        cells: dict[HexCoord, Tile | PlaceholderTile] = {}
        annotations: list[TextMapAnnotation] = []
        num_to_tile = {x.number: x for x in game_info.tiles.all_tiles}
        # Set free tiles
        for coord in self.free_tiles:
            cells[coord] = PlaceholderTile()
        # Set home tiles
        for htile in self.home_tiles:
            coord = htile.at
            cells[coord] = PlaceholderTile(home_name=htile.name)
            annotations.append(
                TextMapAnnotation(
                    cell=coord,
                    text=htile.full_annotation,
                    offset=(-150, 0),
                    font_size=80,
                )
            )
        # Set fixed tiles
        for coord, tile_num in self.fixed_tiles.items():
            if tile_num in MECATOL_TILE_NUMBERS:
                # Use whichever Mecatol Rex the selected expansions provide
                cells[coord] = game_info.tiles.mecatol
            else:
                cells[coord] = num_to_tile[tile_num]
        return TIMaybeMap(cells=cells, annotations=annotations)


class _FixedTile(BaseModel):
    """A fixed tile."""

    at: CoordLike
    number: int
    # Maybe allow names too? Though tiles don't really have names.


class YamlTILayout(BaseModel):
    """Layout definition in YAML.

    This is only needed for YAML schema checking.
    Technically the schema can be updated manually, but... not yet good enough for that.
    """

    name: str
    players: Annotated[int, Field(ge=N_MIN_PLAYERS)]
    fixed_tiles: list[_FixedTile] = []
    home_tiles: list[CoordLike | CoordWithAnnotation]
    free_tiles: list[CoordLike]

    def fix_layout(self) -> TILayout:
        """Convert to proper layout."""
        fixed_tiles = {to_coord(ft.at): ft.number for ft in self.fixed_tiles}
        home_tiles: list[CoordWithAnnotation] = []
        for i, ht in enumerate(self.home_tiles):
            if isinstance(ht, CoordWithAnnotation):
                home_tiles.append(ht)
            else:  # bare coordinate: name homes A, B, C, ...
                home_tiles.append(
                    CoordWithAnnotation(at=to_coord(ht), name=chr(ord("A") + i))
                )
        free_tiles = [to_coord(ft) for ft in self.free_tiles]
        return TILayout(
            name=self.name,
            players=self.players,
            fixed_tiles=fixed_tiles,
            home_tiles=home_tiles,
            free_tiles=free_tiles,
        )

    @field_validator("home_tiles", mode="after")
    @classmethod
    def _check_home_tiles(
        cls, v: list[CoordLike], info: ValidationInfo
    ) -> list[CoordLike]:
        """Ensure home tiles are correct."""
        players = info.data["players"]
        if len(v) != players:
            raise ValueError(f"Expected {players} home tiles, got: {len(v)}")
        return v
