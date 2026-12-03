
class ClashRoyalAPIError(Exception):

    def __init__(self, status: int, message: str, url: str | None = None):
        self.status = status
        self.message  = message
        self.url = url
        super().__init__(f"{status} ({url}) : {message}")
