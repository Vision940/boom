from __future__ import annotations

from server import db
from server.games.context import GameContextProxy
from server.api.handlers.registry import handles

from static.games.boom.server.api.requests.board import (
    BoomBoardAvgReq,
    BoomBoardCmdReq,
    BoomBoardFreqReq,
    BoomBoardDroughtReq,
    BoomBoardTopReq,
)
from static.games.boom.server.api.responses.board import (
    BoomBoardResp
)


BOOM_GAME = GameContextProxy(__name__)


def _command_board(rows, value="value"):
    board = {}
    for row in rows:
        board.setdefault(row["user"], {})[row["command"]] = row[value]
    return board


def _board_users(rows, requested=None):
    available = list(dict.fromkeys(row["user"] for row in rows))
    if requested is None: return available
    available_set = set(available)
    return [user for user in dict.fromkeys(requested) if user in available_set]


@handles(BoomBoardAvgReq)
def avg(req: BoomBoardAvgReq) -> ApiResp:
    resp = BOOM_GAME.validate_api_req(req)
    if resp: return resp

    rows = db.fetch_rows(
        """
        SELECT
            b.username AS user,
            s.command,
            s.avg_score AS value
        FROM boom_command_stats s
        JOIN boom_users b
          ON b.user_id = s.user_id
        ORDER BY
            b.first_boomed_at,
            b.user_id,
            s.command
        """
    )

    return BoomBoardResp(board=_command_board(rows), users=_board_users(rows, requested=req.users))


@handles(BoomBoardCmdReq)
def cmd(req: BoomBoardCmdReq) -> ApiResp:
    resp = BOOM_GAME.validate_api_req(req)
    if resp: return resp

    rows = db.fetch_rows(
        """
        SELECT
            b.username AS user,
            %(command)s AS command,
            s.avg_score AS avg,
            s.entry_count AS freq
        FROM boom_users b
        LEFT JOIN boom_command_stats s
          ON s.user_id = b.user_id
         AND s.command = %(command)s
        ORDER BY
            b.first_boomed_at,
            b.user_id
        """,
        {
            "command": req.command
        }
    )

    return BoomBoardResp(
        board={
            "avg": _command_board(rows, "avg"),
            "freq": _command_board(rows, "freq")
        },
        users=_board_users(rows, requested=req.users)
    )


@handles(BoomBoardFreqReq)
def freq(req: BoomBoardFreqReq) -> ApiResp:
    resp = BOOM_GAME.validate_api_req(req)
    if resp: return resp

    rows = db.fetch_rows(
        """
        SELECT
            b.username AS user,
            s.command,
            s.entry_count AS value
        FROM boom_command_stats s
        JOIN boom_users b
          ON b.user_id = s.user_id
        ORDER BY
            b.first_boomed_at,
            b.user_id,
            s.command
        """
    )

    return BoomBoardResp(board=_command_board(rows), users=_board_users(rows, requested=req.users))


@handles(BoomBoardDroughtReq)
def drought(req: BoomBoardDroughtReq) -> ApiResp:
    resp = BOOM_GAME.validate_api_req(req)
    if resp: return resp

    rows = db.fetch_rows(
        """
        SELECT
            b.username AS user,
            COALESCE(h.drought, 0) AS longest,
            COALESCE(c.drought, 0) AS current
        FROM boom_users b
        LEFT JOIN boom_highest_droughts h
          ON h.user_id = b.user_id
        LEFT JOIN boom_current_droughts c
          ON c.user_id = b.user_id
        ORDER BY
            b.first_boomed_at,
            b.user_id
        """
    )

    board = {
        row["user"]: {
            "longest": row["longest"],
            "current": row["current"]
        } for row in rows
    }

    return BoomBoardResp(board=board, users=_board_users(rows, requested=req.users))


@handles(BoomBoardTopReq)
def top(req: BoomBoardTopReq) -> ApiResp:
    resp = BOOM_GAME.validate_api_req(req)
    if resp: return resp

    rows = db.fetch_rows(
        """
        WITH ranked AS (
            SELECT
                s.user_id,
                s.command,
                s.entry_count,
                ROW_NUMBER() OVER (
                    PARTITION BY s.user_id
                    ORDER BY
                        s.entry_count DESC,
                        s.command ASC
                ) AS place
            FROM boom_command_stats s
        )
        SELECT
            b.username AS user,
            r.place,
            r.command,
            r.entry_count AS count
        FROM ranked r
        JOIN boom_users b
          ON b.user_id = r.user_id
        WHERE r.place <= %(count)s
        ORDER BY
            b.first_boomed_at,
            b.user_id,
            r.place
        """,
        {
            "count": req.count
        }
    )

    board = {}
    for row in rows:
        board.setdefault(row["user"], {})[str(row["place"])] = f"{row['command']} {row['count']}"

    return BoomBoardResp(board=board, users=_board_users(rows, requested=req.users))

