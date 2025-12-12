# TASK_010: Chat UI (HTMX + Tailwind)

**Status:** TODO  
**Estimated Time:** 3 hours  
**Dependencies:** TASK_005  
**Output Files:** src/app/templates/chat/*.html, static/css/chat.css

---

## Context

Create the chat interface using HTMX for dynamic updates and Tailwind CSS for styling. No JavaScript framework - server-rendered HTML.

---

## Prompt

```
Create the chat UI for 360 Receptionist using HTMX and Tailwind CSS.

REQUIREMENTS:
1. Clean, modern chat interface
2. Support all state types (choice, input, slot picker)
3. Mobile responsive
4. HTMX for all interactions (no custom JS)
5. Smooth message animations

FILE STRUCTURE:
```
src/app/templates/
├── base.html                 # Base template with Tailwind
├── chat/
│   ├── widget.html           # Embeddable widget container
│   ├── standalone.html       # Full page chat
│   ├── conversation.html     # Main chat area
│   ├── components/
│   │   ├── message_bot.html      # Bot message bubble
│   │   ├── message_user.html     # User message bubble
│   │   ├── options.html          # Choice buttons
│   │   ├── input_form.html       # Text input form
│   │   ├── slot_picker.html      # Appointment slot selector
│   │   ├── typing.html           # Typing indicator
│   │   └── confirmation.html     # Booking confirmation
│   └── partials/
│       ├── header.html           # Chat header
│       └── powered_by.html       # Footer branding

static/css/
├── styles.css                # Main styles
└── chat.css                  # Chat-specific styles
```

BASE.HTML:
```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}360 Receptionist{% endblock %}</title>
    
    <!-- Tailwind CSS (CDN for simplicity) -->
    <script src="https://cdn.tailwindcss.com"></script>
    
    <!-- HTMX -->
    <script src="https://unpkg.com/htmx.org@1.9.10"></script>
    
    <!-- Custom styles -->
    <link rel="stylesheet" href="/static/css/styles.css">
    <link rel="stylesheet" href="/static/css/chat.css">
    
    {% block head %}{% endblock %}
</head>
<body class="bg-gray-100">
    {% block content %}{% endblock %}
</body>
</html>
```

STANDALONE.HTML (Full Page Chat):
```html
{% extends "base.html" %}

{% block content %}
<div class="min-h-screen flex items-center justify-center p-4">
    <div class="w-full max-w-md bg-white rounded-2xl shadow-xl overflow-hidden">
        <!-- Header -->
        {% include "chat/partials/header.html" %}
        
        <!-- Chat Container -->
        <div id="chat-container" 
             class="h-[500px] overflow-y-auto p-4 space-y-4"
             hx-get="/api/chat/start?practice_id={{ practice_id }}"
             hx-trigger="load"
             hx-swap="innerHTML">
            <!-- Messages loaded here -->
        </div>
        
        <!-- Input Area -->
        <div id="input-area" class="border-t p-4">
            <!-- Dynamic input based on state -->
        </div>
        
        <!-- Footer -->
        {% include "chat/partials/powered_by.html" %}
    </div>
</div>
{% endblock %}
```

CONVERSATION.HTML (HTMX response container):
```html
<div id="messages" class="space-y-4">
    {% for message in messages %}
        {% if message.role == 'bot' %}
            {% include "chat/components/message_bot.html" %}
        {% else %}
            {% include "chat/components/message_user.html" %}
        {% endif %}
    {% endfor %}
</div>

<!-- Current state UI -->
<div id="current-input" hx-swap-oob="innerHTML:#input-area">
    {% if state.type == 'choice' %}
        {% include "chat/components/options.html" %}
    {% elif state.type == 'input' %}
        {% include "chat/components/input_form.html" %}
    {% elif state.type == 'slot_picker' %}
        {% include "chat/components/slot_picker.html" %}
    {% elif state.type == 'end' %}
        {% include "chat/components/confirmation.html" %}
    {% endif %}
</div>
```

MESSAGE_BOT.HTML:
```html
<div class="flex items-start space-x-3 animate-fade-in">
    <!-- Avatar -->
    <div class="flex-shrink-0 w-8 h-8 bg-blue-500 rounded-full flex items-center justify-center">
        <svg class="w-5 h-5 text-white" fill="currentColor" viewBox="0 0 20 20">
            <path d="M10 9a3 3 0 100-6 3 3 0 000 6zm-7 9a7 7 0 1114 0H3z"/>
        </svg>
    </div>
    
    <!-- Message Bubble -->
    <div class="flex-1 bg-gray-100 rounded-2xl rounded-tl-sm px-4 py-3 max-w-[80%]">
        <p class="text-gray-800">{{ message.content }}</p>
    </div>
</div>
```

MESSAGE_USER.HTML:
```html
<div class="flex items-start justify-end space-x-3 animate-fade-in">
    <!-- Message Bubble -->
    <div class="bg-blue-500 text-white rounded-2xl rounded-tr-sm px-4 py-3 max-w-[80%]">
        <p>{{ message.content }}</p>
    </div>
</div>
```

OPTIONS.HTML (Choice buttons):
```html
<div class="space-y-2">
    {% for option in state.options %}
    <button 
        class="w-full py-3 px-4 bg-white border-2 border-blue-500 text-blue-600 
               rounded-xl font-medium hover:bg-blue-50 transition-colors
               focus:outline-none focus:ring-2 focus:ring-blue-500"
        hx-post="/api/chat/message"
        hx-vals='{"session_id": "{{ session_id }}", "user_input": "{{ option.value }}"}'
        hx-target="#chat-container"
        hx-swap="innerHTML"
        hx-indicator="#typing">
        {{ option.label }}
    </button>
    {% endfor %}
</div>

<!-- Typing indicator (hidden by default) -->
<div id="typing" class="htmx-indicator">
    {% include "chat/components/typing.html" %}
</div>
```

INPUT_FORM.HTML (Text input):
```html
<form hx-post="/api/chat/message"
      hx-target="#chat-container"
      hx-swap="innerHTML"
      hx-indicator="#typing"
      class="flex space-x-2">
    
    <input type="hidden" name="session_id" value="{{ session_id }}">
    
    {% for field in state.fields %}
    <div class="flex-1">
        <input type="{{ field.type | default('text') }}"
               name="user_input"
               placeholder="{{ field.placeholder | default(field.label) }}"
               class="w-full px-4 py-3 border-2 border-gray-200 rounded-xl 
                      focus:border-blue-500 focus:outline-none"
               {% if field.required %}required{% endif %}
               {% if field.pattern %}pattern="{{ field.pattern }}"{% endif %}>
    </div>
    {% endfor %}
    
    <button type="submit"
            class="px-6 py-3 bg-blue-500 text-white rounded-xl font-medium
                   hover:bg-blue-600 transition-colors">
        Send
    </button>
</form>

<div id="typing" class="htmx-indicator mt-2">
    {% include "chat/components/typing.html" %}
</div>
```

SLOT_PICKER.HTML:
```html
<div class="max-h-64 overflow-y-auto space-y-4">
    {% for day in slots %}
    <div class="space-y-2">
        <!-- Date Header -->
        <h4 class="text-sm font-semibold text-gray-600 sticky top-0 bg-white py-1">
            {{ day.date }}
        </h4>
        
        <!-- Time Slots -->
        <div class="grid grid-cols-3 gap-2">
            {% for slot in day.slots %}
            <button 
                class="py-2 px-3 text-sm bg-white border border-gray-200 rounded-lg
                       hover:border-blue-500 hover:bg-blue-50 transition-colors"
                hx-post="/api/chat/message"
                hx-vals='{"session_id": "{{ session_id }}", "user_input": "{{ slot.datetime_iso }}"}'
                hx-target="#chat-container"
                hx-swap="innerHTML">
                {{ slot.time }}
            </button>
            {% endfor %}
        </div>
    </div>
    {% endfor %}
</div>
```

TYPING.HTML (Loading indicator):
```html
<div class="flex items-center space-x-2 text-gray-400 py-2">
    <div class="flex space-x-1">
        <div class="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style="animation-delay: 0ms"></div>
        <div class="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style="animation-delay: 150ms"></div>
        <div class="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style="animation-delay: 300ms"></div>
    </div>
    <span class="text-sm">Typing...</span>
</div>
```

CONFIRMATION.HTML (Booking confirmed):
```html
<div class="text-center p-6 space-y-4">
    <!-- Success Icon -->
    <div class="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center mx-auto">
        <svg class="w-10 h-10 text-green-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"/>
        </svg>
    </div>
    
    <!-- Confirmation Details -->
    <div class="space-y-2">
        <h3 class="text-lg font-semibold text-gray-800">Appointment Confirmed!</h3>
        <p class="text-gray-600">{{ details.date }} at {{ details.time }}</p>
        <p class="text-gray-600">with {{ details.provider_name }}</p>
        <p class="text-sm text-gray-500">Confirmation: {{ confirmation_number }}</p>
    </div>
    
    <!-- Action Buttons -->
    <div class="pt-4 space-y-2">
        <button class="w-full py-3 bg-blue-500 text-white rounded-xl font-medium">
            Add to Calendar
        </button>
        <button class="w-full py-3 border border-gray-300 text-gray-600 rounded-xl"
                onclick="location.reload()">
            Book Another
        </button>
    </div>
</div>
```

CHAT.CSS:
```css
/* Animations */
@keyframes fade-in {
    from { opacity: 0; transform: translateY(10px); }
    to { opacity: 1; transform: translateY(0); }
}

.animate-fade-in {
    animation: fade-in 0.3s ease-out;
}

/* Smooth scrolling */
#chat-container {
    scroll-behavior: smooth;
}

/* HTMX loading states */
.htmx-indicator {
    display: none;
}

.htmx-request .htmx-indicator {
    display: flex;
}

.htmx-request button[type="submit"] {
    opacity: 0.5;
    pointer-events: none;
}

/* Custom scrollbar */
#chat-container::-webkit-scrollbar {
    width: 6px;
}

#chat-container::-webkit-scrollbar-track {
    background: transparent;
}

#chat-container::-webkit-scrollbar-thumb {
    background: #d1d5db;
    border-radius: 3px;
}

/* Slot picker scroll shadow */
.slot-picker-container {
    mask-image: linear-gradient(to bottom, transparent, black 10px, black 90%, transparent);
}
```

HEADER.HTML:
```html
<div class="bg-blue-500 text-white p-4 flex items-center space-x-3">
    {% if practice.logo_url %}
    <img src="{{ practice.logo_url }}" alt="{{ practice.name }}" class="w-10 h-10 rounded-full">
    {% else %}
    <div class="w-10 h-10 bg-white/20 rounded-full flex items-center justify-center">
        <svg class="w-6 h-6" fill="currentColor" viewBox="0 0 20 20">
            <path d="M10.707 2.293a1 1 0 00-1.414 0l-7 7a1 1 0 001.414 1.414L4 10.414V17a1 1 0 001 1h2a1 1 0 001-1v-2a1 1 0 011-1h2a1 1 0 011 1v2a1 1 0 001 1h2a1 1 0 001-1v-6.586l.293.293a1 1 0 001.414-1.414l-7-7z"/>
        </svg>
    </div>
    {% endif %}
    <div>
        <h1 class="font-semibold">{{ practice.name }}</h1>
        <p class="text-sm text-blue-100">Online Booking</p>
    </div>
</div>
```

Create all template files with complete, working HTML/CSS.
```

---

## Verification Checklist

- [ ] Standalone page loads correctly
- [ ] Bot messages display with avatar
- [ ] User messages display on right side
- [ ] Choice buttons trigger HTMX request
- [ ] Text input form submits correctly
- [ ] Slot picker displays and selects
- [ ] Typing indicator shows during requests
- [ ] Confirmation screen displays
- [ ] Mobile responsive (test at 375px width)
- [ ] Smooth animations work

---

## Test

1. Start the server: `python run.py`
2. Open: http://localhost:8000/chat?practice_id=XXX
3. Walk through complete booking flow
4. Check mobile view in browser dev tools

---

## Next Task

After completion, proceed to: **TASK_011: Chat API Endpoints**
