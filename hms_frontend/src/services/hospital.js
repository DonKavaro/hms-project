import api from "./api";

export const getHospitalProfile = () => api.get("hospital/");
export const updateHospitalProfile = (payload) => api.put("hospital/", payload);
export const getHospitalSettings = () => api.get("hospital/settings/");
export const updateHospitalSettings = (payload) => api.put("hospital/settings/", payload);
