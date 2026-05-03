import api from "./api";

export const getConsultations = (params) => api.get("clinical/consultations/", { params });
export const getConsultation = (id) => api.get(`clinical/consultations/${id}/`);
export const createConsultation = (data) => api.post("clinical/consultations/", data);
export const updateConsultation = (id, data) => api.put(`clinical/consultations/${id}/`, data);
export const closeConsultation = (id) => api.post(`clinical/consultations/${id}/close/`);

export const getConsultationVitals = (id) => api.get(`clinical/consultations/${id}/vitals/`);
export const addConsultationVital = (id, data) => api.post(`clinical/consultations/${id}/vitals/`, data);

export const getConsultationPrescriptions = (id) => api.get(`clinical/consultations/${id}/prescriptions/`);
export const createConsultationPrescription = (id, data) => api.post(`clinical/consultations/${id}/prescriptions/`, data);

export const getPrescriptions = (params) => api.get("clinical/prescriptions/", { params });
export const setPrescriptionStatus = (id, status) => api.post(`clinical/prescriptions/${id}/set-status/`, { status });

export const getServices = (params) => api.get("clinical/services/", { params });
export const createService = (data) => api.post("clinical/services/", data);

export const getPatients = (params) => api.get("patients/", { params });
export const getDoctors = () => api.get("staff/profiles/?staff_type=doctor&is_active=true");
export const getAppointments = (params) => api.get("appointments/", { params });
export const getPatientVitals = (id) => api.get(`patients/${id}/vitals/`);
