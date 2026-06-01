<template>
  <div id="ratpay">
    <nav class="navbar">
      <div class="navbar-brand">
        <span class="logo">🐀</span>
        <span class="brand-name">Ratpay</span>
        <span class="brand-tagline">AI Agent Payments · Solana</span>
      </div>
      <div class="navbar-links">
        <router-link to="/">Dashboard</router-link>
        <router-link to="/agents">Agents</router-link>
        <router-link to="/ledger">Ledger</router-link>
        <router-link to="/streams">Streams</router-link>
      </div>
      <div class="navbar-status">
        <span class="dot" :class="online ? 'live' : 'dead'"></span>
        <span>{{ online ? "Connected" : "Offline" }}</span>
      </div>
    </nav>
    <main class="main">
      <router-view />
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import api from "@/api/index.js";

const online = ref(false);
onMounted(async () => {
  try { await api.get("/health", { baseURL: "/" }); online.value = true; }
  catch { online.value = false; }
});
</script>

<style>
:root {
  --bg: #08080d;
  --surface: #0f0f17;
  --border: #1a1a28;
  --accent: #14f195;
  --accent2: #9945ff;
  --text: #e2e8f0;
  --muted: #4a5568;
  --sent: #f43f5e;
  --received: #14f195;
  --pending: #f59e0b;
  --font: "JetBrains Mono", "Cascadia Code", "Fira Code", monospace;
}

* { box-sizing: border-box; margin: 0; padding: 0; }

body {
  background: var(--bg);
  color: var(--text);
  font-family: var(--font);
  font-size: 13px;
  line-height: 1.6;
}

#ratpay { min-height: 100vh; display: flex; flex-direction: column; }

.navbar {
  display: flex;
  align-items: center;
  gap: 24px;
  padding: 12px 24px;
  background: var(--surface);
  border-bottom: 1px solid var(--border);
  position: sticky;
  top: 0;
  z-index: 100;
}

.navbar-brand { display: flex; align-items: center; gap: 8px; }
.logo { font-size: 18px; }
.brand-name { font-size: 16px; font-weight: 700; color: var(--accent); }
.brand-tagline {
  font-size: 11px; color: var(--muted);
  border-left: 1px solid var(--border); padding-left: 10px;
}

.navbar-links { display: flex; gap: 16px; margin-left: auto; }
.navbar-links a { color: var(--muted); text-decoration: none; font-size: 12px; transition: color 0.2s; }
.navbar-links a:hover, .navbar-links a.router-link-active { color: var(--accent); }

.navbar-status { display: flex; align-items: center; gap: 6px; font-size: 11px; color: var(--muted); }
.dot { width: 7px; height: 7px; border-radius: 50%; }
.dot.live { background: var(--accent); }
.dot.dead { background: var(--sent); }

.main { flex: 1; padding: 24px; max-width: 1400px; width: 100%; margin: 0 auto; }
</style>
