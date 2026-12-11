"""Ration card and household member (owner: Shreya)."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Optional

from ..core.enums import CardStatus, CardType, MemberStatus
from ..core.errors import ValidationError
from ._validate import require_id


@dataclass
class Member:
    member_id: str
    card_id: str
    date_of_birth: date
    aadhaar_seeded: bool           # BR-04: only seeded members can authenticate
    added_on: date                 # BR-03: counts from the NEXT month if added mid-month
    status: MemberStatus = MemberStatus.ACTIVE
    status_changed_on: Optional[date] = None   # date of DECEASED / MIGRATED event

    def __post_init__(self) -> None:
        require_id(self.member_id, "member_id")
        require_id(self.card_id, "card_id")
        if self.date_of_birth > self.added_on:
            raise ValidationError(f"Member {self.member_id}: date of birth is after the date added")
        if self.status is not MemberStatus.ACTIVE and self.status_changed_on is None:
            raise ValidationError(f"Member {self.member_id}: {self.status.value} needs status_changed_on")


@dataclass
class RationCard:
    card_id: str
    card_type: CardType
    district_id: str
    home_shop_id: str
    status: CardStatus = CardStatus.ACTIVE
    lpg_connected: bool = False    # BR-02: kerosene only when False
    members: list[Member] = field(default_factory=list)

    def __post_init__(self) -> None:
        require_id(self.card_id, "card_id")
        require_id(self.district_id, "district_id")
        require_id(self.home_shop_id, "home_shop_id")

    def add_member(self, member: Member) -> None:
        if member.card_id != self.card_id:
            raise ValidationError(f"Member {member.member_id} belongs to card {member.card_id}, not {self.card_id}")
        if any(m.member_id == member.member_id for m in self.members):
            raise ValidationError(f"Duplicate member id {member.member_id} on card {self.card_id}")
        self.members.append(member)

    @property
    def has_seeded_member(self) -> bool:
        """BR-04: cards with no seeded member need a manual override to lift."""
        return any(m.aadhaar_seeded and m.status is MemberStatus.ACTIVE for m in self.members)
