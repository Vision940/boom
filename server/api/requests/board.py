from dataclasses import dataclass

from server.api.requests.base import ApiReq


@dataclass
class BoomBoardReq(ApiReq):
    users: list[str] | None = None


@dataclass
class BoomBoardCmdReq(BoomBoardReq):
    command: str | None = None


@dataclass
class BoomBoardTopReq(BoomBoardReq):
    count: int = 5


class BoomBoardAvgReq(BoomBoardReq): ...
class BoomBoardFreqReq(BoomBoardReq): ...
class BoomBoardDroughtReq(BoomBoardReq): ...

