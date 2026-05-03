import api from "./api";

export async function loginUser(username, password) {
  return api.post("auth/login/", { username: username.trim(), password });
}
