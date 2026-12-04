import axios from "axios";
export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";
const api = axios.create({ baseURL: API_BASE_URL, timeout: 60000 });
api.interceptors.request.use((config) => { const token = localStorage.getItem("kyc_access_token"); if (token) config.headers.Authorization = `Bearer ${token}`; return config; });
export function saveToken(token) { localStorage.setItem("kyc_access_token", token); }
export function clearToken() { localStorage.removeItem("kyc_access_token"); localStorage.removeItem("kyc_user"); }
export function hasToken() { return Boolean(localStorage.getItem("kyc_access_token")); }
export async function login(email,password) { const {data}=await api.post("/api/v1/auth/login",{email,password}); saveToken(data.access_token); localStorage.setItem("kyc_user",JSON.stringify(data.admin||{})); return data.admin||{email,role:"admin"}; }
export async function applicantLogin(email,password) { const {data}=await api.post("/api/v1/applicant-auth/login",{email,password}); saveToken(data.access_token); localStorage.setItem("kyc_user",JSON.stringify(data.user)); return data.user; }
export async function applicantRegister(full_name,email,password) { const {data}=await api.post("/api/v1/applicant-auth/register",{full_name,email,password}); saveToken(data.access_token); localStorage.setItem("kyc_user",JSON.stringify(data.user)); return data.user; }
export async function getApplications(){const {data}=await api.get("/api/v1/applications");return data;}
export async function getApplication(id){const {data}=await api.get(`/api/v1/applications/${id}`);return data;}
export async function uploadDocument(id,file){const form=new FormData();form.append("file",file);const {data}=await api.post(`/api/v1/applications/${id}/documents`,form);return data;}
export async function reviewApplication(id,decision,reviewer_note){const {data}=await api.post(`/api/v1/applications/${id}/review`,{decision,reviewer_note});return data;}
export async function getAuditLog(id){const {data}=await api.get(`/api/v1/applications/${id}/audit`);return data;}
export async function submitApplicantApplication(payload){const {data}=await api.post("/api/v1/applicant/applications",payload);return data;}
export async function getMyApplications(){const {data}=await api.get("/api/v1/applicant/applications");return data;}
export async function uploadMyDocument(id,file){const form=new FormData();form.append("file",file);const {data}=await api.post(`/api/v1/applicant/applications/${id}/documents`,form);return data;}
export default api;

export async function getAdminDocumentUrl(applicationId, documentId) {
  const response = await api.get(`/api/v1/applications/${applicationId}/documents/${documentId}/file`, { responseType: "blob" });
  return URL.createObjectURL(response.data);
}
export async function getApplicantDocumentUrl(applicationId, documentId) {
  const response = await api.get(`/api/v1/applicant/applications/${applicationId}/documents/${documentId}/file`, { responseType: "blob" });
  return URL.createObjectURL(response.data);
}
