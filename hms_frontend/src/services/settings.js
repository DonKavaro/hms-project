import api from "./api";

export const listDepartments = () => api.get("settings/departments/");
export const createDepartment = (payload) => api.post("settings/departments/", payload);
export const updateDepartment = (id, payload) => api.put(`settings/departments/${id}/`, payload);
export const deleteDepartment = (id) => api.delete(`settings/departments/${id}/`);

export const listTaxes = () => api.get("settings/taxes/");
export const createTax = (payload) => api.post("settings/taxes/", payload);
export const updateTax = (id, payload) => api.put(`settings/taxes/${id}/`, payload);
export const deleteTax = (id) => api.delete(`settings/taxes/${id}/`);

export const listPaymentMethods = () => api.get("settings/payment-methods/");
export const createPaymentMethod = (payload) => api.post("settings/payment-methods/", payload);
export const updatePaymentMethod = (id, payload) => api.put(`settings/payment-methods/${id}/`, payload);
export const deletePaymentMethod = (id) => api.delete(`settings/payment-methods/${id}/`);
