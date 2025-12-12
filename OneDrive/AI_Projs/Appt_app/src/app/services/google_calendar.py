from __future__ import annotations

from datetime import datetime, timezone
from typing import List, Tuple

from app.models import CalendarIntegration

try:
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
except ImportError:
    Credentials = None
    build = None


class GoogleCalendarService:
    """
    Minimal Google Calendar client to fetch busy times.
    Uses stored tokens from CalendarIntegration. Optional dependency; returns empty if not available.
    """

    async def get_busy_times(
        self, integration: CalendarIntegration, start_date, end_date
    ) -> List[Tuple[datetime, datetime]]:
        if not Credentials or not build:
            return []
        if not integration.access_token or not integration.calendar_id:
            return []

        creds = Credentials(
            integration.access_token,
            refresh_token=integration.refresh_token,
            token_uri="https://oauth2.googleapis.com/token",
        )

        service = build("calendar", "v3", credentials=creds, cache_discovery=False)
        time_min = datetime.combine(start_date, datetime.min.time(), tzinfo=timezone.utc).isoformat()
        time_max = datetime.combine(end_date, datetime.max.time(), tzinfo=timezone.utc).isoformat()

        events_result = (
            service.events()
            .list(
                calendarId=integration.calendar_id,
                timeMin=time_min,
                timeMax=time_max,
                singleEvents=True,
                orderBy="startTime",
            )
            .execute()
        )
        events = events_result.get("items", [])

        busy: List[Tuple[datetime, datetime]] = []
        for ev in events:
            start_str = ev["start"].get("dateTime") or ev["start"].get("date")
            end_str = ev["end"].get("dateTime") or ev["end"].get("date")
            if not start_str or not end_str:
                continue
            start_dt = self._parse_rfc3339(start_str)
            end_dt = self._parse_rfc3339(end_str)
            if start_dt and end_dt:
                busy.append((start_dt, end_dt))
        return busy

    def _parse_rfc3339(self, value: str) -> datetime | None:
        try:
            dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt
        except Exception:
            return None
