import api from "./api";

export const getLabTests = (params) => api.get("laboratory/tests/", { params });
export const getLabTest = (id) => api.get(`laboratory/tests/${id}/`);
export const createLabTest = (data) => api.post("laboratory/tests/", data);
export const updateLabTest = (id, data) => api.put(`laboratory/tests/${id}/`, data);
export const searchLabTests = (query) => api.get("laboratory/tests/search/", { params: { q: query } });

export const getCategories = () => api.get("laboratory/test-categories/");
export const createCategory = (data) => api.post("laboratory/test-categories/", data);

export const getLabRequests = (params) => api.get("laboratory/requests/", { params });
export const getLabRequest = (id) => api.get(`laboratory/requests/${id}/`);
export const createLabRequest = (data) => api.post("laboratory/requests/", data);
export const collectSample = (id, data) => api.post(`laboratory/requests/${id}/collect-sample/`, data);
export const startProcessing = (id) => api.post(`laboratory/requests/${id}/start-processing/`);
export const completeRequest = (id) => api.post(`laboratory/requests/${id}/complete/`);
export const cancelRequest = (id) => api.post(`laboratory/requests/${id}/cancel/`);
export const getResults = (requestId) => api.get(`laboratory/requests/${requestId}/results/`);
export const enterResults = (requestId, data) => api.post(`laboratory/requests/${requestId}/enter-results/`, data);

export const finalizeResult = (resultId) => api.post(`laboratory/results/${resultId}/finalize/`);
export const amendResult = (resultId, data) => api.post(`laboratory/results/${resultId}/amend/`, data);

export const getLabDashboard = () => api.get("laboratory/dashboard/");

export const getPatients = (params) => api.get("patients/", { params });
export const getDoctors = () => api.get("staff/profiles/?staff_type=doctor&is_active=true");
export const getConsultations = (params) => api.get("clinical/consultations/", { params });
