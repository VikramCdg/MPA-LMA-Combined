Integration Tasks (Concise)

TASK_027: Google Calendar Integration
Output: src/app/services/calendar_google.py, src/app/routers/calendar.py
Steps:

Google OAuth2 setup (credentials, token storage)
Fetch provider calendar availability
Push booked appointments to calendar
Sync function: pull busy times → update availability_override table

Config: google_client_id, google_client_secret, calendar_id per provider

TASK_028: Twilio SMS for OTP
Output: src/app/services/sms.py, src/app/services/otp.py
Steps:

Twilio client setup (account_sid, auth_token, from_number)
send_sms(to, message) function
generate_otp(phone) → store in otp_log table (code, expires_at)
verify_otp(phone, code) → check valid + not expired
State machine calls otp service at OTP step

Config: twilio_account_sid, twilio_auth_token, twilio_from_number, otp_expiry_minutes

TASK_029: CSV Import (Leads)
Output: src/app/services/csv_import.py, templates/dashboard/import.html
Steps:

Upload CSV form (dashboard)
Parse CSV, validate columns (name, phone, email, service_type)
Dedup check per row (existing phone/email)
Create lead records, log duplicates skipped
Show import summary (imported, skipped, errors)

Required columns: first_name, last_name, phone
Optional columns: email, service_type, notes, source

TASK_030: CSV Export (Leads)
Output: src/app/services/csv_export.py, endpoint in dashboard router
Steps:

Filter leads (by status, date range, or all)
Generate CSV with standard columns
Return as downloadable file
Log export in crm_sync_log (optional)


TASK_025: EHR Interface (Generic)
Output: src/app/services/ehr_interface.py
Steps:

Abstract interface class: IEHRProvider
Methods: lookup_patient(name, dob), get_patient(ehr_id), verify_insurance(patient_id)
Mock implementation for demo
Config: ehr_provider, ehr_api_url, ehr_api_key

Future: Concrete implementations per EHR (Epic, Athena, etc.)

TASK_031: Vapi Voice Webhook
Output: src/app/routers/voice_webhook.py
Steps:

POST /api/voice/lead - receive lead data from Vapi
Validate payload (phone, transcript, collected_data)
Dedup check
Create lead with source='voice'
Return confirmation

Payload expected:
json{
  "phone": "...",
  "transcript": [...],
  "collected_data": {"name": "...", "service": "...", "urgency": "..."},
  "call_sid": "..."
}

TASK_032: Outlook Calendar Integration
Output: src/app/services/calendar_outlook.py
Steps:

Microsoft OAuth2 setup
Same interface as Google calendar service
Swap via config: calendar_provider = 'google' | 'outlook'


Order: 028 (SMS/OTP) → 027 (Calendar) → 029 (Import) → 030 (Export) 