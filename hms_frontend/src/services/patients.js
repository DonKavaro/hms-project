import api from "./api";

export const getPatients = (params) => api.get("patients/", { params });
export const getPatient = (id) => api.get(`patients/${id}/`);
export const createPatient = (data) => api.post("patients/", data);
export const updatePatient = (id, data) => api.put(`patients/${id}/`, data);
export const deactivatePatient = (id) => api.post(`patients/${id}/deactivate/`);
export const getVitals = (id) => api.get(`patients/${id}/vitals/`);
export const addVital = (id, data) => api.post(`patients/${id}/vitals/`, data);
export const getDocuments = (id) => api.get(`patients/${id}/documents/`);
export const uploadDocument = (id, data) => api.post(`patients/${id}/documents/`, data);
export const getNextOfKin = (id) => api.get(`patients/${id}/next-of-kin/`);
export const addNextOfKin = (id, data) => api.post(`patients/${id}/next-of-kin/`, data);
export const getTimeline = (id) => api.get(`patients/${id}/timeline/`);
