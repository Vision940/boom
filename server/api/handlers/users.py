from __future__ import annotations

from server import db
from server.games.context import GameContextProxy
from server.api.handlers.registry import handles
from server.api.responses.base import ApiResp

from static.games.boom.server.api.requests.users import (
    BoomUsersListReq
)
from static.games.boom.server.api.responses.users import (
    BoomUsersResp
)


BOOM_GAME = GameContextProxy(__name__)


@handles(BoomUsersListReq)
def sync(req: BoomUsersListReq) -> ApiResp:
    resp = BOOM_GAME.validate_api_req(req)
    if resp: return resp

    users = db.fetch_cols(
        """
        SELECT username
        FROM boom_users
        ORDER BY first_boomed_at, user_id
        """
    )

    return BoomUsersResp(users=users)

