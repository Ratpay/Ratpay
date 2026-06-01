<template>
  <div class="streams-view">
    <div class="page-header">
      <h1>Payment Streams</h1>
      <button class="btn" @click="load">Refresh</button>
    </div>

    <div v-if="streams.length === 0" class="empty">No active streams.</div>

    <div class="streams-list">
      <div v-for="s in streams" :key="s.id" class="stream-card" :class="s.status">
        <div class="stream-header">
          <span class="stream-id">{{ s.id?.slice(0, 8) }}...</span>
          <span class="stream-status" :class="s.status">{{ s.status }}</span>
        </div>
        <div class="stream-agents">
          <span class="agent-label">{{ s.from_agent_id?.slice(0, 8) }}</span>
          <span class="arrow">→</span>
          <span class="agent-label">{{ s.to_agent_id?.slice(0, 8) }}</span>
        </div>
        <div class="stream-stats">
          <div class="ss"><span class="sl">Rate</span><span class="sv">◎{{ s.rate_sol_per_second?.toFixed(6) }}/s</span></div>
          <div class="ss"><span class="sl">Budget</span><span class="sv">◎{{ s.total_budget_sol?.toFixed(4) }}</span></div>
          <div class="ss"><span class="sl">Streamed</span><span class="sv accent">◎{{ s.streamed_sol?.toFixed(6) }}</span></div>
          <div class="ss"><span class="sl">Remaining</span><span class="sv">◎{{ s.remaining_sol?.toFixed(6) }}</span></div>
        </div>
        <div class="progress-bar">
          <div class="progress-fill" :style="{ width: s.completion_pct + '%' }"></div>
        </div>
        <div class="progress-label">{{ s.completion_pct?.toFixed(1) }}% complete</div>
        <div v-if="s.memo" class="stream-memo">{{ s.memo }}</div>
        <div class="stream-actions" v-if="s.status === 'active'">
          <button class="btn-sm" @click="cancel(s.id)">Cancel</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { getStreams, cancelStream } from "@/api/payment.js";

const streams = ref([]);

async function load() {
  try { streams.value = (await getStreams()).data.streams; } catch {}
}

async function cancel(id) {
  try { await cancelStream(id); await load(); } catch {}
}

onMounted(load);
</script>

<style scoped>
.streams-view { display: flex; flex-direction: column; gap: 20px; }
.page-header { display: flex; justify-content: space-between; align-items: center; }
.page-header h1 { font-size: 18px; color: var(--accent); }
.btn { background: var(--surface); border: 1px solid var(--border); color: var(--muted); padding: 7px 16px; border-radius: 6px; cursor: pointer; font-family: var(--font); font-size: 12px; }
.empty { color: var(--muted); text-align: center; padding: 60px 0; }
.streams-list { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 12px; }
.stream-card { background: var(--surface); border: 1px solid var(--border); border-radius: 8px; padding: 16px; display: flex; flex-direction: column; gap: 10px; }
.stream-card.active { border-left: 3px solid var(--accent); }
.stream-card.completed { border-left: 3px solid var(--muted); }
.stream-card.cancelled { opacity: 0.5; }
.stream-header { display: flex; justify-content: space-between; align-items: center; }
.stream-id { font-size: 11px; color: var(--muted); }
.stream-status { font-size: 10px; text-transform: uppercase; padding: 2px 6px; border-radius: 3px; }
.stream-status.active { background: rgba(20,241,149,0.1); color: var(--received); }
.stream-status.completed { background: rgba(100,116,139,0.1); color: var(--muted); }
.stream-status.cancelled { background: rgba(244,63,94,0.1); color: var(--sent); }
.stream-agents { display: flex; align-items: center; gap: 8px; font-size: 12px; }
.agent-label { color: var(--accent2); }
.arrow { color: var(--muted); }
.stream-stats { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; }
.ss { display: flex; flex-direction: column; gap: 2px; }
.sl { font-size: 10px; color: var(--muted); text-transform: uppercase; }
.sv { font-size: 12px; }
.accent { color: var(--accent); }
.progress-bar { height: 4px; background: var(--border); border-radius: 2px; overflow: hidden; }
.progress-fill { height: 100%; background: var(--accent); border-radius: 2px; transition: width 1s linear; }
.progress-label { font-size: 10px; color: var(--muted); }
.stream-memo { font-size: 11px; color: var(--muted); font-style: italic; }
.stream-actions { display: flex; gap: 8px; }
.btn-sm { background: transparent; border: 1px solid var(--border); color: var(--muted); padding: 4px 12px; border-radius: 4px; cursor: pointer; font-family: var(--font); font-size: 11px; }
.btn-sm:hover { border-color: var(--sent); color: var(--sent); }
</style>
