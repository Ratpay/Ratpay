import api from "./index.js";

export const transfer = (data) => api.post("/payment/transfer", data);
export const batchTransfer = (data) => api.post("/payment/batch", data);
export const getLedger = (limit = 50, agentId = null) =>
  api.get("/payment/ledger", { params: { limit, ...(agentId && { agent_id: agentId }) } });
export const createEscrow = (data) => api.post("/payment/escrow", data);
export const releaseEscrow = (id) => api.post(`/payment/escrow/${id}/release`);
export const refundEscrow = (id) => api.post(`/payment/escrow/${id}/refund`);
export const getEscrows = (agentId = null) =>
  api.get("/payment/escrows", { params: agentId ? { agent_id: agentId } : {} });
export const createStream = (data) => api.post("/stream/create", data);
export const getStreams = (agentId = null) =>
  api.get("/stream/", { params: agentId ? { agent_id: agentId } : {} });
export const cancelStream = (id) => api.post(`/stream/${id}/cancel`);
