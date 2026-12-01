import type {Discovery,Connection,SavedItem} from './types';
const BASE = (import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000').replace(/\/$/, '');
async function request<T>(path:string,init?:RequestInit):Promise<T>{const res=await fetch(`${BASE}${path}`,{headers:{'Content-Type':'application/json',...(init?.headers||{})},...init}); if(!res.ok){let msg=`Request failed (${res.status})`;try{const d=await res.json();msg=d.detail||msg;}catch{} throw new Error(typeof msg==='string'?msg:JSON.stringify(msg));} if(res.status===204)return undefined as T;return res.json();}
export const api={
 explore:(limit=24)=>request<Discovery[]>(`/api/v1/explore?limit=${limit}`),
 refresh:(count=6)=>request<Discovery[]>(`/api/v1/explore/refresh?count=${count}`,{method:'POST'}),
 createTopic:(topic:string)=>request<Discovery[]>(`/api/v1/discoveries`,{method:'POST',body:JSON.stringify({topic})}),
 getDiscovery:(id:string)=>request<Discovery>(`/api/v1/discoveries/${id}`),
 branch:(id:string,count=3)=>request<Discovery[]>(`/api/v1/discoveries/${id}/branches`,{method:'POST',body:JSON.stringify({count})}),
 connections:()=>request<Connection[]>(`/api/v1/connections`),
 generateConnections:(ids:string[])=>request<Connection[]>(`/api/v1/connections/generate`,{method:'POST',body:JSON.stringify({discovery_ids:ids})}),
 exploreConnection:(id:string)=>request<Discovery>(`/api/v1/connections/${id}/explore`,{method:'POST'}),
 saved:(category?:string)=>request<SavedItem[]>(`/api/v1/saved${category?`?category=${encodeURIComponent(category)}`:''}`),
 searchSaved:(q:string)=>request<SavedItem[]>(`/api/v1/saved/search?q=${encodeURIComponent(q)}`),
 saveDiscovery:(id:string)=>request(`/api/v1/saved`,{method:'POST',body:JSON.stringify({item_type:'discovery',discovery_id:id})}),
 saveConnection:(id:string)=>request(`/api/v1/saved`,{method:'POST',body:JSON.stringify({item_type:'connection',connection_id:id})}),
 deleteSaved:(id:string)=>request<void>(`/api/v1/saved/${id}`,{method:'DELETE'})
};
