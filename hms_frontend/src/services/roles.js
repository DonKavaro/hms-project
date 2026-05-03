import api from "./api";

export const listPermissions = () => api.get("permissions/");
export const listRolePermissions = (role) => api.get(`role-permissions/?role=${role}`);
export const saveRolePermission = (payload) => api.post("role-permissions/", payload);
export const bulkUpdateRolePermissions = (role, permissions) => api.post("role-permissions/bulk-update/", { role, permissions });
