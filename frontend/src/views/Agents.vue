<template>
  <div class="agents-view">
    <div class="page-header">
      <h1>Agent Registry</h1>
      <button class="btn btn-accent" @click="showRegister = !showRegister">+ Register Agent</button>
    </div>

    <div v-if="showRegister" class="register-form">
      <input v-model="form.name" class="input" placeholder="Agent name" />
      <input v-model="form.description" class="input" placeholder="Description (optional)" />
      <input v-model="form.tags" class="input" placeholder="Tags comma-separated (optional)" />
      <button class="btn btn-accent" @click="register" :disabled="registering">
        {{ registering ? "Registering..." : "Register" }}
      </button>
      <span v-if="registerError" class="err">{{ registerError }}</span>
    </div>

    <div v-if="agents.length === 0" class="empty">No agents registered yet.</div>

    <div class="agents-grid">
      <div v-for="a in agents" :key="a.id" class="agent-card">
        <div class="agent-header">
          <span class="agent-name">{{ a.name }}</span>
          <span class="agent-id">{{ a.pubkey_short }}</span>
        </div>
        <div v-if="a.description" class="agent-desc">{{ a.description }}</div>
        <div class="agent-tags">
          <span v-for="tag in a.tags" :key="tag" class="tag">{{ tag }}</span>
        </div>
        <div class="agent-stats">
          <div class="astat"><span class="alabel">Sent</span><span class="aval sent">◎{{ lamports2sol(a.total_sent_lamports) }}</span></div>
          <div class="astat"><span class="alabel">Received</span><span class="aval received">◎{{ lamports2sol(a.total_received_lamports) }}</span></div>
          <div class="astat"><span class="alabel">Txs</span><span class="aval">{{ a.tx_count }}</span></div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { listAgents, registerAgent } from "@/api/agent.js";

const agents = ref([]);
const showRegister = ref(false);
const registering = ref(false);
const registerError = ref(null);
const form = ref({ name: "", description: "", tags: "" });

const lamports2sol = (l) => (l / 1e9).toFixed(6);

async function load() {
  try { agents.value = (await listAgents()).data.agents; } catch {}
}

async function register() {
  if (!form.value.name.trim()) return;
  registering.value = true;
  registerError.value = null;
  try {
    await registerAgent({
      name: form.value.name.trim(),
      description: form.value.description,
      tags: form.value.tags.split(",").map(t => t.trim()).filter(Boolean),
    });
    form.value = { name: "", description: "", tags: "" };
    showRegister.value = false;
    await load();
  } catch (e) {
    registerError.value = e.response?.data?.error || e.message;
  } finally {
    registering.value = false;
  }
}

onMounted(load);
</script>

<style scoped>
.agents-view { display: flex; flex-direction: column; gap: 20px; }
.page-header { display: flex; justify-content: space-between; align-items: center; }
.page-header h1 { font-size: 18px; color: var(--accent); }

.register-form { display: flex; gap: 10px; flex-wrap: wrap; align-items: center; background: var(--surface); border: 1px solid var(--border); border-radius: 8px; padding: 16px; }
.input { background: var(--bg); border: 1px solid var(--border); color: var(--text); font-family: var(--font); font-size: 12px; padding: 7px 12px; border-radius: 6px; width: 200px; }
.err { color: var(--sent); font-size: 11px; }

.btn { background: var(--surface); border: 1px solid var(--border); color: var(--muted); padding: 7px 16px; border-radius: 6px; cursor: pointer; font-family: var(--font); font-size: 12px; transition: all 0.2s; }
.btn:hover { border-color: var(--accent); color: var(--accent); }
.btn:disabled { opacity: 0.4; cursor: not-allowed; }
.btn-accent { background: var(--accent); border-color: var(--accent); color: #000; font-weight: 700; }

.empty { color: var(--muted); text-align: center; padding: 60px 0; font-size: 13px; }
.agents-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 12px; }
.agent-card { background: var(--surface); border: 1px solid var(--border); border-radius: 8px; padding: 16px; display: flex; flex-direction: column; gap: 8px; }
.agent-header { display: flex; justify-content: space-between; align-items: center; }
.agent-name { font-size: 14px; font-weight: 700; color: var(--text); }
.agent-id { font-size: 10px; color: var(--muted); }
.agent-desc { font-size: 11px; color: var(--muted); }
.agent-tags { display: flex; gap: 4px; flex-wrap: wrap; }
.tag { background: rgba(153,69,255,0.15); color: var(--accent2); font-size: 10px; padding: 2px 6px; border-radius: 3px; }
.agent-stats { display: flex; gap: 16px; border-top: 1px solid var(--border); padding-top: 8px; }
.astat { display: flex; flex-direction: column; gap: 2px; }
.alabel { font-size: 10px; color: var(--muted); text-transform: uppercase; }
.aval { font-size: 12px; }
.sent { color: var(--sent); }
.received { color: var(--received); }
</style>
