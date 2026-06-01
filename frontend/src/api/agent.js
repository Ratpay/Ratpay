import api from "./index.js";

export const registerAgent = (data) => api.post("/agent/register", data);
export const listAgents = () => api.get("/agent/");
export const getAgent = (id) => api.get(`/agent/${id}`);
export const getBalance = (id) => api.get(`/agent/${id}/balance`);
export const routePayment = (intent, context = null) =>
  api.post("/agent/route", { intent, ...(context && { context }) });
