import api from "./api";

export const getAppointments = (params) => api.get("appointments/", { params });
export const getAppointment = (id) => api.get(`appointments/${id}/`);
export const createAppointment = (data) => api.post("appointments/", data);
export const updateAppointment = (id, data) => api.put(`appointments/${id}/`, data);
export const confirmAppointment = (id) => api.post(`appointments/${id}/confirm/`);
export const checkInAppointment = (id) => api.post(`appointments/${id}/check-in/`);
export const cancelAppointment = (id) => api.post(`appointments/${id}/cancel/`);
export const completeAppointment = (id) => api.post(`appointments/${id}/complete/`);
export const getQueue = (params) => api.get("appointments/queue/", { params });
export const callQueue = (id) => api.post(`appointments/queue/${id}/call/`);

export const getDoctors = () => api.get("staff/profiles/?staff_type=doctor&is_active=true");
export const getDoctorSchedules = (doctor) => api.get(`staff/schedules/by-doctor/?doctor=${doctor}`);
export const getDepartments = () => api.get("settings/departments/");
export const getPatients = (params) => api.get("patients/", { params });
