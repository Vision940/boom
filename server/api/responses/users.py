from server.api.responses.base import respdataclass, ApiResp

@respdataclass
class BoomUsersResp(ApiResp):
    users: list[str]

