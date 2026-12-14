"""Only the synthetic sandbox accepts these data contracts."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, SecretStr, model_validator


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, str_strip_whitespace=True)


class Login(Input):
    role: Literal["patient", "clinician", "laboratory", "governance"]
    password: SecretStr | None = Field(default=None, max_length=256)


class Version(Input):
    version: int = Field(ge=1, le=2**31 - 1)


class Decision(Input):
    claim_id: int = Field(ge=1, le=100)
    action: Literal["keep", "flag", "edit"]
    text: str = Field(default="", max_length=500)
    confirmed: bool = False

    @model_validator(mode="after")
    def check_text(self):
        if self.action == "edit" and not self.text:
            raise ValueError("An edit requires replacement text.")
        return self


class Review(Version):
    decisions: list[Decision] = Field(max_length=100)


class Attestation(Version):
    attest: bool
    omissions_checked: bool


class Correction(Input):
    case_id: str = Field(pattern=r"^C[0-9]{2}$")
    claim_id: int = Field(ge=1, le=100)
    reason: str = Field(min_length=1, max_length=500)


class Reply(Input):
    reply: str = Field(min_length=1, max_length=500)


class Consent(Input):
    granted: bool


class Assistance(Input):
    enabled: bool


class Step(Version):
    target: Literal["received", "verified", "released"]
