<template>
  <div class="dashboard">
    <div class="page-header">
      <div>
        <h1>Payment Dashboard</h1>
        <p class="subtitle">Programmable payment infrastructure for AI agents</p>
      </div>
      <button class="btn" @click="loadAll" :disabled="loading">{{ loading ? "Loading..." : "Refresh" }}</button>
    </div>

    <div class="stats-row">
      <div class="stat-card">
        <div class="stat-label">Total Agents</div>
        <div class="stat-value accent">{{ stats.agents }}</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">Payments</div>
        <div class="stat-value">{{ stats.payments }}</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">Volume</div>
        <div class="stat-value accent">◎{{ stats.volume_sol.toFixed(4) }}</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">Active Streams</div>
        <div class="stat-value">{{ stats.active_streams }}</div>
      </div>
    </div>

    <div class="grid-2">
      <div class="panel">
        <div class="panel-header">
          <h2>LLM Payment Router</h2>
          <span class="badge">AI</span>
        </div>
        <p class="panel-desc">Describe a payment in natural language. Ratpay routes it automatically.</p>
        <textarea
          v-model="routeIntent"
          class="intent-input"
          placeholder="e.g. pay researcher agent 0.05 SOL for completing the data analysis task"
          rows="3"
        ></textarea>
        <button class="btn btn-accent" @click="runRoute" :disabled="routing">
          {{ routing ? "Routing..." : "Route Payment" }}
        </button>
        <div v-if="routeResult" class="route-result">
          <div class="route-row"><span class="rlabel">Action</span><span class="rval">{{ routeResult.action }}</span></div>
          <div class="route-row"><span class="rlabel">From</span><span class="rval">{{ routeResult.from_agent }}</span></div>
          <div class="route-row"><span class="rlabel">To</span><span class="rval">{{ routeResult.to_agent }}</span></div>
          <div class="route-row"><span class="rlabel">Amount</span><span class="rval accent">◎{{ routeResult.amount_sol }}</span></div>
          <div class="route-row"><span class="rlabel">Confidence</span><span class="rval">{{ (routeResult.confidence * 100).toFixed(0) }}%</span></div>
          <div class="route-reason">{{ routeResult.reason }}</div>
        </div>
      </div>

      <div class="panel">
        <div class="panel-header"><h2>Recent Payments</h2></div>
        <div v-if="recentPayments.length === 0" class="empty">No payments yet</div>
        <div v-for="p in recentPayments" :key="p.id" class="payment-row">
          <span class="p-type" :class="p.payment_type">{{ p.payment_type }}</span>
          <span class="p-amount" :class="p.status">◎{{ p.sol?.toFixed(6) }}</span>
          <span class="p-status" :class="p.status">{{ p.status }}</span>
          <span class="p-time">{{ formatTime(p.created_at) }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from "vue";
import { listAgents } from "@/api/agent.js";
import { getLedger, getStreams } from "@/api/payment.js";
import { routePayment } from "@/api/agent.js";

const loading = ref(false);
const routing = ref(false);
const routeIntent = ref("");
const routeResult = ref(null);
const recentPayments = ref([]);
const stats = reactive({ agents: 0, payments: 0, volume_sol: 0, active_streams: 0 });

async function loadAll() {
  loading.value = true;
  try {
    const [agentsRes, ledgerRes, streamsRes] = await Promise.all([
      listAgents(), getLedger(10), getStreams(),
    ]);
    stats.agents = agentsRes.data.total;
    recentPayments.value = ledgerRes.data.payments;
    stats.payments = ledgerRes.data.total;
    stats.volume_sol = ledgerRes.data.payments.reduce((s, p) => s + (p.sol || 0), 0);
    stats.active_streams = streamsRes.data.streams.filter(s => s.status === "active").length;
  } catch (e) {
    console.error(e);
  } finally {
    loading.value = false;
  }
}

async function runRoute() {
  if (!routeIntent.value.trim()) return;
  routing.value = true;
  routeResult.value = null;
  try {
    const res = await routePayment(routeIntent.value);
    routeResult.value = res.data;
  } catch (e) {
    routeResult.value = { action: "error", reason: e.response?.data?.error || e.message };
  } finally {
    routing.value = false;
  }
}

const formatTime = (iso) => { try { return new Date(iso).toLocaleTimeString(); } catch { return ""; } };
onMounted(loadAll);
</script>

<style scoped>
.dashboard { display: flex; flex-direction: column; gap: 24px; }
.page-header { display: flex; justify-content: space-between; align-items: flex-start; }
.page-header h1 { font-size: 18px; color: var(--accent); }
.subtitle { color: var(--muted); font-size: 11px; margin-top: 2px; }

.stats-row { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; }
.stat-card {
  background: var(--surface); border: 1px solid var(--border);
  border-radius: 8px; padding: 16px;
}
.stat-label { font-size: 11px; color: var(--muted); text-transform: uppercase; letter-spacing: 0.5px; }
.stat-value { font-size: 22px; font-weight: 700; margin-top: 4px; }
.accent { color: var(--accent); }

.grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.panel { background: var(--surface); border: 1px solid var(--border); border-radius: 8px; padding: 20px; display: flex; flex-direction: column; gap: 12px; }
.panel-header { display: flex; align-items: center; gap: 10px; }
.panel-header h2 { font-size: 14px; }
.badge { background: rgba(153,69,255,0.2); color: var(--accent2); font-size: 10px; padding: 2px 8px; border-radius: 4px; }
.panel-desc { font-size: 11px; color: var(--muted); }

.intent-input {
  background: var(--bg); border: 1px solid var(--border); color: var(--text);
  font-family: var(--font); font-size: 12px; padding: 10px; border-radius: 6px;
  resize: vertical; width: 100%;
}

.btn {
  background: var(--surface); border: 1px solid var(--border); color: var(--muted);
  padding: 7px 16px; border-radius: 6px; cursor: pointer; font-family: var(--font);
  font-size: 12px; transition: all 0.2s;
}
.btn:hover { border-color: var(--accent); color: var(--accent); }
.btn:disabled { opacity: 0.4; cursor: not-allowed; }
.btn-accent { background: var(--accent); border-color: var(--accent); color: #000; font-weight: 700; }
.btn-accent:hover { opacity: 0.85; }

.route-result { display: flex; flex-direction: column; gap: 4px; background: var(--bg); border: 1px solid var(--border); border-radius: 6px; padding: 12px; }
.route-row { display: flex; gap: 12px; font-size: 12px; }
.rlabel { color: var(--muted); min-width: 80px; }
.rval { color: var(--text); }
.route-reason { font-size: 11px; color: var(--muted); margin-top: 6px; border-top: 1px solid var(--border); padding-top: 6px; }

.empty { color: var(--muted); font-size: 12px; padding: 20px 0; text-align: center; }

.payment-row { display: flex; gap: 10px; align-items: center; font-size: 11px; padding: 6px 0; border-bottom: 1px solid var(--border); }
.p-type { text-transform: uppercase; font-size: 10px; color: var(--muted); min-width: 60px; }
.p-amount { color: var(--text); min-width: 90px; }
.p-status { font-size: 10px; min-width: 70px; }
.p-status.confirmed { color: var(--received); }
.p-status.failed { color: var(--sent); }
.p-status.pending { color: var(--pending); }
.p-time { color: var(--muted); margin-left: auto; }
</style>
