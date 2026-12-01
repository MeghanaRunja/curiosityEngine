export type Discovery = {id:string; title:string; content:string; category:string|null; discovery_type:string; parent_id:string|null; exploration_id:string|null; created_at:string};
export type Connection = {id:string; discovery_a_id:string; discovery_b_id:string; discovery_a_title:string; discovery_b_title:string; title:string; explanation:string; created_at:string};
export type SavedItem = {id:string; item_type:string; discovery_id:string|null; connection_id:string|null; title:string; summary:string; category:string|null; saved_at:string};
