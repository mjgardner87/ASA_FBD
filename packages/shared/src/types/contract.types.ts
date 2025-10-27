/**
 * Shared contract types for ASDEFCON platform
 */

export type ContractId = string; // UUID

export type ContractStatus =
  | 'DRAFT'
  | 'IN_ASSEMBLY'
  | 'IN_REVIEW'
  | 'APPROVED'
  | 'REJECTED'
  | 'PUBLISHED';

export interface Contract {
  id: ContractId;
  tenantId: string;
  title: string;
  referenceNumber: string;
  status: ContractStatus;
  templateVersion: string;
  securityClassification: SecurityClassification;
  sourceDocumentIds: string[];
  selectedClauseIds: string[];
  createdBy: string;
  createdAt: string; // ISO 8601
  updatedAt: string; // ISO 8601
  metadata: ContractMetadata;
}

export interface ContractMetadata {
  projectName?: string;
  contractingAuthority?: string;
  estimatedValue?: number;
  currency?: string;
  startDate?: string; // ISO 8601
  endDate?: string; // ISO 8601
  category?: ContractCategory;
}

export type ContractCategory =
  | 'PROCUREMENT'
  | 'SERVICES'
  | 'CONSTRUCTION'
  | 'ICT'
  | 'CONSULTING'
  | 'OTHER';

export type SecurityClassification =
  | 'OFFICIAL'
  | 'OFFICIAL_SENSITIVE'
  | 'PROTECTED'
  | 'SECRET'
  | 'TOP_SECRET';

export interface SecurityCaveat {
  code: string;
  description: string;
}

export interface ContractSummary {
  id: ContractId;
  title: string;
  referenceNumber: string;
  status: ContractStatus;
  createdAt: string;
  updatedAt: string;
}

export interface ContractFilter {
  status?: ContractStatus[];
  securityClassification?: SecurityClassification[];
  category?: ContractCategory[];
  createdAfter?: string;
  createdBefore?: string;
  search?: string;
}

export interface ContractValidation {
  isValid: boolean;
  errors: ValidationError[];
  warnings: ValidationWarning[];
}

export interface ValidationError {
  code: string;
  message: string;
  field?: string;
  severity: 'ERROR';
}

export interface ValidationWarning {
  code: string;
  message: string;
  field?: string;
  severity: 'WARNING';
}
