# TASK_013: Lead List & Kanban Pipeline View

**Status:** TODO  
**Estimated Time:** 3 hours  
**Dependencies:** TASK_012  
**Output Files:** src/app/templates/dashboard/leads.html, lead components

---

## Context

Create the lead management view with both list and Kanban pipeline views. This is the Mini-LMS component.

---

## Prompt

```
Create the lead management views for 360 Receptionist.

REQUIREMENTS:
1. List view with filters
2. Kanban pipeline view (drag-drop)
3. Lead detail panel
4. Quick actions: call, convert, archive
5. HTMX for interactions, Alpine.js for drag-drop

PIPELINE STAGES:
- new (New)
- contact_attempted (Contact Attempted)  
- follow_up_needed (Follow-up Needed)
- qualified (Qualified)
- converted (Converted)
- discarded (Discarded)

KEY TEMPLATES:

1. leads.html - Main page with view toggle and filters
2. leads_list.html - Table view of leads
3. leads_kanban.html - Drag-drop pipeline columns
4. lead_detail.html - Slide-over detail panel

ROUTER ENDPOINTS:
- GET /dashboard/leads - List/kanban view
- GET /dashboard/leads/{id} - Lead detail
- POST /dashboard/leads/{id}/stage/{stage} - Update pipeline stage

KANBAN DRAG-DROP:
Use Alpine.js for drag events, HTMX for stage update:

```html
<div class="kanban-column"
     @dragover.prevent
     @drop="
        const leadId = $event.dataTransfer.getData('text/plain');
        htmx.ajax('POST', '/dashboard/leads/' + leadId + '/stage/{{ stage.id }}', 
                  {target: '#leads-container', swap: 'innerHTML'});
     ">
```

LEAD CARD FEATURES:
- Name, phone, email
- Source badge (chat/voice/manual)
- Urgency indicator
- Next action with due date
- Created timestamp
- Quick action buttons

LEAD DETAIL PANEL:
- Contact information
- Request details
- Insurance info (if captured)
- Conversation transcript
- Action buttons (Convert, Follow-up, Discard)

FILTERS:
- Source (chat, voice, manual)
- Urgency (urgent, routine)
- Pipeline stage
- Date range

STATS DISPLAY:
- New count
- Follow-up count
- Qualified count

Create complete templates with proper styling and HTMX interactions.
```

---

## Verification Checklist

- [ ] List view displays leads correctly
- [ ] Kanban view shows pipeline columns
- [ ] Drag-drop moves leads between stages
- [ ] Lead detail panel opens on click
- [ ] Quick actions update lead status
- [ ] Filters work correctly
- [ ] Stats update when leads change
- [ ] Urgency indicators visible

---

## Next Task

After completion, proceed to: **TASK_014: Manual Booking Interface**
