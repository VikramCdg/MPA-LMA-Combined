from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Optional
from uuid import UUID

from difflib import SequenceMatcher

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import InsuranceCarrier, Practice


class InsuranceFitStatus(str, Enum):
    ACCEPTED = "accepted"
    NOT_ACCEPTED = "not_accepted"
    UNCLEAR = "unclear"
    PENDING = "pending"


@dataclass
class InsuranceCheckResult:
    status: InsuranceFitStatus
    carrier_matched: str | None
    plan_type_matched: str | None
    message: str
    confidence: float
    self_pay_info: dict | None


def fuzzy_match_carrier(
    input_name: str, carriers: list[InsuranceCarrier]
) -> tuple[Optional[InsuranceCarrier], float]:
    input_lower = input_name.lower().strip()
    best_match: Optional[InsuranceCarrier] = None
    best_score = 0.0

    for carrier in carriers:
        if input_lower == carrier.name.lower():
            return carrier, 1.0
        aliases = carrier.aliases or []
        for alias in aliases:
            alias_lower = alias.lower()
            if input_lower == alias_lower:
                return carrier, 1.0
            score = SequenceMatcher(None, input_lower, alias_lower).ratio()
            if score > best_score:
                best_score = score
                best_match = carrier

        score = SequenceMatcher(None, input_lower, carrier.name.lower()).ratio()
        if score > best_score:
            best_score = score
            best_match = carrier

    return best_match, best_score


class InsuranceService:
    def __init__(self, db_session: AsyncSession):
        self.db = db_session

    async def check_fit(
        self, practice_id: UUID, carrier_name: str, plan_type: str | None = None
    ) -> InsuranceCheckResult:
        result = await self.db.execute(
            select(InsuranceCarrier)
            .where(InsuranceCarrier.practice_id == practice_id)
            .where(InsuranceCarrier.is_active == True)  # noqa: E712
        )
        carriers = result.scalars().all()

        if not carriers:
            return InsuranceCheckResult(
                status=InsuranceFitStatus.UNCLEAR,
                carrier_matched=None,
                plan_type_matched=None,
                message="We couldn't verify your insurance. Our team will confirm coverage.",
                confidence=0.0,
                self_pay_info=await self._get_self_pay_info(practice_id),
            )

        matched_carrier, confidence = fuzzy_match_carrier(carrier_name, carriers)

        if not matched_carrier or confidence < 0.5:
            return InsuranceCheckResult(
                status=InsuranceFitStatus.UNCLEAR,
                carrier_matched=None,
                plan_type_matched=None,
                message="We're not sure if we accept that insurance. Our team will verify.",
                confidence=confidence,
                self_pay_info=await self._get_self_pay_info(practice_id),
            )

        if not matched_carrier.is_accepted:
            return InsuranceCheckResult(
                status=InsuranceFitStatus.NOT_ACCEPTED,
                carrier_matched=matched_carrier.name,
                plan_type_matched=None,
                message=f"Unfortunately, we don't accept {matched_carrier.name}.",
                confidence=confidence,
                self_pay_info=await self._get_self_pay_info(practice_id),
            )

        if plan_type:
            plan_type_upper = plan_type.upper().strip()
            accepted_plans = [p.upper() for p in (matched_carrier.accepted_plan_types or [])]
            rejected_plans = [p.upper() for p in (matched_carrier.rejected_plan_types or [])]

            if rejected_plans and plan_type_upper in rejected_plans:
                return InsuranceCheckResult(
                    status=InsuranceFitStatus.NOT_ACCEPTED,
                    carrier_matched=matched_carrier.name,
                    plan_type_matched=plan_type,
                    message=f"We accept {matched_carrier.name}, but not {plan_type} plans.",
                    confidence=confidence,
                    self_pay_info=await self._get_self_pay_info(practice_id),
                )

            if accepted_plans and plan_type_upper not in accepted_plans:
                return InsuranceCheckResult(
                    status=InsuranceFitStatus.UNCLEAR,
                    carrier_matched=matched_carrier.name,
                    plan_type_matched=plan_type,
                    message=f"We accept {matched_carrier.name}, but we'll need to verify your specific plan.",
                    confidence=confidence * 0.8,
                    self_pay_info=await self._get_self_pay_info(practice_id),
                )

            return InsuranceCheckResult(
                status=InsuranceFitStatus.ACCEPTED,
                carrier_matched=matched_carrier.name,
                plan_type_matched=plan_type,
                message=f"Great! We accept {matched_carrier.name} {plan_type}.",
                confidence=confidence,
                self_pay_info=None,
            )

        return InsuranceCheckResult(
            status=InsuranceFitStatus.ACCEPTED,
            carrier_matched=matched_carrier.name,
            plan_type_matched=None,
            message=f"Great! We accept {matched_carrier.name}.",
            confidence=confidence,
            self_pay_info=None,
        )

    async def get_accepted_carriers(self, practice_id: UUID) -> list[dict]:
        result = await self.db.execute(
            select(InsuranceCarrier)
            .where(InsuranceCarrier.practice_id == practice_id)
            .where(InsuranceCarrier.is_active == True)  # noqa: E712
        )
        carriers = result.scalars().all()
        return [
            {
                "name": carrier.name,
                "aliases": carrier.aliases,
                "accepted_plan_types": carrier.accepted_plan_types,
                "rejected_plan_types": carrier.rejected_plan_types,
            }
            for carrier in carriers
        ]

    async def _get_self_pay_info(self, practice_id: UUID) -> dict:
        result = await self.db.execute(select(Practice).where(Practice.id == practice_id))
        practice = result.scalar_one_or_none()
        if practice and practice.settings:
            return practice.settings.get(
                "self_pay_rates",
                {"new_patient": 175, "follow_up": 95, "annual_physical": 200},
            )
        return {"new_patient": 175, "follow_up": 95}
