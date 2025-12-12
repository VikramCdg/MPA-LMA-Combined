"""
Pydantic schemas live here (request/response DTOs).
"""

from .common import BaseSchema, ContactMixin, PaginatedResponse, TimestampMixin
from .practice import (
    FAQCreate,
    FAQRead,
    FAQUpdate,
    PracticeCreate,
    PracticeRead,
    PracticeUpdate,
)
from .provider import ProviderCreate, ProviderRead, ProviderUpdate
from .patient import PatientCreate, PatientRead, PatientUpdate
from .lead import LeadCreate, LeadRead, LeadUpdate
from .appointment import AppointmentCreate, AppointmentRead, AppointmentUpdate
from .visit_type import VisitTypeCreate, VisitTypeRead, VisitTypeUpdate
from .insurance import (
    InsuranceCarrierCreate,
    InsuranceCarrierRead,
    InsuranceCarrierUpdate,
)
from .availability import (
    AvailabilityOverrideCreate,
    AvailabilityOverrideRead,
    AvailabilityOverrideUpdate,
    AvailabilityTemplateCreate,
    AvailabilityTemplateRead,
    AvailabilityTemplateUpdate,
)
from .communication import (
    CommunicationLogCreate,
    CommunicationLogRead,
    CommunicationLogUpdate,
)
from .task import TaskCreate, TaskRead, TaskUpdate
from .staff import StaffCreate, StaffRead, StaffUpdate
from .session import (
    ConversationSessionCreate,
    ConversationSessionRead,
    ConversationSessionUpdate,
)
from .chat import (
    ChatMessageRequest,
    ChatMessageResponse,
    ChatStartRequest,
    ChatStartResponse,
)

__all__ = [
    "BaseSchema",
    "TimestampMixin",
    "ContactMixin",
    "PaginatedResponse",
    "PracticeCreate",
    "PracticeRead",
    "PracticeUpdate",
    "FAQCreate",
    "FAQRead",
    "FAQUpdate",
    "ProviderCreate",
    "ProviderRead",
    "ProviderUpdate",
    "PatientCreate",
    "PatientRead",
    "PatientUpdate",
    "LeadCreate",
    "LeadRead",
    "LeadUpdate",
    "AppointmentCreate",
    "AppointmentRead",
    "AppointmentUpdate",
    "VisitTypeCreate",
    "VisitTypeRead",
    "VisitTypeUpdate",
    "InsuranceCarrierCreate",
    "InsuranceCarrierRead",
    "InsuranceCarrierUpdate",
    "AvailabilityTemplateCreate",
    "AvailabilityTemplateRead",
    "AvailabilityTemplateUpdate",
    "AvailabilityOverrideCreate",
    "AvailabilityOverrideRead",
    "AvailabilityOverrideUpdate",
    "CommunicationLogCreate",
    "CommunicationLogRead",
    "CommunicationLogUpdate",
    "TaskCreate",
    "TaskRead",
    "TaskUpdate",
    "StaffCreate",
    "StaffRead",
    "StaffUpdate",
    "ConversationSessionCreate",
    "ConversationSessionRead",
    "ConversationSessionUpdate",
    "ChatStartRequest",
    "ChatStartResponse",
    "ChatMessageRequest",
    "ChatMessageResponse",
]
