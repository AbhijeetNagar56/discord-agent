import asyncio
from pathlib import Path
import tempfile

from db import save_match_results
import ocr


def _calculate_structured(image_path: str) -> list[dict]:
    """Build structured rows including per-player kills from ocr."""
    teams: dict[int, dict[str, int]] = {}
    for rank, name, kills in ocr.parse_screenshot(image_path):
        if rank is None:
            continue
        teams.setdefault(rank, {})[name] = kills

    rules = ocr.RULES
    placement_rules = rules["placement_points"]
    kill_points = rules["kill_points"]

    structured = []
    for rank in sorted(teams):
        player_kills = teams[rank]
        kills = sum(player_kills.values())
        placement_points = placement_rules.get(str(rank), 0)
        total_points = placement_points + kills * kill_points
        structured.append(
            {
                "rank": rank,
                "players": list(player_kills.keys()),
                "player_kills": player_kills,
                "kills": kills,
                "placement_points": placement_points,
                "total_points": total_points,
            }
        )
    return structured


async def process_match_screenshot(
    image_bytes: bytes,
    *,
    filename: str = "match.png",
    discord_channel_id: int | None = None,
    uploaded_by_discord_id: int | None = None,
    tournament_name: str | None = "PRO GRIND SCRIMS M4",
    map_name: str | None = "ERANGLE",
) -> dict:
    suffix = Path(filename).suffix or ".png"
    tmp_path: Path | None = None
    try:
        # Close before cv2 reads it (required on Windows file locking)
        with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
            tmp.write(image_bytes)
            tmp_path = Path(tmp.name)

        # EasyOCR is CPU/GPU blocking; keep the Discord event loop responsive
        results = await asyncio.to_thread(_calculate_structured, str(tmp_path))
    except Exception as e:
        print(f"OCR error for {filename}: {e}")
        return {"ok": False, "error": f"Failed to read screenshot: {e}"}
    finally:
        if tmp_path is not None:
            tmp_path.unlink(missing_ok=True)

    if not results:
        return {"ok": False, "error": "No valid match rows detected in screenshot."}

    try:
        match_id = await asyncio.to_thread(
            save_match_results,
            results,
            discord_channel_id=discord_channel_id,
            uploaded_by_discord_id=uploaded_by_discord_id,
            source_filename=filename,
            tournament_name=tournament_name,
            map_name=map_name,
        )
    except Exception as e:
        print(f"Supabase error for {filename}: {e}")
        return {"ok": False, "error": f"Failed to save match results to Supabase: {e}"}

    return {"ok": True, "match_id": match_id, "results": results}
