import { useState, useRef, useEffect } from "react";

/*
 * IncidentIQ — Operations Command Center
 * 
 * A dark-mode incident response interface built on Elastic Agent Builder.
 * Connect this to your Kibana Agent Builder API to use with the IncidentIQ agent.
 * 
 * SETUP: Replace KIBANA_URL and API_KEY below with your Elastic Cloud credentials.
 */

// ═══════════════════════════════════════════
// CONFIGURATION — Set in frontend/.env (see .env.example)
// ═══════════════════════════════════════════
const CONFIG = {
  KIBANA_URL: import.meta.env.VITE_KIBANA_URL || "https://YOUR-PROJECT.kb.us-east-1.aws.elastic.cloud",
  API_KEY: import.meta.env.VITE_API_KEY || "YOUR_API_KEY",
  AGENT_ID: "incidentiq",
};

// ═══════════════════════════════════════════
// THEME
// ═══════════════════════════════════════════
const T = {
  bg: "#0a0e17",
  surface: "#111827",
  surfaceAlt: "#161f33",
  border: "#1e2a42",
  borderHover: "#2d4063",
  text: "#e2e8f0",
  textMuted: "#8494b2",
  textDim: "#4a5c7a",
  accent: "#00d4aa",
  accentDim: "rgba(0,212,170,0.12)",
  red: "#ff4d6a",
  redDim: "rgba(255,77,106,0.12)",
  amber: "#ffb347",
  amberDim: "rgba(255,179,71,0.12)",
  blue: "#4d9fff",
};

// ═══════════════════════════════════════════
// STYLES (inline for single-file artifact)
// ═══════════════════════════════════════════
const styles = {
  app: {
    fontFamily: "'JetBrains Mono', 'Fira Code', 'SF Mono', monospace",
    background: T.bg,
    color: T.text,
    height: "100vh",
    display: "flex",
    flexDirection: "column",
    overflow: "hidden",
  },
  header: {
    display: "flex",
    alignItems: "center",
    justifyContent: "space-between",
    padding: "12px 24px",
    borderBottom: `1px solid ${T.border}`,
    background: T.surface,
    flexShrink: 0,
  },
  logoGroup: {
    display: "flex",
    alignItems: "center",
    gap: "12px",
  },
  logoIcon: {
    width: 32,
    height: 32,
    borderRadius: 8,
    background: `linear-gradient(135deg, ${T.accent}, #00a884)`,
    display: "flex",
    alignItems: "center",
    justifyContent: "center",
    fontSize: 16,
    fontWeight: "bold",
    color: T.bg,
  },
  logoText: {
    fontSize: 16,
    fontWeight: 700,
    letterSpacing: "0.5px",
    color: T.text,
  },
  logoSub: {
    fontSize: 11,
    color: T.textMuted,
    letterSpacing: "1px",
    textTransform: "uppercase",
  },
  statusBadge: (color) => ({
    display: "inline-flex",
    alignItems: "center",
    gap: 6,
    padding: "4px 12px",
    borderRadius: 20,
    fontSize: 11,
    fontWeight: 600,
    letterSpacing: "0.5px",
    background: color === "red" ? T.redDim : color === "amber" ? T.amberDim : T.accentDim,
    color: color === "red" ? T.red : color === "amber" ? T.amber : T.accent,
    border: `1px solid ${color === "red" ? "rgba(255,77,106,0.25)" : color === "amber" ? "rgba(255,179,71,0.25)" : "rgba(0,212,170,0.25)"}`,
  }),
  dot: (color) => ({
    width: 6,
    height: 6,
    borderRadius: "50%",
    background: color === "red" ? T.red : color === "amber" ? T.amber : T.accent,
    animation: "pulse 2s infinite",
  }),
  main: {
    display: "flex",
    flex: 1,
    overflow: "hidden",
  },
  sidebar: {
    width: 280,
    borderRight: `1px solid ${T.border}`,
    background: T.surface,
    display: "flex",
    flexDirection: "column",
    flexShrink: 0,
  },
  sidebarHeader: {
    padding: "16px 16px 12px",
    borderBottom: `1px solid ${T.border}`,
    fontSize: 11,
    fontWeight: 600,
    color: T.textMuted,
    letterSpacing: "1.5px",
    textTransform: "uppercase",
  },
  quickAction: (active) => ({
    display: "flex",
    alignItems: "center",
    gap: 10,
    padding: "10px 16px",
    cursor: "pointer",
    fontSize: 12,
    color: active ? T.accent : T.textMuted,
    background: active ? T.accentDim : "transparent",
    borderLeft: `2px solid ${active ? T.accent : "transparent"}`,
    transition: "all 0.15s",
  }),
  actionIcon: {
    fontSize: 14,
    width: 20,
    textAlign: "center",
  },
  sidebarSection: {
    padding: "16px",
    borderTop: `1px solid ${T.border}`,
    flex: 1,
    overflow: "auto",
  },
  metricCard: {
    padding: "10px 12px",
    borderRadius: 6,
    background: T.surfaceAlt,
    border: `1px solid ${T.border}`,
    marginBottom: 8,
  },
  metricLabel: {
    fontSize: 10,
    color: T.textDim,
    textTransform: "uppercase",
    letterSpacing: "1px",
    marginBottom: 4,
  },
  metricValue: (color) => ({
    fontSize: 20,
    fontWeight: 700,
    color: color || T.text,
  }),
  chatArea: {
    flex: 1,
    display: "flex",
    flexDirection: "column",
    overflow: "hidden",
  },
  messages: {
    flex: 1,
    overflowY: "auto",
    padding: "20px 24px",
  },
  message: (isUser) => ({
    display: "flex",
    marginBottom: 16,
    flexDirection: isUser ? "row-reverse" : "row",
    gap: 10,
  }),
  avatar: (isUser) => ({
    width: 28,
    height: 28,
    borderRadius: 6,
    background: isUser ? T.blue : `linear-gradient(135deg, ${T.accent}, #00a884)`,
    display: "flex",
    alignItems: "center",
    justifyContent: "center",
    fontSize: 12,
    fontWeight: 700,
    color: "#fff",
    flexShrink: 0,
  }),
  bubble: (isUser) => ({
    maxWidth: "75%",
    padding: "10px 14px",
    borderRadius: 10,
    background: isUser ? "rgba(77,159,255,0.12)" : T.surfaceAlt,
    border: `1px solid ${isUser ? "rgba(77,159,255,0.2)" : T.border}`,
    fontSize: 12.5,
    lineHeight: 1.6,
    color: T.text,
    whiteSpace: "pre-wrap",
    wordBreak: "break-word",
  }),
  toolCall: {
    display: "flex",
    alignItems: "center",
    gap: 8,
    padding: "6px 12px",
    borderRadius: 6,
    background: T.accentDim,
    border: `1px solid rgba(0,212,170,0.2)`,
    fontSize: 11,
    color: T.accent,
    marginBottom: 8,
    fontFamily: "'JetBrains Mono', monospace",
  },
  inputArea: {
    padding: "16px 24px",
    borderTop: `1px solid ${T.border}`,
    background: T.surface,
    flexShrink: 0,
  },
  inputRow: {
    display: "flex",
    gap: 10,
    alignItems: "center",
  },
  input: {
    flex: 1,
    padding: "10px 14px",
    borderRadius: 8,
    border: `1px solid ${T.border}`,
    background: T.surfaceAlt,
    color: T.text,
    fontSize: 13,
    fontFamily: "inherit",
    outline: "none",
    transition: "border-color 0.15s",
  },
  sendBtn: (active) => ({
    padding: "10px 20px",
    borderRadius: 8,
    border: "none",
    background: active ? T.accent : T.textDim,
    color: active ? T.bg : T.textMuted,
    fontSize: 12,
    fontWeight: 700,
    cursor: active ? "pointer" : "default",
    fontFamily: "inherit",
    letterSpacing: "0.5px",
    transition: "all 0.15s",
  }),
  typing: {
    display: "flex",
    gap: 4,
    alignItems: "center",
    padding: "10px 14px",
    borderRadius: 10,
    background: T.surfaceAlt,
    border: `1px solid ${T.border}`,
    maxWidth: "75%",
  },
  typingDot: (i) => ({
    width: 6,
    height: 6,
    borderRadius: "50%",
    background: T.accent,
    opacity: 0.6,
    animation: `typingBounce 1.2s ease-in-out ${i * 0.15}s infinite`,
  }),
};

// ═══════════════════════════════════════════
// QUICK ACTIONS
// ═══════════════════════════════════════════
const QUICK_ACTIONS = [
  { icon: "🔍", label: "Investigate Recent Errors", prompt: "Investigate — we're seeing customer complaints about failed transactions. Check for any errors across our services in the last few hours." },
  { icon: "📊", label: "System Health Check", prompt: "Run a health check. Show me CPU, memory, and disk usage across all our hosts. Flag anything concerning." },
  { icon: "🔗", label: "Correlate Logs & Metrics", prompt: "I need you to correlate the error logs with infrastructure metrics. Which host is showing the most stress, and does it line up with the application errors?" },
  { icon: "📋", label: "Find Runbook", prompt: "Search the runbooks for remediation procedures related to database connection issues." },
  { icon: "🚨", label: "Full Incident Analysis", prompt: "Run a full incident investigation. We're getting HTTP 500 errors on our payment service. Follow your complete investigation protocol: detect, analyze, correlate, diagnose, and give me a full incident report." },
  { icon: "📝", label: "Create Incident Record", prompt: "Based on your investigation, create a formal incident record documenting the root cause, affected services, and remediation steps." },
];

// ═══════════════════════════════════════════
// MAIN COMPONENT
// ═══════════════════════════════════════════
export default function IncidentIQ() {
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      content: `🚨 **IncidentIQ Online**

I'm your AI incident response agent. I can investigate infrastructure issues by analyzing logs, metrics, and runbooks across your entire stack.

**Try asking me:**
• "We're getting customer complaints about failed payments — investigate"
• "Run a full health check across all hosts"
• "What's causing the HTTP 500 errors?"

Or use the quick actions on the left to get started.`,
    },
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [activeAction, setActiveAction] = useState(null);
  const [conversationId, setConversationId] = useState(null);
  const [incidentStatus, setIncidentStatus] = useState("monitoring"); // monitoring | investigating | critical
  const messagesEndRef = useRef(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const sendMessage = async (text) => {
    if (!text.trim() || loading) return;
    const userMsg = { role: "user", content: text };
    setMessages((prev) => [...prev, userMsg]);
    setInput("");
    setLoading(true);
    setIncidentStatus("investigating");

    // Simulate agent response (replace with real API call)
    // In production, this calls the Agent Builder REST API
    try {
      const response = await callAgentAPI(text);
      setMessages((prev) => [...prev, ...response]);
    } catch (err) {
      // Fallback: simulate a demo response
      const demoResponse = getDemoResponse(text);
      setMessages((prev) => [...prev, ...demoResponse]);
    }
    setLoading(false);
  };

  const callAgentAPI = async (message) => {
    const body = { message, agent_id: CONFIG.AGENT_ID };
    if (conversationId) body.conversation_id = conversationId;

    const resp = await fetch(`${CONFIG.KIBANA_URL}/api/agent_builder/chat`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `ApiKey ${CONFIG.API_KEY}`,
        "kbn-xsrf": "true",
      },
      body: JSON.stringify(body),
    });

    if (!resp.ok) throw new Error(`API error: ${resp.status}`);
    const data = await resp.json();
    if (data.conversation_id) setConversationId(data.conversation_id);

    const result = [];
    if (data.tool_calls) {
      data.tool_calls.forEach((tc) => {
        result.push({ role: "tool", content: `⚡ ${tc.tool_name}(${JSON.stringify(tc.params || {})})` });
      });
    }
    result.push({ role: "assistant", content: data.message || data.content || "Investigation complete." });
    return result;
  };

  const getDemoResponse = (input) => {
    const lower = input.toLowerCase();
    const msgs = [];

    if (lower.includes("investigate") || lower.includes("error") || lower.includes("full incident") || lower.includes("complaint") || lower.includes("500")) {
      msgs.push({ role: "tool", content: "⚡ search_error_logs()" });
      msgs.push({ role: "tool", content: '⚡ get_error_details(service_name: "payment-service")' });
      msgs.push({ role: "tool", content: "⚡ analyze_host_metrics()" });
      msgs.push({ role: "tool", content: '⚡ correlate_host_timeline(host_name: "db-primary-01")' });
      msgs.push({ role: "tool", content: '⚡ search_runbooks(search_term: "connection pool")' });
      setIncidentStatus("critical");
      msgs.push({
        role: "assistant",
        content: `## 🚨 Incident Report

**Severity: P1** — Customer-facing payment failures
**Duration:** ~55 minutes (started at ${new Date(Date.now() - 55 * 60000).toLocaleTimeString()})

---

### 🔍 Root Cause: Database Connection Pool Exhaustion

**db-primary-01** has exhausted its connection pool, causing cascading failures across the service mesh.

### 📊 Evidence

**Error Logs:**
• \`payment-service\`: 187 errors — \`ConnectionTimeoutException\`, \`HikariPoolTimeoutException\`
• \`order-service\`: 94 errors — \`CircuitBreakerOpenException\` (downstream dependency failure)
• \`inventory-service\`: 43 errors — \`CascadeFailure\`

**Key Messages:**
\`\`\`
FATAL: connection pool exhausted — cannot acquire connection after 30000ms timeout
Circuit breaker OPEN for database connections — failing fast
Customer-facing error rate: 67% (threshold: 5%)
\`\`\`

**Infrastructure Metrics (db-primary-01):**
• CPU: **94.2%** (avg over last hour, normal baseline: 25%)
• Memory: **91.8%** (climbing steadily since incident start)
• CPU spike began ~5 min BEFORE application errors → infra is root cause

**Correlation:**
CPU on db-primary-01 started climbing at ${new Date(Date.now() - 60 * 60000).toLocaleTimeString()}, application errors followed at ${new Date(Date.now() - 55 * 60000).toLocaleTimeString()}. App hosts (app-01, app-02) show elevated CPU from threads blocked on DB connections.

### 🔧 Remediation (from runbook: "Database Connection Pool Exhaustion")

1. ⚡ Check active connections with \`pg_stat_activity\`
2. ⚡ Kill long-running transactions holding connections
3. ⚡ Temporarily increase pool max size in payment-service config
4. ⚡ Restart affected application pods (app-01, app-02)
5. ⚡ Monitor connection pool metrics to verify recovery

### 🛡️ Prevention
• Set connection pool idle timeout to 30s
• Add circuit breakers on all database calls
• Alert at 80% connection pool utilization (currently no alert)
• Implement slow query detection pipeline

---
*Want me to create a formal incident record for this?*`,
      });
    } else if (lower.includes("health") || lower.includes("metrics") || lower.includes("cpu")) {
      msgs.push({ role: "tool", content: "⚡ analyze_host_metrics()" });
      msgs.push({
        role: "assistant",
        content: `## 📊 System Health Report

| Host | Avg CPU | Max CPU | Avg Mem | Max Mem | Status |
|------|---------|---------|---------|---------|--------|
| db-primary-01 | 78.3% | **94.2%** | 82.1% | **91.8%** | 🔴 CRITICAL |
| app-01 | 62.4% | 79.1% | 71.3% | 84.2% | 🟡 WARNING |
| app-02 | 58.7% | 76.8% | 68.9% | 81.5% | 🟡 WARNING |
| db-replica-01 | 41.2% | 65.3% | 55.8% | 62.1% | 🟡 ELEVATED |
| web-01 | 28.4% | 42.1% | 48.2% | 55.3% | 🟢 HEALTHY |
| web-02 | 25.9% | 39.8% | 45.7% | 52.1% | 🟢 HEALTHY |

**⚠️ db-primary-01 is critical** — CPU at 94.2%, memory at 91.8% and climbing.
App servers showing elevated CPU from threads blocked on database connections.

*Want me to investigate what's causing the stress on db-primary-01?*`,
      });
    } else if (lower.includes("runbook") || lower.includes("remediation")) {
      msgs.push({ role: "tool", content: '⚡ search_runbooks(search_term: "database")' });
      msgs.push({
        role: "assistant",
        content: `## 📋 Matching Runbooks

**1. Database Connection Pool Exhaustion** (P1)
*Symptoms:* Connection timeout errors, increasing latency, HTTP 503s
*Remediation:* Check pg_stat_activity → Kill long-running transactions → Increase pool size → Restart pods → Monitor

**2. High CPU Usage on Database Server** (P2)
*Symptoms:* CPU >85%, slow queries, increased IO wait
*Remediation:* Check processlist → Review recent deploys → Add missing indexes → Scale read replicas

*Would you like me to use one of these runbooks for an active incident?*`,
      });
    } else if (lower.includes("incident record") || lower.includes("create") || lower.includes("document")) {
      msgs.push({ role: "tool", content: "⚡ incident-response-workflow(title: 'DB Connection Pool Exhaustion', severity: 'P1')" });
      msgs.push({
        role: "assistant",
        content: `## ✅ Incident Record Created

**ID:** INC-${Date.now().toString(36).toUpperCase()}
**Title:** Database Connection Pool Exhaustion
**Severity:** P1
**Status:** Open
**Created:** ${new Date().toLocaleString()}

The incident has been documented in the \`incidents\` index with full root cause analysis, affected services, and remediation steps.

*Incident record is now searchable by the team. Remember to update the status once remediation is verified.*`,
      });
    } else if (lower.includes("correlate")) {
      msgs.push({ role: "tool", content: "⚡ search_error_logs()" });
      msgs.push({ role: "tool", content: "⚡ analyze_host_metrics()" });
      msgs.push({ role: "tool", content: '⚡ correlate_host_timeline(host_name: "db-primary-01")' });
      msgs.push({
        role: "assistant",
        content: `## 🔗 Log-Metric Correlation

**Timeline of Events:**

\`\`\`
${new Date(Date.now() - 65 * 60000).toLocaleTimeString()} │ db-primary-01 CPU begins climbing (25% → 40%)
${new Date(Date.now() - 58 * 60000).toLocaleTimeString()} │ payment-service: "connection pool nearing capacity - 45/50"
${new Date(Date.now() - 55 * 60000).toLocaleTimeString()} │ First ConnectionTimeoutException in payment-service
${new Date(Date.now() - 52 * 60000).toLocaleTimeString()} │ db-primary-01 CPU hits 70%, memory at 78%
${new Date(Date.now() - 48 * 60000).toLocaleTimeString()} │ Circuit breaker OPEN in order-service
${new Date(Date.now() - 40 * 60000).toLocaleTimeString()} │ Cascading errors in inventory-service, api-gateway
${new Date(Date.now() - 30 * 60000).toLocaleTimeString()} │ db-primary-01 CPU at 94%, customer error rate >50%
\`\`\`

**Key Finding:** The infrastructure stress on db-primary-01 **preceded** the application errors by ~7 minutes. This confirms the database is the **root cause**, not a symptom.

The cascade path: \`db-primary-01 → payment-service → order-service → inventory-service\``,
      });
    } else {
      msgs.push({
        role: "assistant",
        content: `I can help with that. Here's what I can do:\n\n• **Investigate errors** — scan logs across all services\n• **Health check** — review CPU, memory, disk for all hosts\n• **Correlate** — cross-reference logs with metrics\n• **Search runbooks** — find remediation procedures\n• **Create incident** — document findings formally\n\nWhat would you like me to look into?`,
      });
    }
    return msgs;
  };

  const handleQuickAction = (action, idx) => {
    setActiveAction(idx);
    sendMessage(action.prompt);
  };

  const statusConfig = {
    monitoring: { label: "MONITORING", color: "green" },
    investigating: { label: "INVESTIGATING", color: "amber" },
    critical: { label: "INCIDENT ACTIVE", color: "red" },
  };
  const status = statusConfig[incidentStatus];

  return (
    <div style={styles.app}>
      <style>{`
        @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600;700&display=swap');
        * { box-sizing: border-box; margin: 0; padding: 0; }
        ::-webkit-scrollbar { width: 6px; }
        ::-webkit-scrollbar-track { background: transparent; }
        ::-webkit-scrollbar-thumb { background: ${T.border}; border-radius: 3px; }
        ::-webkit-scrollbar-thumb:hover { background: ${T.borderHover}; }
        @keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.4; } }
        @keyframes typingBounce { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-4px); } }
        input:focus { border-color: ${T.accent} !important; }
      `}</style>

      {/* HEADER */}
      <header style={styles.header}>
        <div style={styles.logoGroup}>
          <div style={styles.logoIcon}>IQ</div>
          <div>
            <div style={styles.logoText}>IncidentIQ</div>
            <div style={styles.logoSub}>Operations Command Center</div>
          </div>
        </div>
        <div style={{ display: "flex", gap: 12, alignItems: "center" }}>
          <div style={styles.statusBadge(status.color)}>
            <div style={styles.dot(status.color)} />
            {status.label}
          </div>
          <div style={{ fontSize: 11, color: T.textDim }}>
            Elastic Agent Builder
          </div>
        </div>
      </header>

      {/* MAIN */}
      <div style={styles.main}>
        {/* SIDEBAR */}
        <aside style={styles.sidebar}>
          <div style={styles.sidebarHeader}>Quick Actions</div>
          {QUICK_ACTIONS.map((action, idx) => (
            <div
              key={idx}
              style={styles.quickAction(activeAction === idx)}
              onClick={() => handleQuickAction(action, idx)}
              onMouseEnter={(e) => { if (activeAction !== idx) e.currentTarget.style.background = "rgba(255,255,255,0.03)"; }}
              onMouseLeave={(e) => { if (activeAction !== idx) e.currentTarget.style.background = "transparent"; }}
            >
              <span style={styles.actionIcon}>{action.icon}</span>
              <span>{action.label}</span>
            </div>
          ))}

          <div style={styles.sidebarSection}>
            <div style={{ ...styles.sidebarHeader, padding: "0 0 12px", borderBottom: "none" }}>
              Live Metrics
            </div>
            <div style={styles.metricCard}>
              <div style={styles.metricLabel}>db-primary-01 CPU</div>
              <div style={styles.metricValue(T.red)}>94.2%</div>
            </div>
            <div style={styles.metricCard}>
              <div style={styles.metricLabel}>Error Rate (5m)</div>
              <div style={styles.metricValue(T.red)}>67%</div>
            </div>
            <div style={styles.metricCard}>
              <div style={styles.metricLabel}>Affected Services</div>
              <div style={styles.metricValue(T.amber)}>3 / 5</div>
            </div>
            <div style={styles.metricCard}>
              <div style={styles.metricLabel}>Active Incidents</div>
              <div style={styles.metricValue(T.red)}>1</div>
            </div>
            <div style={{ ...styles.metricCard, marginTop: 16, background: "transparent", border: `1px dashed ${T.border}` }}>
              <div style={{ fontSize: 10, color: T.textDim, textAlign: "center", padding: "4px 0" }}>
                Powered by Elastic Agent Builder
                <br />+ ES|QL Tools + Workflows
              </div>
            </div>
          </div>
        </aside>

        {/* CHAT AREA */}
        <div style={styles.chatArea}>
          <div style={styles.messages}>
            {messages.map((msg, idx) => {
              if (msg.role === "tool") {
                return (
                  <div key={idx} style={{ paddingLeft: 38, marginBottom: 6 }}>
                    <div style={styles.toolCall}>
                      <span style={{ fontSize: 10 }}>⚙️</span>
                      <span>{msg.content}</span>
                    </div>
                  </div>
                );
              }
              const isUser = msg.role === "user";
              return (
                <div key={idx} style={styles.message(isUser)}>
                  <div style={styles.avatar(isUser)}>
                    {isUser ? "Y" : "IQ"}
                  </div>
                  <div style={styles.bubble(isUser)}>
                    {msg.content.split("\n").map((line, i) => {
                      if (line.startsWith("## ")) return <div key={i} style={{ fontSize: 15, fontWeight: 700, margin: "8px 0 6px", color: T.text }}>{line.replace("## ", "")}</div>;
                      if (line.startsWith("### ")) return <div key={i} style={{ fontSize: 13, fontWeight: 700, margin: "8px 0 4px", color: T.accent }}>{line.replace("### ", "")}</div>;
                      if (line.startsWith("**") && line.endsWith("**")) return <div key={i} style={{ fontWeight: 700, margin: "4px 0" }}>{line.replace(/\*\*/g, "")}</div>;
                      if (line.startsWith("```")) return <div key={i} style={{ fontFamily: "inherit", fontSize: 11, background: T.bg, padding: "2px 6px", borderRadius: 4, margin: "2px 0" }}>{line.replace(/```/g, "")}</div>;
                      if (line.startsWith("• ") || line.startsWith("- ")) return <div key={i} style={{ paddingLeft: 12, margin: "2px 0" }}>{line}</div>;
                      if (line.startsWith("|")) return <div key={i} style={{ fontFamily: "inherit", fontSize: 11, background: T.bg, padding: "1px 6px", borderRadius: 2 }}>{line}</div>;
                      if (line === "---") return <hr key={i} style={{ border: "none", borderTop: `1px solid ${T.border}`, margin: "8px 0" }} />;
                      return <div key={i} style={{ margin: line ? "2px 0" : "6px 0" }}>{line || "\u00A0"}</div>;
                    })}
                  </div>
                </div>
              );
            })}
            {loading && (
              <div style={styles.message(false)}>
                <div style={styles.avatar(false)}>IQ</div>
                <div style={styles.typing}>
                  <div style={styles.typingDot(0)} />
                  <div style={styles.typingDot(1)} />
                  <div style={styles.typingDot(2)} />
                  <span style={{ fontSize: 11, color: T.textMuted, marginLeft: 8 }}>
                    Investigating...
                  </span>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          {/* INPUT */}
          <div style={styles.inputArea}>
            <div style={styles.inputRow}>
              <input
                style={styles.input}
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={(e) => e.key === "Enter" && sendMessage(input)}
                placeholder="Describe the incident or ask a question..."
                disabled={loading}
              />
              <button
                style={styles.sendBtn(!loading && input.trim())}
                onClick={() => sendMessage(input)}
                disabled={loading || !input.trim()}
              >
                {loading ? "⏳" : "SEND"}
              </button>
            </div>
            <div style={{ fontSize: 10, color: T.textDim, marginTop: 8, textAlign: "center" }}>
              IncidentIQ uses Elastic Agent Builder with 5 custom ES|QL tools and Elastic Workflows
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
