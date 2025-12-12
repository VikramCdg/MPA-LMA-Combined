# TASK_013: Lead List & Kanban Pipeline (ENHANCED)

**Status:** TODO | **Time:** 3h | **LLM:** ChatGPT/Claude
**Files:** `dashboard/leads.html`, `components/lead_card.html`, `routers/leads.py`
**Design:** [DESIGN_SYSTEM.md](../docs/DESIGN_SYSTEM.md)

---

## Context

Mini-LMS with Kanban pipeline for lead management. Drag-and-drop between stages, list view alternative.

**Stages:** New → Contact Attempted → Follow-up Needed → Qualified → Converted → Discarded

---

## Design Patterns

**Kanban Columns:** Glass cards `bg-white/80 backdrop-blur-xl`
**Lead Cards:** Compact dashboard-card with drag handle
**Stage Colors:**
- New: `bg-medical-100` 
- Contact Attempted: `bg-yellow-100`
- Qualified: `bg-trust-100`
- Converted: `bg-trust-600` (success)
- Discarded: `bg-calm-100`

---

## Key Templates

### 1. leads.html (Main Page)

```html
{% extends "dashboard/base.html" %}
{% block page_title %}Leads{% endblock %}

{% block page_content %}
<div class="space-y-6">
    <!-- Header with View Toggle -->
    <div class="flex items-center justify-between">
        <h3 class="font-serif text-2xl font-bold text-calm-800">Leads</h3>
        
        <!-- List/Kanban Toggle -->
        <div class="flex bg-calm-100 rounded-xl p-1">
            <button class="px-4 py-2 rounded-lg bg-white shadow-sm"
                    hx-get="/dashboard/leads?view=kanban">Kanban</button>
            <button class="px-4 py-2 rounded-lg text-calm-600"
                    hx-get="/dashboard/leads?view=list">List</button>
        </div>
    </div>

    <!-- Filters -->
    <div class="bg-white rounded-2xl shadow-sm border border-calm-100 p-4">
        <div class="flex gap-3">
            <input type="text" placeholder="Search leads..." 
                   class="flex-1 px-4 py-2 border-2 border-calm-200 rounded-xl"
                   hx-get="/dashboard/leads/search" hx-trigger="keyup changed delay:300ms">
            <select name="source" class="px-4 py-2 border-2 border-calm-200 rounded-xl">
                <option>All Sources</option>
                <option>Website</option>
                <option>Phone</option>
                <option>Referral</option>
            </select>
        </div>
    </div>

    <!-- Kanban/List Container -->
    <div id="leads-container" hx-get="/dashboard/leads/kanban" hx-trigger="load"></div>
</div>
{% endblock %}
```

### 2. leads_kanban.html

```html
<div class="grid grid-cols-5 gap-4 overflow-x-auto pb-4">
    {% for stage in ['new', 'contact_attempted', 'follow_up_needed', 'qualified', 'converted'] %}
    <div class="min-w-[280px]">
        <!-- Stage Header -->
        <div class="bg-gradient-to-br from-{{ stage_colors[stage] }}-600 to-{{ stage_colors[stage] }}-700 
                    text-white px-4 py-3 rounded-t-2xl">
            <div class="flex items-center justify-between">
                <h4 class="font-semibold">{{ stage|title|replace('_', ' ') }}</h4>
                <span class="bg-white/20 px-2 py-1 rounded-lg text-sm">
                    {{ stage_counts[stage] }}
                </span>
            </div>
        </div>

        <!-- Lead Cards Column -->
        <div class="bg-white/80 backdrop-blur-xl rounded-b-2xl border-2 border-calm-100 p-3 
                    min-h-[600px] space-y-3"
             data-stage="{{ stage }}"
             ondrop="drop(event)" ondragover="allowDrop(event)">
            
            {% for lead in leads_by_stage[stage] %}
            {% include "dashboard/components/lead_card.html" %}
            {% endfor %}
        </div>
    </div>
    {% endfor %}
</div>

<!-- Drag-drop JavaScript (minimal) -->
<script>
function allowDrop(ev) { ev.preventDefault(); }
function drag(ev) { ev.dataTransfer.setData("lead_id", ev.target.dataset.leadId); }
function drop(ev) {
    ev.preventDefault();
    const leadId = ev.dataTransfer.getData("lead_id");
    const newStage = ev.target.closest('[data-stage]').dataset.stage;
    
    // HTMX request to update stage
    htmx.ajax('POST', `/dashboard/leads/${leadId}/stage/${newStage}`, {
        target: '#leads-container',
        swap: 'innerHTML'
    });
}
</script>
```

### 3. lead_card.html

```html
<div class="bg-white rounded-xl border-2 border-calm-200 p-4 hover:border-medical-500 
            transition-all cursor-move"
     draggable="true" 
     ondragstart="drag(event)"
     data-lead-id="{{ lead.id }}">
    
    <!-- Drag Handle -->
    <div class="flex items-start justify-between mb-3">
        <div class="flex-1">
            <h5 class="font-semibold text-calm-800">{{ lead.name }}</h5>
            <p class="text-sm text-calm-500">{{ lead.email }}</p>
        </div>
        <svg class="w-5 h-5 text-calm-300" fill="currentColor" viewBox="0 0 20 20">
            <path d="M10 6a2 2 0 110-4 2 2 0 010 4zM10 12a2 2 0 110-4 2 2 0 010 4zM10 18a2 2 0 110-4 2 2 0 010 4z"/>
        </svg>
    </div>

    <!-- Lead Info -->
    <div class="space-y-2 text-sm text-calm-600">
        <p>{{ lead.phone }}</p>
        <p class="text-xs text-calm-400">{{ lead.created_at|timeago }}</p>
    </div>

    <!-- Quick Actions -->
    <div class="mt-3 flex gap-2">
        <button class="flex-1 px-3 py-1.5 bg-medical-600 text-white rounded-lg text-xs font-semibold"
                hx-get="/dashboard/leads/{{ lead.id }}/detail">
            View
        </button>
        <button class="px-3 py-1.5 border border-calm-300 rounded-lg text-xs"
                hx-post="/dashboard/leads/{{ lead.id }}/convert">
            Convert
        </button>
    </div>
</div>
```

---

## API Router (routers/leads.py)

```python
from fastapi import APIRouter, Request, Depends
from app.models.lead import Lead

router = APIRouter(prefix="/dashboard/leads")

@router.get("/kanban")
async def kanban_view(request: Request, db: AsyncSession = Depends(get_db)):
    leads = await db.execute(select(Lead))
    leads_by_stage = group_by_stage(leads.scalars().all())
    
    return templates.TemplateResponse("dashboard/leads_kanban.html", {
        "request": request,
        "leads_by_stage": leads_by_stage,
        "stage_counts": {stage: len(leads) for stage, leads in leads_by_stage.items()}
    })

@router.post("/{lead_id}/stage/{new_stage}")
async def update_stage(lead_id: UUID, new_stage: str, db: AsyncSession = Depends(get_db)):
    lead = await db.get(Lead, lead_id)
    lead.pipeline_stage = new_stage
    await db.commit()
    # Return updated kanban view
    return await kanban_view(...)
```

---

## Checklist

- [ ] Kanban columns display correctly
- [ ] Drag-and-drop updates stage
- [ ] List view alternative works
- [ ] Search filters leads
- [ ] Lead detail panel slides in
- [ ] Convert to patient works
- [ ] Mobile responsive

---

*Design: trust-600 for leads | Drag handles | Glass columns*
