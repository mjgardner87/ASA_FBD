/**
 * Shared document types for ASDEFCON platform
 */

import type { SecurityClassification } from './contract.types';

export type DocumentId = string; // UUID

export type DocumentType =
  | 'FPS' // Functional and Performance Specification
  | 'OCD' // Operational Concept Document
  | 'TECHNICAL_SPEC'
  | 'ILS_PLAN' // Integrated Logistic Support
  | 'OTHER';

export type DocumentStatus =
  | 'UPLOADED'
  | 'ANALYZING'
  | 'ANALYZED'
  | 'FAILED';

export interface Document {
  id: DocumentId;
  tenantId: string;
  type: DocumentType;
  title: string;
  fileUrl: string;
  securityClassification: SecurityClassification;
  status: DocumentStatus;
  metadata: DocumentMetadata;
  createdAt: string;
  updatedAt: string;
}

export interface DocumentMetadata {
  filename: string;
  fileSize: number; // bytes
  mimeType: string;
  pageCount?: number;
  uploadedBy: string;
}

export interface Requirement {
  id: string;
  documentId: DocumentId;
  text: string;
  category: RequirementCategory;
  priority: RequirementPriority;
  extractedFrom: string; // page/section reference
}

export type RequirementCategory =
  | 'FUNCTIONAL'
  | 'PERFORMANCE'
  | 'TECHNICAL'
  | 'OPERATIONAL'
  | 'COMPLIANCE';

export type RequirementPriority = 'HIGH' | 'MEDIUM' | 'LOW';

export interface Deliverable {
  id: string;
  documentId: DocumentId;
  name: string;
  description: string;
  dueDate?: string;
  type: DeliverableType;
}

export type DeliverableType =
  | 'HARDWARE'
  | 'SOFTWARE'
  | 'DOCUMENT'
  | 'SERVICE'
  | 'TRAINING';

export interface AnalysisResult {
  documentId: DocumentId;
  contractType: string;
  complexityScore: number; // 0-1
  keyRequirements: string[];
  recommendedClauseIds: string[];
  riskFactors: string[];
  summary: string;
  analyzedAt: string;
}
