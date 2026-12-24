from datetime import datetime, timezone
import os
from supabase import Client, create_client


def get_supabase() -> Client:
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_SERVICE_ROLE_KEY")
    if not url or not key:
        raise RuntimeError("SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY must be set.")
    return create_client(url, key)


def save_match_results(
    results: list[dict],
    *,
    discord_channel_id: int | None = None,
    uploaded_by_discord_id: int | None = None,
    source_filename: str | None = None,
    tournament_name: str | None = None,
    map_name: str | None = None,
) -> str:
    """
    Insert a match and its placement/player rows into Supabase.
    Each item in `results` expects:
      rank (int), players (list[str]), player_kills (dict[str, int]),
      kills (int), placement_points (int), total_points (int).
    """
    if not results:
        raise ValueError("Cannot save empty match results.")

    sb = get_supabase()

    match_resp = (
        sb.table("matches")
        .insert(
            {
                "discord_channel_id": discord_channel_id,
                "uploaded_by_discord_id": uploaded_by_discord_id,
                "source_filename": source_filename,
                "tournament_name": tournament_name,
                "map_name": map_name,
            }
        )
        .execute()
    )
    if not match_resp.data:
        raise RuntimeError("Failed to create match record in Supabase.")
    match_id = match_resp.data[0]["id"]

    result_rows = []
    player_rows = []
    leaderboard_deltas = []

    for item in results:
        rank = int(item["rank"])
        players = list(item.get("players", []))
        player_kills = item.get("player_kills") or {}
        kills = int(item["kills"])
        placement_points = int(item["placement_points"])
        total_points = int(item["total_points"])

        result_rows.append(
            {
                "match_id": match_id,
                "placement_rank": rank,
                "players": players,
                "kills": kills,
                "placement_points": placement_points,
                "total_points": total_points,
            }
        )

        for ign in players:
            player_rows.append(
                {
                    "match_id": match_id,
                    "placement_rank": rank,
                    "player_ign": ign,
                    "kills": int(player_kills.get(ign, 0)),
                }
            )

        leaderboard_deltas.append((rank, kills, placement_points, total_points))

    if result_rows:
        sb.table("match_results").upsert(
            result_rows, on_conflict="match_id,placement_rank"
        ).execute()

    if player_rows:
        sb.table("player_match_stats").upsert(
            player_rows, on_conflict="match_id,placement_rank,player_ign"
        ).execute()

    # Update rank-keyed leaderboard only after match rows are persisted
    now_iso = datetime.now(timezone.utc).isoformat()
    for rank, kills, placement_points, total_points in leaderboard_deltas:
        team_key = f"rank_{rank}"
        existing = (
            sb.table("leaderboard")
            .select("*")
            .eq("team_key", team_key)
            .execute()
        )
        if existing.data:
            cur = existing.data[0]
            sb.table("leaderboard").update(
                {
                    "matches_played": cur["matches_played"] + 1,
                    "total_kills": cur["total_kills"] + kills,
                    "total_placement_points": cur["total_placement_points"] + placement_points,
                    "total_points": cur["total_points"] + total_points,
                    "updated_at": now_iso,
                }
            ).eq("team_key", team_key).execute()
        else:
            sb.table("leaderboard").insert(
                {
                    "team_key": team_key,
                    "display_name": f"Rank {rank} Roster",
                    "matches_played": 1,
                    "total_kills": kills,
                    "total_placement_points": placement_points,
                    "total_points": total_points,
                    "updated_at": now_iso,
                }
            ).execute()

    return match_id
