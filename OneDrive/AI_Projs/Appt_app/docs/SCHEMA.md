# 360 Receptionist - Comprehensive Data Schema

## Version 1.0 | Healthcare + General Business

---

## Design Principles

1. **EHR-Ready:** Fields accommodate data from major EHR systems (Epic, Athena, eCW, DrChrono)
2. **Voice + Chat + Manual:** All channels write to same tables
3. **Healthcare + General:** `business_mode` toggles field requirements
4. **Extension Points:** JSONB `metadata` fields for unforeseen needs
5. **Audit-Ready:** `created_at`, `updated_at`, `created_by` on all tables
6. **Soft Deletes:** `is_deleted` flag, no hard deletes

---

## 1. Practice / Business Configuration

```sql
CREATE TABLE practice (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    -- Basic Info
    name VARCHAR(255) NOT NULL,
    business_mode VARCHAR(20) NOT NULL DEFAULT 'healthcare', -- 'healthcare' | 'lead_capture' | 'hybrid'
    domain_type VARCHAR(50) NOT NULL DEFAULT 'medical_practice', -- 'medical_practice' | 'dental' | 'home_services' | 'professional_services' | etc.

    -- Contact
    phone VARCHAR(20),
    fax VARCHAR(20),
    email VARCHAR(255),
    website VARCHAR(255),

    -- Address
    address_line1 VARCHAR(255),
    address_line2 VARCHAR(100),
    city VARCHAR(100),
    state VARCHAR(50),
    zip VARCHAR(20),
    country VARCHAR(50) DEFAULT 'USA',
    timezone VARCHAR(50) DEFAULT 'America/New_York',

    -- Healthcare Identifiers
    npi VARCHAR(10),                    -- National Provider Identifier (practice-level)
    tax_id VARCHAR(20),                 -- EIN
    taxonomy_code VARCHAR(20),          -- Healthcare taxonomy

    -- Operating Hours (JSONB for flexibility)
    hours JSONB DEFAULT '{
        "monday": {"open": "08:00", "close": "17:00", "is_open": true},
        "tuesday": {"open": "08:00", "close": "17:00", "is_open": true},
        "wednesday": {"open": "08:00", "close": "17:00", "is_open": true},
        "thursday": {"open": "08:00", "close": "17:00", "is_open": true},
        "friday": {"open": "08:00", "close": "17:00", "is_open": true},
        "saturday": {"open": "09:00", "close": "12:00", "is_open": false},
        "sunday": {"is_open": false}
    }',

    -- Branding
    logo_url VARCHAR(500),
    primary_color VARCHAR(7) DEFAULT '#2563EB',

    -- Settings
    settings JSONB DEFAULT '{
        "otp_enabled": true,
        "demo_mode": false,
        "default_appointment_duration": 30,
        "booking_lead_time_hours": 2,
        "cancellation_window_hours": 24,
        "allow_same_day_booking": true,
        "require_insurance_for_new": true,
        "languages": ["en"],
        "sms_enabled": true,
        "email_enabled": true
    }',

    -- Extension
    metadata JSONB DEFAULT '{}',

    -- Audit
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);
```

---

## 2. Provider (Doctor / Staff)

```sql
CREATE TABLE provider (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    practice_id UUID NOT NULL REFERENCES practice(id),

    -- Basic Info
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    middle_name VARCHAR(100),
    display_name VARCHAR(255),          -- "Dr. Sarah Johnson"
    credentials VARCHAR(50),            -- "MD", "DO", "NP", "PA"
    title VARCHAR(100),                 -- "Family Medicine Physician"

    -- Contact (direct)
    email VARCHAR(255),
    phone VARCHAR(20),

    -- Healthcare Identifiers
    npi VARCHAR(10),                    -- Individual NPI
    dea_number VARCHAR(20),             -- DEA registration
    state_license VARCHAR(50),
    license_state VARCHAR(2),
    taxonomy_code VARCHAR(20),

    -- Specialties (JSONB array)
    specialties JSONB DEFAULT '[]',     -- ["Family Medicine", "Pediatrics"]

    -- Scheduling Defaults
    default_slot_duration INT DEFAULT 30,
    max_patients_per_day INT,
    accepts_new_patients BOOLEAN DEFAULT true,

    -- Visit Types This Provider Handles
    visit_types JSONB DEFAULT '[]',     -- ["new_patient", "follow_up", "sick_visit"]

    -- Photo
    photo_url VARCHAR(500),

    -- Extension
    metadata JSONB DEFAULT '{}',

    -- EHR Mapping
    ehr_provider_id VARCHAR(100),       -- ID in external EHR system
    ehr_system VARCHAR(50),             -- "epic", "athena", "ecw", etc.

    -- Audit
    is_active BOOLEAN DEFAULT true,
    is_deleted BOOLEAN DEFAULT false,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_provider_practice ON provider(practice_id);
CREATE INDEX idx_provider_npi ON provider(npi);
```

---

## 3. Patient

```sql
CREATE TABLE patient (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    practice_id UUID NOT NULL REFERENCES practice(id),

    -- Basic Demographics
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    middle_name VARCHAR(100),
    preferred_name VARCHAR(100),        -- "Goes by Mike"
    date_of_birth DATE NOT NULL,
    gender VARCHAR(20),                 -- "male", "female", "other", "prefer_not_to_say"
    sex_assigned_at_birth VARCHAR(20),  -- Clinical field
    pronouns VARCHAR(50),

    -- Contact - Primary
    phone_mobile VARCHAR(20),
    phone_home VARCHAR(20),
    phone_work VARCHAR(20),
    phone_preferred VARCHAR(10) DEFAULT 'mobile', -- "mobile", "home", "work"
    email VARCHAR(255),
    contact_preference VARCHAR(20) DEFAULT 'phone', -- "phone", "email", "sms", "portal"

    -- Address
    address_line1 VARCHAR(255),
    address_line2 VARCHAR(100),
    city VARCHAR(100),
    state VARCHAR(50),
    zip VARCHAR(20),
    country VARCHAR(50) DEFAULT 'USA',

    -- Emergency Contact
    emergency_contact_name VARCHAR(255),
    emergency_contact_relationship VARCHAR(50),
    emergency_contact_phone VARCHAR(20),

    -- Responsible Party (if different from patient - e.g., parent, guardian)
    responsible_party_name VARCHAR(255),
    responsible_party_relationship VARCHAR(50),
    responsible_party_phone VARCHAR(20),
    responsible_party_email VARCHAR(255),

    no_show_count: INT DEFAULT 0
    cancel_count: INT DEFAULT 0
    is_verified: BOOLEAN DEFAULT false  -- Staff verified identity/insurance
    verified_at: TIMESTAMPTZ
    verified_by: UUID FK → staff(id)


    -- Insurance - Primary
    insurance_carrier_id UUID REFERENCES insurance_carrier(id),
    insurance_carrier_name VARCHAR(255),
    insurance_plan_type VARCHAR(50),    -- "PPO", "HMO", "Medicare", etc.
    insurance_member_id VARCHAR(100),
    insurance_group_number VARCHAR(100),
    insurance_subscriber_name VARCHAR(255),
    insurance_subscriber_dob DATE,
    insurance_subscriber_relationship VARCHAR(50), -- "self", "spouse", "child"
    insurance_effective_date DATE,
    insurance_termination_date DATE,

    -- Insurance - Secondary (JSONB for flexibility)
    insurance_secondary JSONB DEFAULT NULL,

    -- Insurance Verification Cache
    insurance_last_verified TIMESTAMPTZ,
    insurance_verification_status VARCHAR(50), -- "verified", "pending", "failed", "expired"
    insurance_copay_amount DECIMAL(10,2),
    insurance_deductible_remaining DECIMAL(10,2),

    -- Clinical Summary (pulled from EHR or captured)
    primary_care_provider_id UUID REFERENCES provider(id),
    allergies JSONB DEFAULT '[]',       -- ["Penicillin", "Sulfa"]
    medications JSONB DEFAULT '[]',     -- [{name, dosage, frequency}]
    conditions JSONB DEFAULT '[]',      -- ["Hypertension", "Type 2 Diabetes"]
    pharmacy_name VARCHAR(255),
    pharmacy_phone VARCHAR(20),
    pharmacy_address VARCHAR(500),


    -- Preferences
    preferred_language VARCHAR(10) DEFAULT 'en',
    needs_interpreter BOOLEAN DEFAULT false,
    preferred_provider_id UUID REFERENCES provider(id),

    -- Communication Consents
    consent_sms BOOLEAN DEFAULT false,
    consent_email BOOLEAN DEFAULT false,
    consent_voice BOOLEAN DEFAULT false,
    consent_date TIMESTAMPTZ,

    -- Portal Access
    portal_registered BOOLEAN DEFAULT false,
    portal_username VARCHAR(255),
    portal_last_login TIMESTAMPTZ,

    -- Source & Conversion
    lead_id UUID REFERENCES lead(id),   -- If converted from lead
    source VARCHAR(50),                 -- "chat", "voice", "manual", "import", "referral"
    source_detail VARCHAR(255),         -- Campaign name, referrer, etc.

    -- EHR Mapping
    ehr_patient_id VARCHAR(100),        -- MRN or Patient ID in EHR
    ehr_system VARCHAR(50),
    ehr_last_sync TIMESTAMPTZ,

    -- Extension
    metadata JSONB DEFAULT '{}',

    -- Status
    patient_status VARCHAR(50) DEFAULT 'active', -- "active", "inactive", "deceased", "transferred"

    -- Audit
    is_deleted BOOLEAN DEFAULT false,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    created_by UUID,                    -- Staff who created
    updated_by UUID
);

CREATE INDEX idx_patient_practice ON patient(practice_id);
CREATE INDEX idx_patient_dob ON patient(date_of_birth);
CREATE INDEX idx_patient_phone ON patient(phone_mobile);
CREATE INDEX idx_patient_email ON patient(email);
CREATE INDEX idx_patient_ehr_id ON patient(ehr_patient_id);
CREATE INDEX idx_patient_name ON patient(last_name, first_name);
```

---

## 4. Lead

```sql
CREATE TABLE lead (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    practice_id UUID NOT NULL REFERENCES practice(id),

    -- Session & Source
    session_id VARCHAR(100),            -- Conversation session ID
    source VARCHAR(50) NOT NULL,        -- "chat", "voice", "web_form", "manual", "import", "referral"
    source_detail VARCHAR(255),         -- Widget ID, campaign, referrer URL
    channel VARCHAR(20),                -- "phone", "web", "sms"

    -- Contact Info (captured during conversation)
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    full_name VARCHAR(255),             -- If not parsed
    phone VARCHAR(20),
    email VARCHAR(255),



    -- For Healthcare
    date_of_birth DATE,
    insurance_carrier VARCHAR(255),
    insurance_plan_type VARCHAR(50),
    insurance_fit_status VARCHAR(50),   -- "accepted", "not_accepted", "unclear", "pending"

    -- Request Details
    patient_type VARCHAR(20),           -- "new", "existing", "unknown"
    request_type VARCHAR(50),           -- "appointment", "refill", "billing", "results", "other"
    visit_type_requested VARCHAR(100),
    reason_for_visit TEXT,              -- Chief complaint / reason
    urgency VARCHAR(20) DEFAULT 'routine', -- "emergency", "urgent", "routine"
    preferred_date DATE,
    preferred_time_of_day VARCHAR(20),  -- "morning", "afternoon", "evening", "any"
    preferred_provider_id UUID REFERENCES provider(id),

    -- For General Business (Lead Capture Mode)
    company_name VARCHAR(255),
    job_title VARCHAR(255),
    job_description TEXT,               -- For home services: "AC not cooling"
    budget_range VARCHAR(100),
    decision_timeframe VARCHAR(100),

    -- Qualification
    qualification_status VARCHAR(50) DEFAULT 'new',
        -- "new", "contacted", "follow_up", "qualified", "not_qualified", "converted", "lost"
    qualification_score INT,            -- 0-100
    qualification_checklist JSONB DEFAULT '{}', -- BANT or custom criteria
    disqualification_reason VARCHAR(255),

    -- Pipeline Stage
    pipeline_stage VARCHAR(50) DEFAULT 'new',
        -- "new", "contact_attempted", "follow_up_needed", "qualified", "sent_to_crm", "converted", "discarded"

    -- Next Action
    next_action VARCHAR(255),           -- "Call back", "Send info", "Schedule appointment"
    next_action_due TIMESTAMPTZ,
    assigned_to UUID,                   -- Staff member assigned


    contact_attempt_count: INT DEFAULT 0
    last_contact_attempt_at: TIMESTAMPTZ
    duplicate_of_id: UUID FK → lead(id)  -- If flagged as duplicate



    -- Conversation
    conversation_transcript JSONB DEFAULT '[]',  -- [{role, content, timestamp}]
    conversation_summary TEXT,

    -- Safety & Triage (Healthcare)
    emergency_screen_triggered BOOLEAN DEFAULT false,
    emergency_screen_result VARCHAR(50), -- "passed", "redirected_911", "redirected_er"

    -- Verification
    otp_verified BOOLEAN DEFAULT false,
    identity_verified BOOLEAN DEFAULT false,

    -- Handoff
    handoff_requested BOOLEAN DEFAULT false,
    handoff_queue VARCHAR(50),          -- "front_desk", "billing", "clinical", "provider"
    handoff_reason TEXT,
    handoff_completed BOOLEAN DEFAULT false,
    handoff_completed_at TIMESTAMPTZ,
    handoff_completed_by UUID,

    -- Conversion
    converted_to_patient_id UUID REFERENCES patient(id),
    converted_to_appointment_id UUID,   -- Forward reference, updated after appointment creation
    converted_at TIMESTAMPTZ,

    -- CRM Export
    exported_to_crm BOOLEAN DEFAULT false,
    crm_system VARCHAR(50),             -- "salesforce", "hubspot", "gohighlevel", etc.
    crm_record_id VARCHAR(100),
    exported_at TIMESTAMPTZ,

    -- De-duplication
    duplicate_of_lead_id UUID REFERENCES lead(id),
    is_duplicate BOOLEAN DEFAULT false,

    -- Extension
    metadata JSONB DEFAULT '{}',

    -- Audit
    is_deleted BOOLEAN DEFAULT false,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    created_by UUID,
    updated_by UUID
);

CREATE INDEX idx_lead_practice ON lead(practice_id);
CREATE INDEX idx_lead_phone ON lead(phone);
CREATE INDEX idx_lead_email ON lead(email);
CREATE INDEX idx_lead_status ON lead(qualification_status);
CREATE INDEX idx_lead_pipeline ON lead(pipeline_stage);
CREATE INDEX idx_lead_source ON lead(source);
CREATE INDEX idx_lead_created ON lead(created_at);
CREATE INDEX idx_lead_next_action ON lead(next_action_due) WHERE next_action_due IS NOT NULL;
```

---

## 5. Appointment

```sql
CREATE TABLE appointment (
   id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
   practice_id UUID NOT NULL REFERENCES practice(id),
   patient_id UUID NOT NULL REFERENCES patient(id),
   provider_id UUID NOT NULL REFERENCES provider(id),
   lead_id UUID REFERENCES lead(id),   -- Source lead if applicable

   -- Scheduling
   scheduled_datetime TIMESTAMPTZ NOT NULL,
   duration_minutes INT NOT NULL DEFAULT 30,
   end_datetime TIMESTAMPTZ GENERATED ALWAYS AS (scheduled_datetime + (duration_minutes || ' minutes')::INTERVAL) STORED,

   -- Location
   location_type VARCHAR(20) DEFAULT 'in_person', -- "in_person", "telehealth", "phone"
   location_name VARCHAR(255),         -- "Main Office", "Satellite Clinic"
   location_address VARCHAR(500),
   telehealth_link VARCHAR(500),

   -- Visit Details
   visit_type VARCHAR(100) NOT NULL,   -- "new_patient_physical", "follow_up", "sick_visit", etc.
   visit_type_id UUID REFERENCES visit_type(id),
   reason_for_visit TEXT,              -- Chief complaint

   -- Status Tracking
   status VARCHAR(50) DEFAULT 'pending_approval',
       -- "pending_approval", "scheduled", "confirmed", "reminder_sent", "checked_in", "in_progress", "completed", "no_show", "cancelled", "rescheduled"

   confirmation_status VARCHAR(50),    -- "pending", "confirmed", "declined"
   confirmed_at TIMESTAMPTZ,
   confirmed_via VARCHAR(20),          -- "sms", "email", "phone", "portal"

   -- Approval (for new patients)
   requires_approval BOOLEAN DEFAULT false,
   approved_by UUID,                   -- FK to staff(id)
   approved_at TIMESTAMPTZ,
   approval_notes TEXT,
   original_appointment_id: UUID FK → appointment(id)  -- If rescheduled


   -- Check-in
   checked_in_at TIMESTAMPTZ,
   checked_in_by VARCHAR(50),          -- "self", "staff", "kiosk"

   -- Completion
   completed_at TIMESTAMPTZ,

   -- Cancellation / Reschedule
   cancelled_at TIMESTAMPTZ,
   cancellation_reason VARCHAR(255),
   cancelled_by VARCHAR(50),           -- "patient", "staff", "provider", "system"
   rescheduled_from_id UUID REFERENCES appointment(id),
   rescheduled_to_id UUID REFERENCES appointment(id),
   original_appointment_id UUID REFERENCES appointment(id),  -- If this is a rescheduled appointment

   -- No Show
   marked_no_show_at TIMESTAMPTZ,
   no_show_follow_up_status VARCHAR(50),

   -- Reminders
   reminder_24hr_sent BOOLEAN DEFAULT false,
   reminder_24hr_sent_at TIMESTAMPTZ,
   reminder_2hr_sent BOOLEAN DEFAULT false,
   reminder_2hr_sent_at TIMESTAMPTZ,

   -- Pre-Visit
   pre_visit_forms_sent BOOLEAN DEFAULT false,
   pre_visit_forms_completed BOOLEAN DEFAULT false,
   pre_visit_instructions TEXT,

   -- Insurance at Time of Booking
   insurance_carrier VARCHAR(255),
   insurance_plan_type VARCHAR(50),
   insurance_verified BOOLEAN DEFAULT false,
   insurance_copay DECIMAL(10,2),
   insurance_authorization_number VARCHAR(100),

   -- Payment
   payment_collected BOOLEAN DEFAULT false,
   payment_amount DECIMAL(10,2),
   payment_method VARCHAR(50),
   payment_transaction_id VARCHAR(100),

   -- Clinical Prep (optional, from EHR)
   vitals_at_check_in JSONB,           -- {bp, pulse, temp, weight, height}
   clinical_notes TEXT,

   -- Source
   source VARCHAR(50),                 -- "chat", "voice", "manual", "online_portal", "phone"
   source_detail VARCHAR(255),

   -- Recurring
   is_recurring BOOLEAN DEFAULT false,
   recurrence_rule VARCHAR(255),       -- RRULE format
   recurrence_parent_id UUID REFERENCES appointment(id),

   -- EHR Mapping
   ehr_appointment_id VARCHAR(100),
   ehr_system VARCHAR(50),
   ehr_last_sync TIMESTAMPTZ,

   -- Extension
   metadata JSONB DEFAULT '{}',

   -- Audit
   is_deleted BOOLEAN DEFAULT false,
   created_at TIMESTAMPTZ DEFAULT NOW(),
   updated_at TIMESTAMPTZ DEFAULT NOW(),
   created_by UUID,
   updated_by UUID
);

CREATE INDEX idx_appt_practice ON appointment(practice_id);
CREATE INDEX idx_appt_patient ON appointment(patient_id);
CREATE INDEX idx_appt_provider ON appointment(provider_id);
CREATE INDEX idx_appt_datetime ON appointment(scheduled_datetime);
CREATE INDEX idx_appt_status ON appointment(status);
CREATE INDEX idx_appt_date ON appointment(DATE(scheduled_datetime));
CREATE INDEX idx_appt_pending_approval ON appointment(practice_id) WHERE status = 'pending_approval';
CREATE UNIQUE INDEX idx_appt_no_double_book ON appointment(provider_id, scheduled_datetime)
   WHERE status NOT IN ('cancelled', 'rescheduled');
```

---

## 6. Visit Type Configuration

```sql
CREATE TABLE visit_type (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    practice_id UUID NOT NULL REFERENCES practice(id),

    name VARCHAR(100) NOT NULL,         -- "New Patient Physical"
    code VARCHAR(50),                   -- Internal code
    description TEXT,

    duration_minutes INT NOT NULL DEFAULT 30,

    -- Eligibility
    available_for_new_patients BOOLEAN DEFAULT true,
    available_for_existing_patients BOOLEAN DEFAULT true,
    available_telehealth BOOLEAN DEFAULT false,

    -- Scheduling Rules
    requires_referral BOOLEAN DEFAULT false,
    requires_authorization BOOLEAN DEFAULT false,
    same_day_allowed BOOLEAN DEFAULT true,
    advance_booking_days_max INT DEFAULT 90,

    -- Instructions
    patient_instructions TEXT,          -- "Please fast for 12 hours"
    pre_visit_forms JSONB DEFAULT '[]', -- Form IDs to send

    -- Billing (reference only)
    default_cpt_codes JSONB DEFAULT '[]',

    -- Display
    display_order INT DEFAULT 0,
    color VARCHAR(7),                   -- For calendar display

    -- Extension
    metadata JSONB DEFAULT '{}',

    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_visit_type_practice ON visit_type(practice_id);
```

---

## 7. Insurance Carrier Configuration

```sql
CREATE TABLE insurance_carrier (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    practice_id UUID NOT NULL REFERENCES practice(id),

    name VARCHAR(255) NOT NULL,         -- "Blue Cross Blue Shield"
    aliases JSONB DEFAULT '[]',         -- ["bcbs", "blue cross", "anthem"]

    -- Acceptance
    is_accepted BOOLEAN DEFAULT true,
    accepted_plan_types JSONB DEFAULT '[]',   -- ["PPO", "HMO"]
    rejected_plan_types JSONB DEFAULT '[]',

    -- Payer Info (for eligibility checks)
    payer_id VARCHAR(50),               -- Clearinghouse payer ID

    -- Notes
    notes TEXT,                         -- "Requires auth for specialist visits"

    -- Extension
    metadata JSONB DEFAULT '{}',

    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_insurance_practice ON insurance_carrier(practice_id);
```

---

## 8. Slot / Availability

```sql
-- Recurring availability template
CREATE TABLE availability_template (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    practice_id UUID NOT NULL REFERENCES practice(id),
    provider_id UUID NOT NULL REFERENCES provider(id),

    day_of_week INT NOT NULL,           -- 0=Sunday, 6=Saturday
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,

    location_type VARCHAR(20) DEFAULT 'in_person',
    location_name VARCHAR(255),

    -- Restrictions
    visit_types_allowed JSONB DEFAULT '[]', -- Empty = all types
    new_patients_allowed BOOLEAN DEFAULT true,

    effective_from DATE,
    effective_to DATE,

    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Specific date overrides (blocks, additions, holidays)
CREATE TABLE availability_override (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    practice_id UUID NOT NULL REFERENCES practice(id),
    provider_id UUID REFERENCES provider(id), -- NULL = practice-wide

    override_date DATE NOT NULL,

    override_type VARCHAR(20) NOT NULL, -- "block", "add", "modify"

    -- For blocks
    is_full_day_block BOOLEAN DEFAULT false,
    block_start_time TIME,
    block_end_time TIME,
    block_reason VARCHAR(255),          -- "Holiday", "PTO", "Conference"

    -- For additions
    add_start_time TIME,
    add_end_time TIME,

    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_avail_template_provider ON availability_template(provider_id);
CREATE INDEX idx_avail_override_date ON availability_override(override_date);
```

---

## 9. Communication Log

```sql
CREATE TABLE communication_log (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    practice_id UUID NOT NULL REFERENCES practice(id),

    -- Links
    patient_id UUID REFERENCES patient(id),
    lead_id UUID REFERENCES lead(id),
    appointment_id UUID REFERENCES appointment(id),

    -- Communication Details
    direction VARCHAR(10) NOT NULL,     -- "inbound", "outbound"
    channel VARCHAR(20) NOT NULL,       -- "voice", "sms", "email", "chat", "portal", "fax"

    -- Contact Info
    from_address VARCHAR(255),          -- Phone, email, etc.
    to_address VARCHAR(255),

    -- Content
    subject VARCHAR(500),
    content TEXT,
    content_type VARCHAR(50),           -- "text", "html", "voice_transcript"

    -- Voice Specific
    call_duration_seconds INT,
    call_recording_url VARCHAR(500),
    call_transcript TEXT,
    voicemail BOOLEAN DEFAULT false,

    -- Status
    status VARCHAR(50),                 -- "sent", "delivered", "failed", "read", "replied"
    status_detail VARCHAR(255),

    -- Automation
    template_id VARCHAR(100),           -- If sent from template
    automation_trigger VARCHAR(100),    -- "appointment_reminder", "follow_up", etc.

    -- External IDs
    external_message_id VARCHAR(255),   -- Twilio SID, etc.

    -- Extension
    metadata JSONB DEFAULT '{}',

    created_at TIMESTAMPTZ DEFAULT NOW(),
    created_by UUID
);

CREATE INDEX idx_comm_patient ON communication_log(patient_id);
CREATE INDEX idx_comm_lead ON communication_log(lead_id);
CREATE INDEX idx_comm_appointment ON communication_log(appointment_id);
CREATE INDEX idx_comm_created ON communication_log(created_at);
```

---

## 10. Activity / Task (for Lead Management)

```sql
CREATE TABLE task (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    practice_id UUID NOT NULL REFERENCES practice(id),

    -- Links
    lead_id UUID REFERENCES lead(id),
    patient_id UUID REFERENCES patient(id),
    appointment_id UUID REFERENCES appointment(id),

    -- Task Details
    task_type VARCHAR(50) NOT NULL,     -- "call", "email", "follow_up", "review", "other"
    title VARCHAR(255) NOT NULL,
    description TEXT,

    -- Assignment
    assigned_to UUID,                   -- Staff user ID

    -- Scheduling
    due_date DATE,
    due_time TIME,
    due_datetime TIMESTAMPTZ,

    -- Status
    status VARCHAR(50) DEFAULT 'pending', -- "pending", "in_progress", "completed", "cancelled"
    completed_at TIMESTAMPTZ,
    completed_by UUID,

    -- Priority
    priority VARCHAR(20) DEFAULT 'normal', -- "low", "normal", "high", "urgent"

    -- Automation
    auto_generated BOOLEAN DEFAULT false,
    trigger_event VARCHAR(100),         -- "lead_created", "no_answer", etc.

    -- Extension
    metadata JSONB DEFAULT '{}',

    is_deleted BOOLEAN DEFAULT false,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    created_by UUID
);

CREATE INDEX idx_task_assigned ON task(assigned_to);
CREATE INDEX idx_task_due ON task(due_datetime) WHERE status = 'pending';
CREATE INDEX idx_task_lead ON task(lead_id);
```

---

## 11. Staff / User (for Dashboard Access)

```sql
CREATE TABLE staff (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    practice_id UUID NOT NULL REFERENCES practice(id),

    -- Basic Info
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    phone VARCHAR(20),

    -- Auth (basic for v1, expand later)
    password_hash VARCHAR(255),

    -- Role (simple for v1)
    role VARCHAR(50) DEFAULT 'receptionist', -- "admin", "receptionist", "billing", "provider"

    -- Permissions (JSONB for flexibility, expand later)
    permissions JSONB DEFAULT '{}',

    -- Status
    is_active BOOLEAN DEFAULT true,
    last_login TIMESTAMPTZ,

    -- Extension
    metadata JSONB DEFAULT '{}',

    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_staff_practice ON staff(practice_id);
CREATE UNIQUE INDEX idx_staff_email ON staff(email);
```

---

## 12. FAQ / Knowledge Base

```sql
CREATE TABLE faq (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    practice_id UUID NOT NULL REFERENCES practice(id),

    question VARCHAR(500) NOT NULL,
    answer TEXT NOT NULL,

    -- Matching
    keywords JSONB DEFAULT '[]',        -- For search/matching
    category VARCHAR(100),              -- "hours", "insurance", "services", etc.

    -- Display
    display_order INT DEFAULT 0,

    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_faq_practice ON faq(practice_id);
```

---

## 13. Conversation Session

```sql
CREATE TABLE conversation_session (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    practice_id UUID NOT NULL REFERENCES practice(id),

    -- Session Info
    session_token VARCHAR(255) UNIQUE,
    channel VARCHAR(20) NOT NULL,       -- "chat", "voice"

    -- State Machine
    current_state VARCHAR(100),
    state_history JSONB DEFAULT '[]',
    collected_data JSONB DEFAULT '{}',

    -- Contact (once captured)
    contact_phone VARCHAR(20),
    contact_email VARCHAR(255),

    -- Verification
    otp_code VARCHAR(10),
    otp_sent_at TIMESTAMPTZ,
    otp_attempts INT DEFAULT 0,
    otp_verified BOOLEAN DEFAULT false,

    -- Outcome
    outcome VARCHAR(50),                -- "completed", "abandoned", "handoff", "error"
    lead_id UUID REFERENCES lead(id),
    appointment_id UUID REFERENCES appointment(id),

    -- Timing
    started_at TIMESTAMPTZ DEFAULT NOW(),
    last_activity_at TIMESTAMPTZ DEFAULT NOW(),
    ended_at TIMESTAMPTZ,

    -- Extension
    metadata JSONB DEFAULT '{}',

    -- Voice-specific
    call_sid VARCHAR(100),              -- Twilio/Vapi call ID
    caller_number VARCHAR(20),

    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_session_token ON conversation_session(session_token);
CREATE INDEX idx_session_practice ON conversation_session(practice_id);
CREATE INDEX idx_session_outcome ON conversation_session(outcome);
```

---

## 14. Calendar Integration

```sql
CREATE TABLE calendar_integration (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    practice_id UUID NOT NULL REFERENCES practice(id),
    provider_id UUID REFERENCES provider(id),

    -- Integration Type
    calendar_type VARCHAR(50) NOT NULL, -- "google", "outlook", "apple", "caldav"

    -- Auth (encrypted in practice)
    access_token TEXT,
    refresh_token TEXT,
    token_expires_at TIMESTAMPTZ,

    -- Calendar Reference
    calendar_id VARCHAR(255),           -- External calendar ID
    calendar_name VARCHAR(255),

    -- Sync Settings
    sync_enabled BOOLEAN DEFAULT true,
    sync_direction VARCHAR(20) DEFAULT 'bidirectional', -- "to_calendar", "from_calendar", "bidirectional"
    last_sync_at TIMESTAMPTZ,
    sync_status VARCHAR(50),

    -- Extension
    metadata JSONB DEFAULT '{}',

    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);
```

---

## 15. Audit Log (Provision for Future)

```sql
CREATE TABLE audit_log (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    practice_id UUID NOT NULL REFERENCES practice(id),

    -- Who
    user_id UUID,
    user_type VARCHAR(20),              -- "staff", "patient", "system"
    ip_address INET,

    -- What
    action VARCHAR(50) NOT NULL,        -- "create", "update", "delete", "view", "export"
    entity_type VARCHAR(50) NOT NULL,   -- "patient", "appointment", "lead", etc.
    entity_id UUID,

    -- Changes
    old_values JSONB,
    new_values JSONB,

    -- Context
    description TEXT,

    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_audit_practice ON audit_log(practice_id);
CREATE INDEX idx_audit_entity ON audit_log(entity_type, entity_id);
CREATE INDEX idx_audit_created ON audit_log(created_at);
```

---

## Schema Summary

| Table                 | Purpose                 | Key Fields                              |
| --------------------- | ----------------------- | --------------------------------------- |
| practice              | Business configuration  | business_mode, settings                 |
| provider              | Doctors/staff           | NPI, specialties, EHR mapping           |
| patient               | Patient records         | Demographics, insurance, EHR mapping    |
| lead                  | Pre-conversion tracking | Pipeline stage, qualification, source   |
| appointment           | Bookings                | Status workflow, reminders, EHR mapping |
| visit_type            | Appointment types       | Duration, rules                         |
| insurance_carrier     | Accepted insurance      | Aliases, plan types                     |
| availability_template | Recurring schedules     | Provider hours                          |
| availability_override | Schedule exceptions     | Blocks, holidays                        |
| communication_log     | All touchpoints         | Voice, SMS, email, chat                 |
| task                  | Follow-up actions       | Due dates, assignments                  |
| staff                 | Dashboard users         | Roles, permissions                      |
| faq                   | Knowledge base          | Keywords, categories                    |
| conversation_session  | Chat/voice state        | State machine, collected data           |
| calendar_integration  | External calendars      | Google, Outlook sync                    |
| audit_log             | Change tracking         | Who, what, when                         |

---

## Extension Points

Every table includes:

- `metadata JSONB` - Unforeseen fields without schema change
- `created_at`, `updated_at` - Temporal tracking
- `is_deleted` or `is_active` - Soft deletes
- EHR mapping fields where applicable

---

## New Tables - Setup/Configuration

### business_config

Master key-value settings per business.

```sql
business_config
├── id: UUID PRIMARY KEY
├── business_id: UUID FK → practice(id)
├── config_key: VARCHAR(100) NOT NULL
├── config_value: JSONB
├── created_at: TIMESTAMPTZ
├── updated_at: TIMESTAMPTZ
└── UNIQUE(business_id, config_key)
```

**Default config keys:**

```
booking_mode: "direct" | "lead_capture"
new_patient_requires_approval: true
existing_patient_requires_approval: false
insurance_verification_mode: "list_check" | "full_api" | "disabled"
otp_enabled: true
otp_method: "sms" | "email" | "both"
single_provider_mode: false
default_provider_id: null | UUID
days_ahead: 14
same_day_booking: true
same_day_cutoff_hour: 15
cancellation_window_hours: 24
no_show_threshold: 3
send_confirmation_sms: true
send_confirmation_email: true
send_reminder_24h: true
send_reminder_2h: true
reminder_method: "sms"
```

### feature_toggle

Enable/disable features per business.

```sql
feature_toggle
├── id: UUID PRIMARY KEY
├── business_id: UUID FK → practice(id)
├── feature_code: VARCHAR(100) NOT NULL
├── is_enabled: BOOLEAN DEFAULT false
├── config: JSONB (feature-specific settings)
└── UNIQUE(business_id, feature_code)
```

**Feature codes:**

```
otp_verification
safety_screening
insurance_check
waitlist
online_booking
multi_provider
multi_location
calendar_sync
sms_notifications
email_notifications
```

### workflow_step

Configurable conversation flow steps.

```sql
workflow_step
├── id: UUID PRIMARY KEY
├── practice_id: UUID FK → practice(id)
├── workflow_code: VARCHAR(100) -- 'new_patient_booking', 'lead_capture'
├── step_order: INT NOT NULL
├── step_code: VARCHAR(100) -- 'entry', 'contact', 'otp', 'insurance', etc.
├── step_type: VARCHAR(50) -- 'choice', 'input', 'system', 'slot_picker', 'end'
├── config: JSONB -- message, options, fields, validation
├── next_step_rules: JSONB -- conditional routing
├── skip_condition: JSONB -- when to auto-skip
├── is_active: BOOLEAN DEFAULT true
├── created_at: TIMESTAMPTZ
└── updated_at: TIMESTAMPTZ
```

---

## 3. New Tables - Processing

### slot_hold

Prevents double-booking during slot selection.

```sql
slot_hold
├── id: UUID PRIMARY KEY
├── practice_id: UUID FK → practice(id)
├── provider_id: UUID FK → provider(id)
├── slot_datetime: TIMESTAMPTZ NOT NULL
├── duration_minutes: INT NOT NULL
├── session_id: VARCHAR(100) NOT NULL
├── expires_at: TIMESTAMPTZ NOT NULL
├── created_at: TIMESTAMPTZ DEFAULT NOW()
└── INDEX(provider_id, slot_datetime)
```

**Cleanup:** Delete where expires_at < NOW()

### contact_attempt

Log of outreach attempts on leads.

```sql
contact_attempt
├── id: UUID PRIMARY KEY
├── practice_id: UUID FK → practice(id)
├── lead_id: UUID FK → lead(id)
├── attempt_number: INT
├── method: VARCHAR(20) -- 'phone', 'sms', 'email'
├── attempted_at: TIMESTAMPTZ
├── attempted_by: UUID FK → staff(id)
├── outcome: VARCHAR(50) -- 'answered', 'no_answer', 'voicemail', 'wrong_number', 'scheduled_callback'
├── notes: TEXT
├── next_attempt_at: TIMESTAMPTZ
└── created_at: TIMESTAMPTZ
```

### notification_log

Track all notifications sent.

```sql
notification_log
├── id: UUID PRIMARY KEY
├── practice_id: UUID FK → practice(id)
├── notification_type: VARCHAR(50) -- 'confirmation', 'reminder_24h', 'reminder_2h', 'cancellation'
├── recipient_type: VARCHAR(20) -- 'patient', 'lead'
├── recipient_id: UUID
├── method: VARCHAR(20) -- 'sms', 'email'
├── recipient_address: VARCHAR(255) -- phone or email
├── template_used: VARCHAR(100)
├── content: TEXT
├── status: VARCHAR(20) -- 'queued', 'sent', 'delivered', 'failed', 'bounced'
├── sent_at: TIMESTAMPTZ
├── delivered_at: TIMESTAMPTZ
├── failure_reason: TEXT
├── related_entity_type: VARCHAR(50) -- 'appointment', 'lead'
├── related_entity_id: UUID
└── created_at: TIMESTAMPTZ
```

### status_history

Track status changes for audit.

```sql
status_history
├── id: UUID PRIMARY KEY
├── entity_type: VARCHAR(50) -- 'appointment', 'lead'
├── entity_id: UUID
├── old_status: VARCHAR(50)
├── new_status: VARCHAR(50)
├── changed_by: UUID FK → staff(id) (NULL if system)
├── change_reason: TEXT
├── changed_at: TIMESTAMPTZ DEFAULT NOW()
└── INDEX(entity_type, entity_id)
```

### dedup_rule

De-duplication match rules.

```sql
dedup_rule
├── id: UUID PRIMARY KEY
├── practice_id: UUID FK → practice(id)
├── rule_name: VARCHAR(100)
├── entity_type: VARCHAR(50) -- 'lead', 'patient'
├── match_fields: JSONB -- ['phone'] or ['first_name', 'last_name', 'phone']
├── match_type: VARCHAR(20) -- 'exact', 'normalized_phone', 'fuzzy'
├── auto_action: VARCHAR(20) -- 'flag', 'merge', 'block'
├── priority: INT
├── is_active: BOOLEAN DEFAULT true
└── created_at: TIMESTAMPTZ
```

**Default rules (seeded):**

1. Exact phone match → flag for review
2. Exact email match → flag for review

### dedup_match

Log of detected duplicates.

```sql
dedup_match
├── id: UUID PRIMARY KEY
├── practice_id: UUID FK → practice(id)
├── source_type: VARCHAR(50)
├── source_id: UUID
├── matched_type: VARCHAR(50)
├── matched_id: UUID
├── rule_id: UUID FK → dedup_rule(id)
├── match_score: DECIMAL(3,2)
├── matched_fields: JSONB
├── status: VARCHAR(20) -- 'pending', 'merged', 'not_duplicate', 'ignored'
├── resolved_by: UUID FK → staff(id)
├── resolved_at: TIMESTAMPTZ
├── created_at: TIMESTAMPTZ
└── INDEX(status) WHERE status = 'pending'
```

---

_End of Schema Design_
