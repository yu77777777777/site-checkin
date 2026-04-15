<template>
    <svg
        class="icon"
        :style="{ width: size + 'px', height: size + 'px' }"
        viewBox="0 0 24 24"
        fill="none"
        :stroke="color"
        stroke-width="2"
        stroke-linecap="round"
        stroke-linejoin="round"
    >
        <!-- Camera -->
        <template v-if="name === 'camera'">
            <path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"/>
            <circle cx="12" cy="13" r="4"/>
        </template>

        <!-- FileText -->
        <template v-else-if="name === 'file-text'">
            <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
            <polyline points="14 2 14 8 20 8"/>
            <line x1="16" y1="13" x2="8" y2="13"/>
            <line x1="16" y1="17" x2="8" y2="17"/>
            <polyline points="10 9 9 9 8 9"/>
        </template>

        <!-- HelpCircle -->
        <template v-else-if="name === 'help-circle'">
            <circle cx="12" cy="12" r="10"/>
            <path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/>
            <line x1="12" y1="17" x2="12.01" y2="17"/>
        </template>

        <!-- LogOut / LogIn -->
        <template v-else-if="name === 'log-out'">
            <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/>
            <polyline points="16 17 21 12 16 7"/>
            <line x1="21" y1="12" x2="9" y2="12"/>
        </template>

        <!-- LogIn (for login icon) -->
        <template v-else-if="name === 'log-in'">
            <path d="M15 3h4a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-4"/>
            <polyline points="10 17 15 12 10 7"/>
            <line x1="15" y1="12" x2="3" y2="12"/>
        </template>

        <!-- Bot (AI) -->
        <template v-else-if="name === 'bot'">
            <path d="M12 8V4H8"/>
            <rect x="3" y="8" width="18" height="12" rx="2"/>
            <path d="M12 12v4"/>
            <path d="M8 12v4"/>
            <path d="M16 12v4"/>
            <circle cx="8" cy="12" r="1" fill="currentColor"/>
            <circle cx="16" cy="12" r="1" fill="currentColor"/>
        </template>

        <!-- AlertTriangle -->
        <template v-else-if="name === 'alert-triangle'">
            <path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/>
            <line x1="12" y1="9" x2="12" y2="13"/>
            <line x1="12" y1="17" x2="12.01" y2="17"/>
        </template>

        <!-- RotateCcw (relocate) -->
        <template v-else-if="name === 'rotate-ccw'">
            <polyline points="1 4 1 10 7 10"/>
            <path d="M3.51 15a9 9 0 1 0 2.13-9.36L1 10"/>
        </template>

        <!-- Calendar (for record) -->
        <template v-else-if="name === 'calendar'">
            <rect x="3" y="4" width="18" height="18" rx="2" ry="2"/>
            <line x1="16" y1="2" x2="16" y2="6"/>
            <line x1="8" y1="2" x2="8" y2="6"/>
            <line x1="3" y1="10" x2="21" y2="10"/>
        </template>

        <!-- Settings -->
        <template v-else-if="name === 'settings'">
            <circle cx="12" cy="12" r="3"/>
            <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z"/>
        </template>

        <!-- Shield -->
        <template v-else-if="name === 'shield'">
            <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>
        </template>

        <!-- ChevronRight -->
        <template v-else-if="name === 'chevron-right'">
            <polyline points="9 18 15 12 9 6"/>
        </template>

        <!-- User -->
        <template v-else-if="name === 'user'">
            <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>
            <circle cx="12" cy="7" r="4"/>
        </template>

        <!-- Check (success) -->
        <template v-else-if="name === 'check'">
            <polyline points="20 6 9 17 4 12"/>
        </template>

        <!-- X (fail/close) -->
        <template v-else-if="name === 'x'">
            <line x1="18" y1="6" x2="6" y2="18"/>
            <line x1="6" y1="6" x2="18" y2="18"/>
        </template>

        <!-- Clock -->
        <template v-else-if="name === 'clock'">
            <circle cx="12" cy="12" r="10"/>
            <polyline points="12 6 12 12 16 14"/>
        </template>

        <!-- AlertCircle -->
        <template v-else-if="name === 'alert-circle'">
            <circle cx="12" cy="12" r="10"/>
            <line x1="12" y1="8" x2="12" y2="12"/>
            <line x1="12" y1="16" x2="12.01" y2="16"/>
        </template>

        <!-- Timer -->
        <template v-else-if="name === 'timer'">
            <circle cx="12" cy="13" r="8"/>
            <line x1="12" y1="13" x2="12" y2="9"/>
            <line x1="12" y1="13" x2="15" y2="13"/>
        </template>

        <!-- ShieldCheck -->
        <template v-else-if="name === 'shield-check'">
            <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>
            <polyline points="9 12 11 14 15 10"/>
        </template>

        <!-- MessageCircle -->
        <template v-else-if="name === 'message-circle'">
            <path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"/>
        </template>

        <!-- Send -->
        <template v-else-if="name === 'send'">
            <line x1="22" y1="2" x2="11" y2="13"/>
            <polygon points="22 2 15 22 11 13 2 9 22 2"/>
        </template>

        <!-- HardHat (using helmet shape) -->
        <template v-else-if="name === 'hard-hat'">
            <path d="M2 18v-3a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v3"/>
            <path d="M4 13V9a8 8 0 0 1 16 0v4"/>
            <path d="M12 4V2"/>
            <path d="M8 4V2"/>
            <path d="M16 4V2"/>
        </template>

        <!-- ChevronDown -->
        <template v-else-if="name === 'chevron-down'">
            <polyline points="6 9 12 15 18 9"/>
        </template>

        <!-- Bell -->
        <template v-else-if="name === 'bell'">
            <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/>
            <path d="M13.73 21a2 2 0 0 1-3.46 0"/>
        </template>

        <!-- Info -->
        <template v-else-if="name === 'info'">
            <circle cx="12" cy="12" r="10"/>
            <line x1="12" y1="16" x2="12" y2="12"/>
            <line x1="12" y1="8" x2="12.01" y2="8"/>
        </template>

        <!-- MapPin -->
        <template v-else-if="name === 'map-pin'">
            <path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/>
            <circle cx="12" cy="10" r="3"/>
        </template>

        <!-- Headphones -->
        <template v-else-if="name === 'headphones'">
            <path d="M3 18v-6a9 9 0 0 1 18 0v6"/>
            <path d="M21 19a2 2 0 0 1-2 2h-1a2 2 0 0 1-2-2v-3a2 2 0 0 1 2-2h3zM3 19a2 2 0 0 0 2 2h1a2 2 0 0 0 2-2v-3a2 2 0 0 0-2-2H3z"/>
        </template>

        <!-- Unlock -->
        <template v-else-if="name === 'unlock'">
            <rect x="3" y="11" width="18" height="11" rx="2" ry="2"/>
            <path d="M7 11V7a5 5 0 0 1 9.9-1"/>
        </template>

        <!-- CheckCircle -->
        <template v-else-if="name === 'check-circle'">
            <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/>
            <polyline points="22 4 12 14.01 9 11.01"/>
        </template>

        <!-- Default circle -->
        <template v-else>
            <circle cx="12" cy="12" r="10"/>
        </template>
    </svg>
</template>

<script>
export default {
    name: 'Icon',
    props: {
        name: {
            type: String,
            required: true
        },
        size: {
            type: Number,
            default: 20
        },
        color: {
            type: String,
            default: 'currentColor'
        }
    }
}
</script>

<style scoped>
.icon {
    display: inline-block;
    vertical-align: middle;
    flex-shrink: 0;
}
</style>