from pydantic import BaseModel, HttpUrl


class URLCreate(BaseModel):
    target_url: HttpUrl


class URLInfo(BaseModel):
    code: str
    target_url: HttpUrl
