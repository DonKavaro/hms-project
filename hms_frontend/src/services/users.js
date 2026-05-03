import api from "./api";

export const listUsers = () => api.get("users/");
export const getUser = (id) => api.get(`users/${id}/`);
export const createUser = (payload) => api.post("users/", payload);
export const updateUser = (id, payload) => api.put(`users/${id}/`, payload);
export const deactivateUser = (id) => api.delete(`users/${id}/`);
export const resetUserPassword = (id, password) => api.post(`users/${id}/reset-password/`, { password });
export const toggleUserStatus = (id) => api.post(`users/${id}/toggle-status/`);
