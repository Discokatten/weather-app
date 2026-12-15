from __future__ import annotations

import datetime
import uuid
from typing import (
    Annotated,
    Literal,
    Optional,
    TypedDict,
)
from typing_extensions import NotRequired, TypeAlias

from pydantic import BaseModel, Field, JsonValue

AuthAalLevel: TypeAlias = Literal["aal1", "aal2", "aal3"]

AuthCodeChallengeMethod: TypeAlias = Literal["s256", "plain"]

AuthFactorStatus: TypeAlias = Literal["unverified", "verified"]

AuthFactorType: TypeAlias = Literal["totp", "webauthn", "phone", "recovery_code"]

AuthOauthAuthorizationStatus: TypeAlias = Literal["pending", "approved", "denied", "expired"]

AuthOauthClientType: TypeAlias = Literal["public", "confidential"]

AuthOauthRegistrationType: TypeAlias = Literal["dynamic", "manual"]

AuthOauthResponseType: TypeAlias = Literal["code"]

AuthOneTimeTokenType: TypeAlias = Literal["confirmation_token", "reauthentication_token", "recovery_token", "email_change_token_new", "email_change_token_current", "phone_change_token"]

RealtimeAction: TypeAlias = Literal["INSERT", "UPDATE", "DELETE", "TRUNCATE", "ERROR"]

RealtimeEqualityOp: TypeAlias = Literal["eq", "neq", "lt", "lte", "gt", "gte", "in", "like", "ilike", "is", "match", "imatch", "isdistinct"]

StorageBuckettype: TypeAlias = Literal["STANDARD", "ANALYTICS", "VECTOR"]

class PublicClothing(BaseModel):
    family_id: Optional[uuid.UUID] = Field(alias="family_id")
    layer: str = Field(alias="layer")
    name: str = Field(alias="name")
    pk: int = Field(alias="pk")
    size: Optional[str] = Field(alias="size")
    size_system: Optional[str] = Field(alias="size_system")
    type: str = Field(alias="type")
    warmth: int = Field(alias="warmth")

class PublicClothingInsert(TypedDict):
    family_id: NotRequired[Annotated[Optional[uuid.UUID], Field(alias="family_id")]]
    layer: Annotated[str, Field(alias="layer")]
    name: Annotated[str, Field(alias="name")]
    pk: NotRequired[Annotated[int, Field(alias="pk")]]
    size: NotRequired[Annotated[Optional[str], Field(alias="size")]]
    size_system: NotRequired[Annotated[Optional[str], Field(alias="size_system")]]
    type: Annotated[str, Field(alias="type")]
    warmth: Annotated[int, Field(alias="warmth")]

class PublicClothingUpdate(TypedDict):
    family_id: NotRequired[Annotated[Optional[uuid.UUID], Field(alias="family_id")]]
    layer: NotRequired[Annotated[str, Field(alias="layer")]]
    name: NotRequired[Annotated[str, Field(alias="name")]]
    pk: NotRequired[Annotated[int, Field(alias="pk")]]
    size: NotRequired[Annotated[Optional[str], Field(alias="size")]]
    size_system: NotRequired[Annotated[Optional[str], Field(alias="size_system")]]
    type: NotRequired[Annotated[str, Field(alias="type")]]
    warmth: NotRequired[Annotated[int, Field(alias="warmth")]]

class PublicClothingComment(BaseModel):
    id: int = Field(alias="id")
    clothing_pk: int = Field(alias="clothing_pk")
    family_id: uuid.UUID = Field(alias="family_id")
    user_id: uuid.UUID = Field(alias="user_id")
    content: str = Field(alias="content")
    created_at: datetime.datetime = Field(alias="created_at")

class PublicClothingCommentInsert(TypedDict):
    clothing_pk: Annotated[int, Field(alias="clothing_pk")]
    family_id: Annotated[uuid.UUID, Field(alias="family_id")]
    user_id: Annotated[uuid.UUID, Field(alias="user_id")]
    content: Annotated[str, Field(alias="content")]

class PublicClothingSeason(BaseModel):
    clothing_pk: int = Field(alias="clothing_pk")
    season: str = Field(alias="season")

class PublicClothingSeasonInsert(TypedDict):
    clothing_pk: Annotated[int, Field(alias="clothing_pk")]
    season: Annotated[str, Field(alias="season")]

class PublicClothingSeasonUpdate(TypedDict):
    clothing_pk: NotRequired[Annotated[int, Field(alias="clothing_pk")]]
    season: NotRequired[Annotated[str, Field(alias="season")]]

class PublicClothingWeather(BaseModel):
    clothing_pk: int = Field(alias="clothing_pk")
    weather: str = Field(alias="weather")

class PublicClothingWeatherInsert(TypedDict):
    clothing_pk: Annotated[int, Field(alias="clothing_pk")]
    weather: Annotated[str, Field(alias="weather")]

class PublicClothingWeatherUpdate(TypedDict):
    clothing_pk: NotRequired[Annotated[int, Field(alias="clothing_pk")]]
    weather: NotRequired[Annotated[str, Field(alias="weather")]]

class PublicFamilies(BaseModel):
    created_at: datetime.datetime = Field(alias="created_at")
    created_by: uuid.UUID = Field(alias="created_by")
    id: uuid.UUID = Field(alias="id")
    name: str = Field(alias="name")

class PublicFamiliesInsert(TypedDict):
    created_at: NotRequired[Annotated[datetime.datetime, Field(alias="created_at")]]
    created_by: Annotated[uuid.UUID, Field(alias="created_by")]
    id: NotRequired[Annotated[uuid.UUID, Field(alias="id")]]
    name: Annotated[str, Field(alias="name")]

class PublicFamiliesUpdate(TypedDict):
    created_at: NotRequired[Annotated[datetime.datetime, Field(alias="created_at")]]
    created_by: NotRequired[Annotated[uuid.UUID, Field(alias="created_by")]]
    id: NotRequired[Annotated[uuid.UUID, Field(alias="id")]]
    name: NotRequired[Annotated[str, Field(alias="name")]]

class PublicFamilyActivity(BaseModel):
    action: str = Field(alias="action")
    actor_id: Optional[uuid.UUID] = Field(alias="actor_id")
    after_data: Optional[JsonValue] = Field(alias="after_data")
    before_data: Optional[JsonValue] = Field(alias="before_data")
    entity_id: Optional[str] = Field(alias="entity_id")
    entity_type: str = Field(alias="entity_type")
    family_id: uuid.UUID = Field(alias="family_id")
    id: int = Field(alias="id")
    occurred_at: datetime.datetime = Field(alias="occurred_at")

class PublicFamilyActivityInsert(TypedDict):
    action: Annotated[str, Field(alias="action")]
    actor_id: NotRequired[Annotated[Optional[uuid.UUID], Field(alias="actor_id")]]
    after_data: NotRequired[Annotated[Optional[JsonValue], Field(alias="after_data")]]
    before_data: NotRequired[Annotated[Optional[JsonValue], Field(alias="before_data")]]
    entity_id: NotRequired[Annotated[Optional[str], Field(alias="entity_id")]]
    entity_type: Annotated[str, Field(alias="entity_type")]
    family_id: Annotated[uuid.UUID, Field(alias="family_id")]
    id: NotRequired[Annotated[int, Field(alias="id")]]
    occurred_at: NotRequired[Annotated[datetime.datetime, Field(alias="occurred_at")]]

class PublicFamilyActivityUpdate(TypedDict):
    action: NotRequired[Annotated[str, Field(alias="action")]]
    actor_id: NotRequired[Annotated[Optional[uuid.UUID], Field(alias="actor_id")]]
    after_data: NotRequired[Annotated[Optional[JsonValue], Field(alias="after_data")]]
    before_data: NotRequired[Annotated[Optional[JsonValue], Field(alias="before_data")]]
    entity_id: NotRequired[Annotated[Optional[str], Field(alias="entity_id")]]
    entity_type: NotRequired[Annotated[str, Field(alias="entity_type")]]
    family_id: NotRequired[Annotated[uuid.UUID, Field(alias="family_id")]]
    id: NotRequired[Annotated[int, Field(alias="id")]]
    occurred_at: NotRequired[Annotated[datetime.datetime, Field(alias="occurred_at")]]

class PublicFamilyInvites(BaseModel):
    accepted_at: Optional[datetime.datetime] = Field(alias="accepted_at")
    accepted_by: Optional[uuid.UUID] = Field(alias="accepted_by")
    created_at: datetime.datetime = Field(alias="created_at")
    expires_at: datetime.datetime = Field(alias="expires_at")
    family_id: uuid.UUID = Field(alias="family_id")
    id: uuid.UUID = Field(alias="id")
    invited_by: uuid.UUID = Field(alias="invited_by")
    invited_email: str = Field(alias="invited_email")
    token_hash: str = Field(alias="token_hash")

class PublicFamilyInvitesInsert(TypedDict):
    accepted_at: NotRequired[Annotated[Optional[datetime.datetime], Field(alias="accepted_at")]]
    accepted_by: NotRequired[Annotated[Optional[uuid.UUID], Field(alias="accepted_by")]]
    created_at: NotRequired[Annotated[datetime.datetime, Field(alias="created_at")]]
    expires_at: Annotated[datetime.datetime, Field(alias="expires_at")]
    family_id: Annotated[uuid.UUID, Field(alias="family_id")]
    id: NotRequired[Annotated[uuid.UUID, Field(alias="id")]]
    invited_by: Annotated[uuid.UUID, Field(alias="invited_by")]
    invited_email: Annotated[str, Field(alias="invited_email")]
    token_hash: Annotated[str, Field(alias="token_hash")]

class PublicFamilyInvitesUpdate(TypedDict):
    accepted_at: NotRequired[Annotated[Optional[datetime.datetime], Field(alias="accepted_at")]]
    accepted_by: NotRequired[Annotated[Optional[uuid.UUID], Field(alias="accepted_by")]]
    created_at: NotRequired[Annotated[datetime.datetime, Field(alias="created_at")]]
    expires_at: NotRequired[Annotated[datetime.datetime, Field(alias="expires_at")]]
    family_id: NotRequired[Annotated[uuid.UUID, Field(alias="family_id")]]
    id: NotRequired[Annotated[uuid.UUID, Field(alias="id")]]
    invited_by: NotRequired[Annotated[uuid.UUID, Field(alias="invited_by")]]
    invited_email: NotRequired[Annotated[str, Field(alias="invited_email")]]
    token_hash: NotRequired[Annotated[str, Field(alias="token_hash")]]

class PublicFamilyMembers(BaseModel):
    family_id: uuid.UUID = Field(alias="family_id")
    joined_at: datetime.datetime = Field(alias="joined_at")
    member_role: str = Field(alias="member_role")
    user_id: uuid.UUID = Field(alias="user_id")

class PublicFamilyMembersInsert(TypedDict):
    family_id: Annotated[uuid.UUID, Field(alias="family_id")]
    joined_at: NotRequired[Annotated[datetime.datetime, Field(alias="joined_at")]]
    member_role: NotRequired[Annotated[str, Field(alias="member_role")]]
    user_id: Annotated[uuid.UUID, Field(alias="user_id")]

class PublicFamilyMembersUpdate(TypedDict):
    family_id: NotRequired[Annotated[uuid.UUID, Field(alias="family_id")]]
    joined_at: NotRequired[Annotated[datetime.datetime, Field(alias="joined_at")]]
    member_role: NotRequired[Annotated[str, Field(alias="member_role")]]
    user_id: NotRequired[Annotated[uuid.UUID, Field(alias="user_id")]]

class PublicProfile(BaseModel):
    family_id: Optional[uuid.UUID] = Field(alias="family_id")
    name: str = Field(alias="name")
    pk: int = Field(alias="pk")
    user_id: uuid.UUID = Field(alias="user_id")

class PublicProfileInsert(TypedDict):
    family_id: NotRequired[Annotated[Optional[uuid.UUID], Field(alias="family_id")]]
    name: Annotated[str, Field(alias="name")]
    pk: NotRequired[Annotated[int, Field(alias="pk")]]
    user_id: NotRequired[Annotated[uuid.UUID, Field(alias="user_id")]]

class PublicProfileUpdate(TypedDict):
    family_id: NotRequired[Annotated[Optional[uuid.UUID], Field(alias="family_id")]]
    name: NotRequired[Annotated[str, Field(alias="name")]]
    pk: NotRequired[Annotated[int, Field(alias="pk")]]
    user_id: NotRequired[Annotated[uuid.UUID, Field(alias="user_id")]]
