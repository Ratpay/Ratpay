<template>
  <div class="ledger-view">
    <div class="page-header">
      <h1>Payment Ledger</h1>
      <button class="btn" @click="load" :disabled="loading">Refresh</button>
    </div>

    <div v-if="payments.length === 0 && !loading" class="empty">No payments recorded yet.</div>

    <table class="ledger-table" v-if="payments.length > 0">
      <thead>
        <tr>
          <th>Type</th><th>From</th><th>To</th>
          <th>Amount</th><th>Token</th>
          <th>Status</th><th>Memo</th><th>Time</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="p in payments" :key="p.id">
          <td><span class="type-badge">{{ p.payment_type }}</span></td>
          <td class="mono">{{ p.from_agent_id?.slice(0, 8) }}...</td>
          <td class="mono">{{ p.to_agent_id?.slice(0, 8) }}...</td>
          <td class="amount">◎{{ p.sol?.toFixed(6) }}</td>
          <td>{{ p.token }}</td>
          <td><span class="status-badge" :class="p.status">{{ p.status }}</span></td>
          <td class="memo">{{ p.memo || "—" }}</td>
          <td class="time">{{ formatTime(p.created_at) }}</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { getLedger } from "@/api/payment.js";

const payments = ref([]);
const loading = ref(false);

const formatTime = (iso) => { try { return new Date(iso).toLocaleTimeString(); } catch { return ""; } };

async function load() {
  loading.value = true;
  try { payments.value = (await getLedger(100)).data.payments; }
  catch {} finally { loading.value = false; }
}

onMounted(load);
</script>

<style scoped>
.ledger-view { display: flex; flex-direction: column; gap: 20px; }
.page-header { display: flex; justify-content: space-between; align-items: center; }
.page-header h1 { font-size: 18px; color: var(--accent); }
.btn { background: var(--surface); border: 1px solid var(--border); color: var(--muted); padding: 7px 16px; border-radius: 6px; cursor: pointer; font-family: var(--font); font-size: 12px; }
.btn:hover { border-color: var(--accent); color: var(--accent); }
.empty { color: var(--muted); text-align: center; padding: 60px 0; }
.ledger-table { width: 100%; border-collapse: collapse; font-size: 12px; }
.ledger-table th { text-align: left; color: var(--muted); font-size: 10px; text-transform: uppercase; letter-spacing: 0.5px; padding: 8px 12px; border-bottom: 1px solid var(--border); }
.ledger-table td { padding: 8px 12px; border-bottom: 1px solid var(--border); }
.mono { font-size: 11px; color: var(--muted); }
.amount { color: var(--accent); }
.memo { color: var(--muted); max-width: 140px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.time { color: var(--muted); font-size: 11px; }
.type-badge { font-size: 10px; text-transform: uppercase; color: var(--accent2); }
.status-badge { font-size: 10px; padding: 2px 6px; border-radius: 3px; }
.status-badge.confirmed { background: rgba(20,241,149,0.1); color: var(--received); }
.status-badge.failed { background: rgba(244,63,94,0.1); color: var(--sent); }
.status-badge.pending { background: rgba(245,158,11,0.1); color: var(--pending); }
</style>
