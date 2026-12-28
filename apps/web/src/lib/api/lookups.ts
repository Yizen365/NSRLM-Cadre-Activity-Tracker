import { apiFetch } from "@/lib/api/client";

export type Block = { id: string; name: string; district_name: string };
export type Thematic = { id: string; name: string };

export function getBlocks(): Promise<Block[]> {
  return apiFetch<Block[]>("/blocks");
}

export function getThematics(): Promise<Thematic[]> {
  return apiFetch<Thematic[]>("/thematics");
}
