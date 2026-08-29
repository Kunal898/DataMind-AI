from typing import Any

ANIMATION_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

:root {
    --bg-primary: #F4F7FC;
    --bg-secondary: #FFFFFF;
    --bg-tertiary: #EEF2F8;
    --card-bg: #FFFFFF;
    --card-bg-hover: #F8FAFC;
    --border: #DDE3EC;
    --border-light: #E8EEF5;
    --text-primary: #1E293B;
    --text-secondary: #64748B;
    --text-muted: #94A3B8;
    --accent: #4472C4;
    --accent-light: #5B8BD6;
    --accent-glow: rgba(68, 114, 196, 0.12);
    --accent-gradient: linear-gradient(135deg, #4472C4 0%, #2B579A 100%);
    --orange: #ED7D31;
    --orange-gradient: linear-gradient(135deg, #ED7D31 0%, #C55A11 100%);
    --success: #70AD47;
    --success-bg: #EBF5E5;
    --warning: #FFC000;
    --warning-bg: #FFF9E6;
    --danger: #C00000;
    --danger-bg: #FEEBEB;
    --radius-sm: 6px;
    --radius: 10px;
    --radius-md: 14px;
    --radius-lg: 18px;
    --shadow-sm: 0 2px 4px rgba(0,0,0,0.03), 0 1px 2px rgba(0,0,0,0.02);
    --shadow: 0 6px 16px rgba(0,0,0,0.05), 0 2px 4px rgba(0,0,0,0.02);
    --shadow-md: 0 10px 28px rgba(68, 114, 196, 0.09), 0 4px 10px rgba(0,0,0,0.03);
    --shadow-lg: 0 18px 45px rgba(68, 114, 196, 0.12), 0 6px 16px rgba(0,0,0,0.04);
}

* { 
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; 
    box-sizing: border-box; 
}

/* Background & Core Theme */
.stApp { 
    background: var(--bg-primary) !important; 
    color: var(--text-primary); 
}
div[data-testid="stAppViewContainer"] { 
    background: var(--bg-primary) !important; 
}
section[data-testid="stSidebar"] {
    background: var(--bg-secondary) !important;
    border-right: 1px solid var(--border);
    box-shadow: 2px 0 12px rgba(0,0,0,0.03);
}

/* ========== ADVANCED KEYFRAME ANIMATIONS ========== */
@keyframes dashboardFadeUp {
    0% {
        opacity: 0;
        transform: translateY(22px);
    }
    100% {
        opacity: 1;
        transform: translateY(0);
    }
}

@keyframes cardScaleIn {
    0% {
        opacity: 0;
        transform: scale(0.94) translateY(12px);
    }
    100% {
        opacity: 1;
        transform: scale(1) translateY(0);
    }
}

@keyframes floatIcon {
    0%, 100% {
        transform: translateY(0) scale(1);
    }
    50% {
        transform: translateY(-4px) scale(1.06);
    }
}

@keyframes shimmerBar {
    0% {
        background-position: -200% 0;
    }
    100% {
        background-position: 200% 0;
    }
}

@keyframes pulseGlow {
    0%, 100% {
        box-shadow: 0 0 0 0 rgba(68, 114, 196, 0.35);
    }
    50% {
        box-shadow: 0 0 0 6px rgba(68, 114, 196, 0);
    }
}

@keyframes pulseLiveDot {
    0% {
        box-shadow: 0 0 0 0 rgba(112, 173, 71, 0.5);
    }
    70% {
        box-shadow: 0 0 0 7px rgba(112, 173, 71, 0);
    }
    100% {
        box-shadow: 0 0 0 0 rgba(112, 173, 71, 0);
    }
}

@keyframes numberPop {
    0% {
        transform: scale(0.92);
        opacity: 0.5;
    }
    60% {
        transform: scale(1.03);
    }
    100% {
        transform: scale(1);
        opacity: 1;
    }
}

/* ========== DASHBOARD HEADER ========== */
.dashboard-header {
    background: var(--bg-secondary);
    border: 1px solid var(--border);
    border-radius: var(--radius-md);
    padding: 1.25rem 1.65rem;
    margin-bottom: 1.25rem;
    box-shadow: var(--shadow);
    display: flex;
    justify-content: space-between;
    align-items: center;
    position: relative;
    overflow: hidden;
    animation: dashboardFadeUp 0.35s cubic-bezier(0.16, 1, 0.3, 1) forwards;
}

.dashboard-header::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    width: 5px;
    height: 100%;
    background: var(--accent-gradient);
}

.dashboard-title {
    font-size: 1.45rem;
    font-weight: 800;
    color: var(--text-primary);
    letter-spacing: -0.03em;
    margin: 0;
    display: flex;
    align-items: center;
    gap: 0.6rem;
}

.live-dot {
    width: 9px;
    height: 9px;
    background: var(--success);
    border-radius: 50%;
    display: inline-block;
    animation: pulseLiveDot 1.8s infinite;
}

.dashboard-meta {
    display: flex;
    gap: 0.65rem;
    align-items: center;
    flex-wrap: wrap;
}

.badge-tag {
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    padding: 0.3rem 0.75rem;
    border-radius: 9999px;
    font-size: 0.76rem;
    font-weight: 600;
    background: var(--bg-tertiary);
    color: var(--text-primary);
    border: 1px solid var(--border);
    transition: all 0.2s ease;
}

.badge-tag:hover {
    transform: translateY(-1px);
    box-shadow: var(--shadow-sm);
}

.badge-tag.domain {
    background: #FFF3E8;
    color: #C55A11;
    border-color: rgba(237, 125, 49, 0.3);
    font-weight: 700;
}

.badge-tag.rows {
    background: var(--accent-glow);
    color: var(--accent);
    border-color: rgba(68, 114, 196, 0.25);
    font-weight: 700;
}

/* ========== ANIMATED KPI CARDS ========== */
.kpi-card {
    background: var(--card-bg);
    border: 1px solid var(--border);
    border-radius: var(--radius-md);
    padding: 1.2rem 1.35rem;
    box-shadow: var(--shadow-sm);
    transition: transform 0.28s cubic-bezier(0.16, 1, 0.3, 1), box-shadow 0.28s ease, border-color 0.28s ease;
    animation: cardScaleIn 0.5s cubic-bezier(0.16, 1, 0.3, 1) forwards;
    opacity: 0;
    height: 100%;
    position: relative;
    overflow: hidden;
}

/* Top Accent Line with shimmer effect */
.kpi-card::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 3px;
    background: linear-gradient(90deg, var(--accent), var(--orange), var(--accent));
    background-size: 200% 100%;
    opacity: 0.75;
    transition: opacity 0.25s ease;
}

.kpi-card:hover {
    transform: translateY(-6px) scale(1.015);
    box-shadow: var(--shadow-md);
    border-color: var(--accent);
}

.kpi-card:hover::before {
    opacity: 1;
    animation: shimmerBar 2s linear infinite;
}

.kpi-header {
    display: flex;
    align-items: center;
    gap: 0.6rem;
    margin-bottom: 0.6rem;
}

.kpi-icon {
    font-size: 1.25rem;
    display: inline-block;
    transition: transform 0.3s ease;
}

.kpi-card:hover .kpi-icon {
    animation: floatIcon 1.2s ease-in-out infinite;
}

.kpi-title {
    font-size: 0.78rem;
    font-weight: 700;
    color: var(--text-secondary);
    text-transform: uppercase;
    letter-spacing: 0.05em;
}

.kpi-value {
    font-size: 1.75rem;
    font-weight: 900;
    color: var(--text-primary);
    letter-spacing: -0.03em;
    line-height: 1.15;
    margin-bottom: 0.45rem;
    animation: numberPop 0.6s cubic-bezier(0.16, 1, 0.3, 1) forwards;
}

.kpi-delta {
    font-size: 0.76rem;
    font-weight: 700;
    display: inline-flex;
    align-items: center;
    gap: 0.25rem;
    padding: 0.2rem 0.55rem;
    border-radius: var(--radius-sm);
    transition: transform 0.2s ease;
}

.kpi-delta.positive {
    background: var(--success-bg);
    color: var(--success);
    border: 1px solid rgba(112, 173, 71, 0.3);
}

.kpi-delta.negative {
    background: var(--danger-bg);
    color: var(--danger);
    border: 1px solid rgba(192, 0, 0, 0.2);
}

/* Staggered Animation Delays */
div[data-testid="column"]:nth-child(1) .kpi-card { animation-delay: 0.05s; }
div[data-testid="column"]:nth-child(2) .kpi-card { animation-delay: 0.10s; }
div[data-testid="column"]:nth-child(3) .kpi-card { animation-delay: 0.15s; }
div[data-testid="column"]:nth-child(4) .kpi-card { animation-delay: 0.20s; }
div[data-testid="column"]:nth-child(5) .kpi-card { animation-delay: 0.25s; }
div[data-testid="column"]:nth-child(6) .kpi-card { animation-delay: 0.30s; }

/* ========== ANIMATED CHART CARDS ========== */
.chart-card {
    background: var(--card-bg);
    border: 1px solid var(--border);
    border-radius: var(--radius-md);
    padding: 1.35rem;
    box-shadow: var(--shadow-sm);
    transition: transform 0.25s cubic-bezier(0.16, 1, 0.3, 1), box-shadow 0.25s ease;
    animation: dashboardFadeUp 0.5s cubic-bezier(0.16, 1, 0.3, 1) forwards;
    margin-bottom: 1.15rem;
    position: relative;
}

.chart-card:hover {
    transform: translateY(-3px);
    box-shadow: var(--shadow);
}

.chart-title {
    font-size: 0.98rem;
    font-weight: 800;
    color: var(--text-primary);
    margin-bottom: 0.85rem;
    display: flex;
    align-items: center;
    gap: 0.5rem;
    letter-spacing: -0.01em;
}

/* ========== FILTER BAR & CHIPS ========== */
.filter-bar {
    display: flex;
    align-items: center;
    gap: 0.6rem;
    padding: 0.75rem 1.15rem;
    background: var(--bg-secondary);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    margin-bottom: 1.25rem;
    flex-wrap: wrap;
    box-shadow: var(--shadow-sm);
    animation: dashboardFadeUp 0.3s ease-out forwards;
}

.filter-count {
    font-size: 0.78rem;
    font-weight: 800;
    color: var(--accent);
    background: var(--accent-glow);
    padding: 0.3rem 0.75rem;
    border-radius: var(--radius-sm);
    border: 1px solid rgba(68, 114, 196, 0.25);
    display: inline-flex;
    align-items: center;
    gap: 0.3rem;
}

.filter-chip {
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    background: #FFFFFF;
    color: var(--text-primary);
    padding: 0.25rem 0.65rem;
    border-radius: var(--radius-sm);
    font-size: 0.78rem;
    font-weight: 600;
    border: 1px solid var(--border);
    box-shadow: 0 1px 3px rgba(0,0,0,0.03);
    animation: numberPop 0.3s ease-out forwards;
}

/* ========== SLICERS (SIDEBAR) ========== */
.slicer-panel {
    background: var(--bg-secondary);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    margin-bottom: 0.75rem;
    overflow: hidden;
    box-shadow: var(--shadow-sm);
    transition: border-color 0.2s ease;
    animation: dashboardFadeUp 0.35s ease-out forwards;
}

.slicer-panel:hover {
    border-color: var(--accent-light);
}

.slicer-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0.6rem 0.9rem;
    background: var(--bg-tertiary);
    border-bottom: 1px solid var(--border);
}

.slicer-title {
    font-size: 0.74rem;
    font-weight: 800;
    color: var(--text-primary);
    text-transform: uppercase;
    letter-spacing: 0.06em;
}

.slicer-body {
    padding: 0.4rem 0.55rem;
    max-height: 210px;
    overflow-y: auto;
}

/* Button & Slicer feedback transitions */
.stButton > button {
    border-radius: var(--radius-sm) !important;
    font-weight: 600 !important;
    font-size: 0.84rem !important;
    transition: all 0.18s cubic-bezier(0.16, 1, 0.3, 1) !important;
    border: 1px solid var(--border) !important;
    background: var(--bg-secondary) !important;
    color: var(--text-primary) !important;
}

.stButton > button:hover {
    background: var(--bg-tertiary) !important;
    border-color: var(--accent) !important;
    color: var(--accent) !important;
    transform: translateY(-2px);
    box-shadow: var(--shadow-sm);
}

.stButton > button:active {
    transform: translateY(0);
}

/* ========== AI INSIGHTS & ANOMALIES ========== */
.section-header {
    margin: 1.75rem 0 0.85rem 0;
    display: flex;
    align-items: center;
    justify-content: space-between;
}

.section-title {
    font-size: 1.15rem;
    font-weight: 800;
    color: var(--text-primary);
    display: flex;
    align-items: center;
    gap: 0.45rem;
    letter-spacing: -0.02em;
}

.insight-list {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
    gap: 0.85rem;
}

.insight-card {
    background: var(--bg-secondary);
    border: 1px solid var(--border);
    border-left: 4px solid var(--accent);
    border-radius: var(--radius);
    padding: 0.95rem 1.25rem;
    box-shadow: var(--shadow-sm);
    transition: transform 0.25s cubic-bezier(0.16, 1, 0.3, 1), box-shadow 0.25s ease;
    animation: dashboardFadeUp 0.45s ease-out forwards;
}

.insight-card:hover {
    transform: translateY(-3px);
    box-shadow: var(--shadow-md);
}

.insight-text {
    font-size: 0.88rem;
    color: var(--text-primary);
    line-height: 1.55;
}

.alert-box {
    padding: 0.95rem 1.25rem;
    border-radius: var(--radius);
    margin-bottom: 0.65rem;
    font-size: 0.88rem;
    line-height: 1.5;
    border: 1px solid transparent;
    display: flex;
    align-items: center;
    gap: 0.65rem;
    animation: dashboardFadeUp 0.4s ease-out forwards;
    transition: transform 0.2s ease;
}

.alert-box:hover {
    transform: translateY(-2px);
}

.alert-box.warning {
    background: var(--warning-bg);
    border-color: rgba(255, 192, 0, 0.45);
    color: #926000;
}

.alert-box.success {
    background: var(--success-bg);
    border-color: rgba(112, 173, 71, 0.45);
    color: #356218;
}

/* ========== SIDEBAR BRANDING ========== */
.sidebar-brand {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    padding: 1.1rem 0.9rem;
    margin-bottom: 0.6rem;
}

.sidebar-logo {
    width: 36px;
    height: 36px;
    border-radius: var(--radius);
    background: linear-gradient(135deg, var(--accent), var(--orange));
    display: flex;
    align-items: center;
    justify-content: center;
    color: white;
    font-weight: 900;
    font-size: 1.05rem;
    box-shadow: 0 4px 12px rgba(68, 114, 196, 0.28);
    animation: pulseGlow 2.5s infinite;
}

.sidebar-title {
    font-size: 1.08rem;
    font-weight: 800;
    color: var(--text-primary);
    letter-spacing: -0.02em;
}

.sidebar-subtitle {
    font-size: 0.72rem;
    color: var(--text-muted);
    font-weight: 600;
}
</style>
"""


def get_animation_css(theme_mode: Any = False) -> str:
    """Returns the pure white/light enterprise animation CSS."""
    return ANIMATION_CSS
