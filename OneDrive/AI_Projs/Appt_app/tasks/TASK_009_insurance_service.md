# TASK_009: Insurance Fit-Check Service

**Status:** TODO  
**Estimated Time:** 1 hour  
**Dependencies:** TASK_002  
**Output Files:** src/app/services/insurance.py

---

## Context

Create a service that checks if a patient's insurance is accepted by the practice. Uses fuzzy matching against configured carriers.

---

## Prompt

```
Create the insurance fit-check service for 360 Receptionist.

REQUIREMENTS:
1. Fuzzy match carrier names against configured list
2. Check plan type if provided
3. Return clear status for conversation flow
4. Support "unclear" status for manual review

INTERFACE:
```python
from dataclasses import dataclass
from enum import Enum
from uuid import UUID

class InsuranceFitStatus(str, Enum):
    ACCEPTED = "accepted"
    NOT_ACCEPTED = "not_accepted"
    UNCLEAR = "unclear"
    PENDING = "pending"

@dataclass
class InsuranceCheckResult:
    status: InsuranceFitStatus
    carrier_matched: str | None  # Normalized carrier name
    plan_type_matched: str | None
    message: str  # User-friendly message
    confidence: float  # 0.0 to 1.0
    self_pay_info: dict | None  # If not accepted, show self-pay rates

class InsuranceService:
    def __init__(self, db_session):
        self.db = db_session
    
    async def check_fit(
        self,
        practice_id: UUID,
        carrier_name: str,
        plan_type: str | None = None
    ) -> InsuranceCheckResult:
        """
        Check if insurance is accepted by practice.
        Uses fuzzy matching for carrier name.
        """
        pass
    
    async def get_accepted_carriers(
        self,
        practice_id: UUID
    ) -> list[dict]:
        """Get list of accepted carriers for display"""
        pass
```

FUZZY MATCHING LOGIC:
```python
from difflib import SequenceMatcher

def fuzzy_match_carrier(
    input_name: str,
    carriers: list[InsuranceCarrier]
) -> tuple[InsuranceCarrier | None, float]:
    """
    Find best matching carrier using fuzzy string matching.
    Returns (matched_carrier, confidence_score)
    """
    input_lower = input_name.lower().strip()
    best_match = None
    best_score = 0.0
    
    for carrier in carriers:
        # Check exact match on name
        if input_lower == carrier.name.lower():
            return carrier, 1.0
        
        # Check aliases
        aliases = carrier.aliases or []
        for alias in aliases:
            if input_lower == alias.lower():
                return carrier, 1.0
            
            # Partial match
            score = SequenceMatcher(None, input_lower, alias.lower()).ratio()
            if score > best_score:
                best_score = score
                best_match = carrier
        
        # Check name partial match
        score = SequenceMatcher(None, input_lower, carrier.name.lower()).ratio()
        if score > best_score:
            best_score = score
            best_match = carrier
    
    return best_match, best_score
```

CHECK FIT IMPLEMENTATION:
```python
async def check_fit(
    self,
    practice_id: UUID,
    carrier_name: str,
    plan_type: str | None = None
) -> InsuranceCheckResult:
    
    # Load carriers for practice
    result = await self.db.execute(
        select(InsuranceCarrier)
        .where(InsuranceCarrier.practice_id == practice_id)
        .where(InsuranceCarrier.is_active == True)
    )
    carriers = result.scalars().all()
    
    if not carriers:
        return InsuranceCheckResult(
            status=InsuranceFitStatus.UNCLEAR,
            carrier_matched=None,
            plan_type_matched=None,
            message="We couldn't verify your insurance. Our team will confirm coverage.",
            confidence=0.0,
            self_pay_info=await self._get_self_pay_info(practice_id)
        )
    
    # Find matching carrier
    matched_carrier, confidence = fuzzy_match_carrier(carrier_name, carriers)
    
    # No match found
    if not matched_carrier or confidence < 0.5:
        return InsuranceCheckResult(
            status=InsuranceFitStatus.UNCLEAR,
            carrier_matched=None,
            plan_type_matched=None,
            message="We're not sure if we accept that insurance. Our team will verify.",
            confidence=confidence,
            self_pay_info=await self._get_self_pay_info(practice_id)
        )
    
    # Match found but carrier not accepted
    if not matched_carrier.is_accepted:
        return InsuranceCheckResult(
            status=InsuranceFitStatus.NOT_ACCEPTED,
            carrier_matched=matched_carrier.name,
            plan_type_matched=None,
            message=f"Unfortunately, we don't accept {matched_carrier.name}.",
            confidence=confidence,
            self_pay_info=await self._get_self_pay_info(practice_id)
        )
    
    # Carrier accepted, check plan type if provided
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
                self_pay_info=await self._get_self_pay_info(practice_id)
            )
        
        if accepted_plans and plan_type_upper not in accepted_plans:
            return InsuranceCheckResult(
                status=InsuranceFitStatus.UNCLEAR,
                carrier_matched=matched_carrier.name,
                plan_type_matched=plan_type,
                message=f"We accept {matched_carrier.name}, but we'll need to verify your specific plan.",
                confidence=confidence * 0.8,
                self_pay_info=await self._get_self_pay_info(practice_id)
            )
        
        # Plan type is in accepted list
        return InsuranceCheckResult(
            status=InsuranceFitStatus.ACCEPTED,
            carrier_matched=matched_carrier.name,
            plan_type_matched=plan_type,
            message=f"Great! We accept {matched_carrier.name} {plan_type}.",
            confidence=confidence,
            self_pay_info=None
        )
    
    # Carrier accepted, no plan type provided
    return InsuranceCheckResult(
        status=InsuranceFitStatus.ACCEPTED,
        carrier_matched=matched_carrier.name,
        plan_type_matched=None,
        message=f"Great! We accept {matched_carrier.name}.",
        confidence=confidence,
        self_pay_info=None
    )

async def _get_self_pay_info(self, practice_id: UUID) -> dict:
    """Get self-pay rates for practice"""
    result = await self.db.execute(
        select(Practice).where(Practice.id == practice_id)
    )
    practice = result.scalar_one_or_none()
    
    if practice and practice.settings:
        return practice.settings.get("self_pay_rates", {
            "new_patient": 175,
            "follow_up": 95,
            "annual_physical": 200
        })
    
    return {"new_patient": 175, "follow_up": 95}
```

TEST CASES:
```python
# Test inputs and expected results:

# Exact match
"Blue Cross Blue Shield" → ACCEPTED, confidence=1.0

# Alias match
"bcbs" → ACCEPTED (matches Blue Cross Blue Shield)
"anthem" → ACCEPTED (matches Blue Cross Blue Shield)

# Fuzzy match
"Blue Cross" → ACCEPTED, confidence~0.8
"Aetma" (typo) → ACCEPTED (matches Aetna), confidence~0.9

# Not accepted
"TriCare" → NOT_ACCEPTED (if not in list)

# Unclear
"Some Random Insurance" → UNCLEAR, confidence<0.5
"United" → might match United Healthcare, confidence varies

# Plan type check
"Aetna", "PPO" → ACCEPTED
"Aetna", "Medicaid HMO" → NOT_ACCEPTED (if in rejected list)
```

Create complete service with tests.
```

---

## Verification Checklist

- [ ] Exact carrier name matches correctly
- [ ] Alias matching works
- [ ] Fuzzy matching handles typos
- [ ] Plan type validation works
- [ ] Self-pay info returned when not accepted
- [ ] Confidence scores make sense
- [ ] User-friendly messages for all cases

---

## Test

```python
import asyncio
from app.services.insurance import InsuranceService
from app.database import async_session

async def test():
    async with async_session() as db:
        service = InsuranceService(db)
        
        test_cases = [
            ("Blue Cross Blue Shield", "PPO"),
            ("bcbs", None),
            ("Aetna", "HMO"),
            ("Aetma", "PPO"),  # Typo
            ("TriCare", None),
            ("Random Insurance", None),
        ]
        
        for carrier, plan in test_cases:
            result = await service.check_fit(PRACTICE_ID, carrier, plan)
            print(f"{carrier} ({plan}): {result.status} - {result.message}")

asyncio.run(test())
```

---

## Next Task

After completion, proceed to: **TASK_010: Chat UI**
