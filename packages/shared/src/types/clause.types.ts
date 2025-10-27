/**
 * Shared clause types for ASDEFCON platform
 */

export type ClauseId = string; // UUID

export type ClauseCategory = 'MANDATORY' | 'RECOMMENDED' | 'OPTIONAL';

export type DependencyType =
  | 'REQUIRES'
  | 'CONFLICTS_WITH'
  | 'SUPERSEDES'
  | 'RECOMMENDS';

export interface Clause {
  id: ClauseId;
  tenantId: string;
  templateVersion: string;
  clauseNumber: string;
  title: string;
  text: string; // Markdown or rich text
  category: ClauseCategory;
  tags: string[];
  usageCount: number;
  createdAt: string;
  updatedAt: string;
}

export interface ClauseDependency {
  id: string;
  sourceClauseId: ClauseId;
  targetClauseId: ClauseId;
  type: DependencyType;
  reason: string;
}

export interface ClauseRecommendation {
  clauseId: ClauseId;
  confidence: number; // 0-1
  reason: string;
  alternativeClauseIds: ClauseId[];
}

export interface ClauseFilter {
  category?: ClauseCategory[];
  tags?: string[];
  templateVersion?: string;
  search?: string;
}

export interface ClauseSummary {
  id: ClauseId;
  clauseNumber: string;
  title: string;
  category: ClauseCategory;
  tags: string[];
}
