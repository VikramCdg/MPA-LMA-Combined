# 360 Receptionist - Design System
**Version:** 1.0
**Date:** 2025-12-11
**Aesthetic:** Soft Medical + Modern Editorial

---

## Overview

This design system ensures all UI components across chat and dashboard maintain a cohesive, distinctive aesthetic that avoids generic AI design patterns.

**Core Principles:**
- Calming, trustworthy, professional healthcare aesthetic
- Editorial typography for credibility
- Atmospheric depth through gradients and glass morphism
- Thoughtful micro-interactions
- Accessibility-first approach

---

## Typography

### Fonts (Import in `<head>`)

```html
<link href="https://fonts.googleapis.com/css2?family=Newsreader:wght@400;600;700&family=DM+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
```

### Font Families

```css
font-family: 'Newsreader', Georgia, serif;     /* Headers, important labels */
font-family: 'DM Sans', system-ui, sans-serif;  /* Body text, UI elements */
```

### Usage Guidelines

- **Display/Headers (h1-h3)**: `font-serif` (Newsreader)
- **Body text**: `font-sans` (DM Sans)
- **Data/codes**: `font-mono` (system monospace)

**Tailwind Classes:**
```html
<h1 class="font-serif text-2xl font-bold">Header</h1>
<p class="font-sans text-base">Body text</p>
<code class="font-mono text-sm">CODE123</code>
```

---

## Color Palette

### Custom Colors (Tailwind Config)

```javascript
tailwind.config = {
    theme: {
        extend: {
            colors: {
                'medical': {
                    50: '#f0f9ff',
                    100: '#e0f2fe',
                    200: '#bae6fd',
                    300: '#7dd3fc',
                    400: '#38bdf8',
                    500: '#0ea5e9',
                    600: '#0284c7',
                    700: '#0369a1',
                    800: '#075985',
                    900: '#0c4a6e',
                },
                'calm': {
                    50: '#f8fafc',
                    100: '#f1f5f9',
                    200: '#e2e8f0',
                    300: '#cbd5e1',
                    400: '#94a3b8',
                    500: '#64748b',
                    600: '#475569',
                    700: '#334155',
                    800: '#1e293b',
                    900: '#0f172a',
                },
                'trust': {
                    50: '#ecfdf5',
                    100: '#d1fae5',
                    200: '#a7f3d0',
                    300: '#6ee7b7',
                    400: '#34d399',
                    500: '#10b981',
                    600: '#059669',
                    700: '#047857',
                    800: '#065f46',
                    900: '#064e3b',
                }
            }
        }
    }
}
```

### Color Usage

| Element | Primary | Hover | Focus |
|---------|---------|-------|-------|
| **Buttons (Primary)** | `bg-gradient-to-r from-medical-600 to-medical-700` | `from-medical-700 to-medical-800` | `ring-medical-500/30` |
| **Buttons (Secondary)** | `border-2 border-calm-300 text-calm-700` | `bg-calm-50` | `ring-calm-500/20` |
| **Success/Confirmed** | `bg-gradient-to-br from-trust-400 to-trust-600` | - | - |
| **Backgrounds** | `bg-gradient-to-br from-calm-50 via-medical-50 to-trust-50` | - | - |
| **Cards/Panels** | `bg-white/80 backdrop-blur-xl` | - | `ring-medical-100` |
| **Text (Primary)** | `text-calm-800` | - | - |
| **Text (Secondary)** | `text-calm-500` | - | - |
| **Text (Accent)** | `text-medical-700` | - | - |

### Gradient Presets

```html
<!-- Primary Gradient (Medical) -->
<div class="bg-gradient-to-br from-medical-600 to-medical-700"></div>

<!-- Success Gradient (Trust) -->
<div class="bg-gradient-to-br from-trust-400 to-trust-600"></div>

<!-- Background Gradient -->
<body class="bg-gradient-to-br from-calm-50 via-medical-50 to-trust-50"></body>
```

---

## Spacing & Layout

### Container Widths
- **Chat**: `max-w-lg` (32rem / 512px)
- **Dashboard Content**: `max-w-7xl` (80rem / 1280px)
- **Forms/Modals**: `max-w-2xl` (42rem / 672px)

### Spacing Scale (Tailwind defaults)
- **Tight**: `space-y-2` (8px)
- **Normal**: `space-y-4` (16px)
- **Relaxed**: `space-y-6` (24px)
- **Loose**: `space-y-8` (32px)

### Border Radius
- **Small**: `rounded-xl` (12px) - inputs, tags
- **Medium**: `rounded-2xl` (16px) - buttons, cards
- **Large**: `rounded-3xl` (24px) - message bubbles, modals

---

## Components

### Buttons

#### Primary Button
```html
<button class="px-6 py-3.5 bg-gradient-to-r from-medical-600 to-medical-700 text-white rounded-2xl font-semibold
               hover:from-medical-700 hover:to-medical-800 hover:shadow-lg hover:shadow-medical-600/30
               transition-all duration-200 ease-out
               focus:outline-none focus:ring-4 focus:ring-medical-500/30
               active:scale-98 transform">
    Button Text
</button>
```

#### Secondary Button
```html
<button class="px-6 py-3.5 border-2 border-calm-300 text-calm-700 rounded-2xl font-semibold
               hover:bg-calm-50 hover:border-calm-400
               transition-all duration-200
               focus:outline-none focus:ring-4 focus:ring-calm-500/20">
    Button Text
</button>
```

#### Icon Button
```html
<button class="w-10 h-10 bg-medical-100 rounded-xl flex items-center justify-center
               hover:bg-medical-200 transition-colors">
    <svg class="w-5 h-5 text-medical-700">...</svg>
</button>
```

### Form Inputs

#### Text Input
```html
<input type="text"
       class="w-full px-5 py-3.5 border-2 border-calm-200 rounded-2xl
              focus:border-medical-500 focus:ring-4 focus:ring-medical-500/20 focus:outline-none
              transition-all duration-200
              placeholder:text-calm-400">
```

#### Text Input with Floating Label
```html
<div class="relative">
    <input type="text"
           name="field"
           placeholder=" "
           class="w-full px-5 py-3.5 border-2 border-calm-200 rounded-2xl
                  focus:border-medical-500 focus:ring-4 focus:ring-medical-500/20 focus:outline-none
                  peer">
    <label class="absolute -top-2 left-4 px-2 bg-white text-xs font-medium text-medical-600
                  peer-placeholder-shown:top-3.5 peer-placeholder-shown:text-base peer-placeholder-shown:text-calm-400
                  transition-all duration-200">
        Label Text
    </label>
</div>
```

### Cards

#### Glass Card
```html
<div class="bg-white/80 backdrop-blur-xl rounded-3xl shadow-2xl shadow-calm-900/10
            border border-calm-200/50 p-6">
    Card content
</div>
```

#### Solid Card
```html
<div class="bg-white rounded-2xl shadow-lg shadow-calm-200/50 border border-calm-100 p-6">
    Card content
</div>
```

### Message Bubbles

#### Bot Message
```html
<div class="flex items-start space-x-3 animate-slide-in-left">
    <div class="flex-shrink-0 w-10 h-10 bg-gradient-to-br from-medical-500 to-medical-600
                rounded-2xl flex items-center justify-center shadow-lg shadow-medical-500/30
                ring-2 ring-medical-100">
        <svg class="w-5 h-5 text-white">...</svg>
    </div>
    <div class="bg-gradient-to-br from-calm-50 to-calm-100 rounded-3xl rounded-tl-md
                px-5 py-4 shadow-sm border border-calm-200/50">
        <p class="text-calm-800">Message text</p>
    </div>
</div>
```

#### User Message
```html
<div class="flex items-start justify-end animate-slide-in-right">
    <div class="bg-gradient-to-br from-medical-600 to-medical-700 text-white
                rounded-3xl rounded-tr-md px-5 py-4 shadow-lg shadow-medical-600/20">
        <p>Message text</p>
    </div>
</div>
```

### Badges/Status

```html
<!-- Success -->
<span class="inline-flex items-center px-3 py-1 bg-trust-100 text-trust-700 rounded-xl text-sm font-medium">
    Confirmed
</span>

<!-- Warning -->
<span class="inline-flex items-center px-3 py-1 bg-yellow-100 text-yellow-700 rounded-xl text-sm font-medium">
    Pending
</span>

<!-- Error -->
<span class="inline-flex items-center px-3 py-1 bg-red-100 text-red-700 rounded-xl text-sm font-medium">
    Cancelled
</span>

<!-- Info -->
<span class="inline-flex items-center px-3 py-1 bg-medical-100 text-medical-700 rounded-xl text-sm font-medium">
    New
</span>
```

---

## Animations

### Keyframes (Add to CSS)

```css
/* Message slide-in animations */
@keyframes slide-in-left {
    from {
        opacity: 0;
        transform: translateX(-20px) translateY(10px);
    }
    to {
        opacity: 1;
        transform: translateX(0) translateY(0);
    }
}

@keyframes slide-in-right {
    from {
        opacity: 0;
        transform: translateX(20px) translateY(10px);
    }
    to {
        opacity: 1;
        transform: translateX(0) translateY(0);
    }
}

/* Checkmark animation */
@keyframes check-mark {
    0% {
        stroke-dasharray: 0, 100;
    }
    100% {
        stroke-dasharray: 100, 100;
    }
}

/* Bounce for typing indicator */
@keyframes bounce-slow {
    0%, 60%, 100% {
        transform: translateY(0);
    }
    30% {
        transform: translateY(-8px);
    }
}

/* Fade in */
@keyframes fade-in-up {
    from {
        opacity: 0;
        transform: translateY(30px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}
```

### Animation Classes

```css
.animate-slide-in-left {
    animation: slide-in-left 0.4s cubic-bezier(0.16, 1, 0.3, 1);
}

.animate-slide-in-right {
    animation: slide-in-right 0.4s cubic-bezier(0.16, 1, 0.3, 1);
}

.animate-check-mark {
    stroke-dasharray: 100;
    animation: check-mark 0.6s cubic-bezier(0.65, 0, 0.35, 1) 0.3s forwards;
}

.animate-bounce-slow {
    animation: bounce-slow 1.4s ease-in-out infinite;
}

.animate-fade-in-up {
    animation: fade-in-up 0.6s cubic-bezier(0.16, 1, 0.3, 1);
}
```

### Transition Easing

Use `cubic-bezier(0.16, 1, 0.3, 1)` for smooth, natural feel:

```html
<div class="transition-all duration-200" style="transition-timing-function: cubic-bezier(0.16, 1, 0.3, 1);">
```

---

## Effects

### Glass Morphism

```html
<div class="bg-white/80 backdrop-blur-xl">
    Glass effect content
</div>
```

### Drop Shadows

```html
<!-- Soft shadow for cards -->
<div class="shadow-2xl shadow-calm-900/10">

<!-- Colored shadow for buttons -->
<button class="shadow-lg shadow-medical-600/30">

<!-- Subtle shadow for elevated elements -->
<div class="shadow-sm">
```

### Gradient Overlays

```html
<!-- Decorative accent strip -->
<div class="h-1 bg-gradient-to-r from-medical-400 via-medical-500 to-trust-400 rounded-full opacity-60"></div>

<!-- Background blob -->
<div class="w-96 h-96 bg-medical-200/20 rounded-full blur-3xl animate-pulse"></div>
```

### Custom Scrollbars

```css
.custom-scrollbar {
    scrollbar-width: thin;
    scrollbar-color: #cbd5e1 transparent;
}

.custom-scrollbar::-webkit-scrollbar {
    width: 6px;
}

.custom-scrollbar::-webkit-scrollbar-track {
    background: transparent;
}

.custom-scrollbar::-webkit-scrollbar-thumb {
    background: linear-gradient(to bottom, #cbd5e1, #94a3b8);
    border-radius: 3px;
}

.custom-scrollbar::-webkit-scrollbar-thumb:hover {
    background: linear-gradient(to bottom, #94a3b8, #64748b);
}
```

---

## Layout Patterns

### Dashboard Sidebar

```html
<div class="flex h-screen bg-gradient-to-br from-calm-50 via-medical-50 to-trust-50">
    <!-- Sidebar -->
    <aside class="w-64 bg-white/80 backdrop-blur-xl border-r border-calm-200">
        <!-- Navigation -->
    </aside>

    <!-- Main Content -->
    <main class="flex-1 overflow-auto">
        <div class="max-w-7xl mx-auto p-6">
            <!-- Content -->
        </div>
    </main>
</div>
```

### Modal/Slide-over

```html
<!-- Overlay -->
<div class="fixed inset-0 bg-calm-900/50 backdrop-blur-sm z-40"></div>

<!-- Modal -->
<div class="fixed inset-0 flex items-center justify-center z-50 p-4">
    <div class="bg-white rounded-3xl shadow-2xl max-w-2xl w-full p-8 animate-fade-in-up">
        Modal content
    </div>
</div>
```

### Table Row (Hover effect)

```html
<tr class="border-b border-calm-100 hover:bg-medical-50/30 transition-colors">
    <td class="px-6 py-4">...</td>
</tr>
```

---

## Accessibility

### Focus States

All interactive elements must have visible focus states:

```html
<button class="focus:outline-none focus:ring-4 focus:ring-medical-500/30">
```

### ARIA Labels

```html
<button aria-label="Close modal">
    <svg>...</svg>
</button>
```

### Reduced Motion

```css
@media (prefers-reduced-motion: reduce) {
    *,
    *::before,
    *::after {
        animation-duration: 0.01ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: 0.01ms !important;
    }
}
```

---

## Responsive Breakpoints

```html
<!-- Mobile first approach -->
<div class="space-y-4 md:space-y-6 lg:space-y-8">

<!-- Tailwind breakpoints -->
sm: 640px   /* Small devices */
md: 768px   /* Tablets */
lg: 1024px  /* Laptops */
xl: 1280px  /* Desktops */
2xl: 1536px /* Large screens */
```

---

## Icon System

Use **Heroicons** (outline style for most, solid for emphasis):

```html
<!-- Outline (default) -->
<svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="..."/>
</svg>

<!-- Solid (for emphasis) -->
<svg class="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
    <path d="..."/>
</svg>
```

**CDN:** Use inline SVGs from https://heroicons.com/

---

## File Structure

```
src/app/
├── templates/
│   ├── base.html                    # Root template with fonts/colors
│   ├── chat/
│   │   ├── standalone.html          # Chat page
│   │   ├── components/              # Reusable chat components
│   │   └── partials/                # Chat headers/footers
│   └── dashboard/
│       ├── base.html                # Dashboard layout
│       ├── components/              # Reusable dashboard components
│       └── *.html                   # Dashboard pages
└── static/
    └── css/
        ├── styles.css               # Global styles
        ├── chat.css                 # Chat-specific animations
        └── dashboard.css            # Dashboard-specific styles
```

---

## Usage Guidelines

### For Any LLM Building UI:

1. **Import fonts in base template `<head>`**
2. **Add Tailwind config** with custom colors
3. **Use component patterns** from this document
4. **Apply animations** from keyframes section
5. **Follow spacing/layout** conventions
6. **Test accessibility** (focus states, ARIA)
7. **Make responsive** (mobile-first)

### Consistency Checklist:

- [ ] Uses Newsreader + DM Sans fonts
- [ ] Uses medical/calm/trust color palette
- [ ] Buttons have gradient backgrounds
- [ ] Cards use glass morphism or solid white
- [ ] Animations use cubic-bezier easing
- [ ] Focus states have ring-4
- [ ] Rounded corners use xl/2xl/3xl
- [ ] Shadows use custom colors (medical-600/30)
- [ ] Spacing follows 2/4/6/8 scale

---

## Examples from TASK_010

See [TASK_010_ENHANCED.md](../tasks/TASK_010_ENHANCED.md) for complete working examples of:
- Chat message bubbles
- Input forms
- Slot pickers
- Success confirmations
- Header components
- Typing indicators

---

**Maintained by:** Claude Sonnet 4.5
**Last Updated:** 2025-12-11
**Reference:** Frontend-design skill principles applied
