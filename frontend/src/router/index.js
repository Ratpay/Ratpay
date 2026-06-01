import { createRouter, createWebHistory } from "vue-router";
import Dashboard from "@/views/Dashboard.vue";
import Agents from "@/views/Agents.vue";
import Ledger from "@/views/Ledger.vue";
import Streams from "@/views/Streams.vue";

export default createRouter({
  history: createWebHistory(),
  routes: [
    { path: "/", name: "Dashboard", component: Dashboard },
    { path: "/agents", name: "Agents", component: Agents },
    { path: "/ledger", name: "Ledger", component: Ledger },
    { path: "/streams", name: "Streams", component: Streams },
  ],
});
