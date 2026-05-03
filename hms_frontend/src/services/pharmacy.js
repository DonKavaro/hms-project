import api from "./api";

export const getDrugCategories = (params) => api.get("pharmacy/drug-categories/", { params });
export const createDrugCategory = (data) => api.post("pharmacy/drug-categories/", data);

export const getDrugs = (params) => api.get("pharmacy/drugs/", { params });
export const createDrug = (data) => api.post("pharmacy/drugs/", data);
export const updateDrug = (id, data) => api.put(`pharmacy/drugs/${id}/`, data);
export const getDrugBatches = (id) => api.get(`pharmacy/drugs/${id}/batches/`);

export const getStock = (params) => api.get("pharmacy/stock/", { params });
export const getLowStock = () => api.get("pharmacy/stock/low-stock/");

export const getSuppliers = (params) => api.get("pharmacy/suppliers/", { params });
export const createSupplier = (data) => api.post("pharmacy/suppliers/", data);

export const getPurchases = (params) => api.get("pharmacy/purchases/", { params });
export const createPurchase = (data) => api.post("pharmacy/purchases/", data);

export const getDispensing = (params) => api.get("pharmacy/dispensing/", { params });
export const createDispensing = (data) => api.post("pharmacy/dispensing/", data);
export const completeDispensing = (id) => api.post(`pharmacy/dispensing/${id}/complete/`);
export const cancelDispensing = (id) => api.post(`pharmacy/dispensing/${id}/cancel/`);
export const getPendingPrescriptions = () => api.get("pharmacy/dispensing/pending-prescriptions/");

export const getPrescriptionItems = (prescriptionId) => api.get(`clinical/prescription-items/?prescription=${prescriptionId}`);
