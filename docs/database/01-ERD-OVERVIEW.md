# ASDEFCON Platform - Entity Relationship Diagram (ERD)

## Overview

This document provides a comprehensive ERD for the ASDEFCON Digital Contract Assembly platform, designed to support complex Australian Defence procurement workflows with full compliance, versioning, and collaboration capabilities.

## Design Principles

1. **Temporal Tracking**: All entities support full version history
2. **Audit Trail**: Complete tracking of who, when, and why for all changes
3. **Soft Deletes**: Records are marked as deleted, never physically removed
4. **Security Classification**: Row-level security for classified data
5. **Flexible Metadata**: JSONB columns for extensibility
6. **Graph Relationships**: Support for complex clause dependencies
7. **Rules as Data**: Compliance rules stored as data for flexibility

## Core Entity Groups

### 1. Template Management
- `templates` - ASDEFCON template types (Strategic Materiel, Complex Services, etc.)
- `template_versions` - Version history for templates
- `template_clauses` - Which clauses belong to which templates (junction)
- `template_applicability_rules` - Rules for template selection

### 2. Clause Library
- `clauses` - Master clause library
- `clause_versions` - Version history for clause content
- `clause_dependencies` - Graph of clause relationships
- `clause_categories` - Categorization (mandatory, optional, pattern, clausebank)
- `clause_parameters` - Parameterizable fields within clauses

### 3. Contract Management
- `contracts` - Draft and active contracts
- `contract_versions` - Snapshot of contract state at each version
- `contract_clauses` - Which clauses are in which contracts (junction)
- `contract_documents` - Uploaded source documents (FPS, OCD, etc.)
- `contract_stakeholders` - User assignments to contracts
- `contract_workflow_states` - Audit trail of state transitions

### 4. TD/IP Framework
- `tdip_categories` - The 6 mutually exclusive TD/IP categories (5.2-5.7)
- `tdip_items` - Technical data and software items
- `tdip_restrictions` - Usage restrictions and licensing terms
- `tdip_export_controls` - Export control classifications

### 5. Compliance & Validation
- `compliance_rules` - Rules for CPRs, Defence policies, thresholds
- `compliance_rule_conditions` - Conditional logic for rule application
- `validation_results` - Results of compliance checks
- `threshold_rules` - Contract value-based rule triggers

### 6. Collaboration & Reviews
- `stakeholders` - Users and their roles
- `roles` - Role definitions with permissions
- `reviews` - Review cycles and assignments
- `comments` - Comments on specific clauses or sections
- `approvals` - Approval decisions and justifications
- `notifications` - User notifications

### 7. AI & Requirements
- `requirement_extractions` - AI-extracted requirements from documents
- `requirement_clause_mappings` - Link requirements to recommended clauses
- `ai_recommendations` - AI-generated clause recommendations
- `confidence_scores` - Confidence tracking for AI outputs

### 8. Document Generation
- `generated_documents` - Output Word/PDF documents
- `document_templates` - Word template files for generation
- `generation_logs` - Audit trail for document generation

## Detailed Entity Specifications

### Templates

```
templates
---------
id: UUID [PK]
template_type: VARCHAR(100) [UNIQUE, NOT NULL]
  - Strategic_Materiel, Complex_Materiel_Vol1, Complex_Materiel_Vol2,
    Support, Support_Short, Services, Complex_Services,
    Standing_Offer_Services, Shortform_Goods, Linkages_Strategic
name: VARCHAR(255) [NOT NULL]
description: TEXT
current_version: VARCHAR(20)
risk_profile: ENUM('LOW', 'MEDIUM', 'HIGH', 'STRATEGIC')
is_active: BOOLEAN [DEFAULT TRUE]
metadata: JSONB
  - usage_guidance
  - applicability_notes
  - typical_value_ranges
created_at: TIMESTAMP WITH TIME ZONE [NOT NULL]
updated_at: TIMESTAMP WITH TIME ZONE [NOT NULL]
created_by: UUID [FK -> stakeholders.id]
updated_by: UUID [FK -> stakeholders.id]
deleted_at: TIMESTAMP WITH TIME ZONE [NULL]

Indexes:
- idx_templates_type (template_type)
- idx_templates_is_active (is_active) WHERE deleted_at IS NULL
- idx_templates_metadata (metadata) USING GIN
```

### Template Versions

```
template_versions
-----------------
id: UUID [PK]
template_id: UUID [FK -> templates.id, NOT NULL]
version_number: VARCHAR(20) [NOT NULL]
effective_from: TIMESTAMP WITH TIME ZONE [NOT NULL]
effective_to: TIMESTAMP WITH TIME ZONE [NULL]
change_summary: TEXT
change_table: JSONB
  - detailed changes from previous version
  - clause additions, deletions, modifications
is_current: BOOLEAN [DEFAULT FALSE]
metadata: JSONB
created_at: TIMESTAMP WITH TIME ZONE [NOT NULL]
created_by: UUID [FK -> stakeholders.id]

Indexes:
- idx_template_versions_template (template_id, version_number)
- idx_template_versions_current (template_id, is_current) WHERE is_current = TRUE
- idx_template_versions_effective (effective_from, effective_to)

Constraints:
- UNIQUE (template_id, version_number)
- CHECK (effective_to IS NULL OR effective_to > effective_from)
- Only one is_current = TRUE per template_id
```

### Clauses

```
clauses
-------
id: UUID [PK]
identifier: VARCHAR(50) [NOT NULL]
  - e.g., "5.2", "10.3.4", "GC-01"
title: VARCHAR(500) [NOT NULL]
category: ENUM('MANDATORY', 'OPTIONAL', 'PATTERN', 'CLAUSEBANK') [NOT NULL]
clause_type: ENUM('GENERAL_CONDITIONS', 'SPECIAL_CONDITIONS', 'STATEMENT_OF_WORK',
                  'SCHEDULE', 'ATTACHMENT', 'ANNEXURE')
current_version_id: UUID [FK -> clause_versions.id]
is_active: BOOLEAN [DEFAULT TRUE]
search_vector: TSVECTOR
  - Full-text search on title + content
metadata: JSONB
  - drafter_notes
  - guidance
  - typical_parameters
  - related_policies
created_at: TIMESTAMP WITH TIME ZONE [NOT NULL]
updated_at: TIMESTAMP WITH TIME ZONE [NOT NULL]
created_by: UUID [FK -> stakeholders.id]
updated_by: UUID [FK -> stakeholders.id]
deleted_at: TIMESTAMP WITH TIME ZONE [NULL]

Indexes:
- idx_clauses_identifier (identifier)
- idx_clauses_category (category)
- idx_clauses_search (search_vector) USING GIN
- idx_clauses_active (is_active) WHERE deleted_at IS NULL
- idx_clauses_metadata (metadata) USING GIN

Constraints:
- UNIQUE (identifier, is_active) WHERE deleted_at IS NULL
```

### Clause Versions

```
clause_versions
---------------
id: UUID [PK]
clause_id: UUID [FK -> clauses.id, NOT NULL]
version_number: INTEGER [NOT NULL]
content: TEXT [NOT NULL]
  - Full clause text with parameter placeholders like {{parameter_name}}
content_html: TEXT
  - HTML-formatted content for display
effective_from: TIMESTAMP WITH TIME ZONE [NOT NULL]
effective_to: TIMESTAMP WITH TIME ZONE [NULL]
change_reason: TEXT
is_current: BOOLEAN [DEFAULT FALSE]
metadata: JSONB
  - change_type: 'NEW', 'MODIFIED', 'DEPRECATED'
  - policy_references
  - template_versions_affected
created_at: TIMESTAMP WITH TIME ZONE [NOT NULL]
created_by: UUID [FK -> stakeholders.id]

Indexes:
- idx_clause_versions_clause (clause_id, version_number)
- idx_clause_versions_current (clause_id, is_current) WHERE is_current = TRUE
- idx_clause_versions_effective (effective_from, effective_to)

Constraints:
- UNIQUE (clause_id, version_number)
- CHECK (effective_to IS NULL OR effective_to > effective_from)
- Only one is_current = TRUE per clause_id
```

### Clause Dependencies

```
clause_dependencies
-------------------
id: UUID [PK]
source_clause_id: UUID [FK -> clauses.id, NOT NULL]
target_clause_id: UUID [FK -> clauses.id, NOT NULL]
dependency_type: ENUM(
  'PREREQUISITE',        -- target must be included if source is included
  'MUTUALLY_EXCLUSIVE',  -- source and target cannot both be included
  'CONDITIONAL',         -- target required if condition is met
  'REFERENCE',           -- source references target (informational)
  'SUPERSEDES'           -- source replaces target
) [NOT NULL]
condition: JSONB [NULL]
  - JSON expression defining when dependency applies
  - e.g., {"contract_value": {"gt": 2000000}, "classification": {"eq": "SECRET"}}
strength: ENUM('REQUIRED', 'RECOMMENDED', 'OPTIONAL') [NOT NULL]
description: TEXT
metadata: JSONB
created_at: TIMESTAMP WITH TIME ZONE [NOT NULL]
created_by: UUID [FK -> stakeholders.id]
deleted_at: TIMESTAMP WITH TIME ZONE [NULL]

Indexes:
- idx_clause_deps_source (source_clause_id)
- idx_clause_deps_target (target_clause_id)
- idx_clause_deps_type (dependency_type)
- idx_clause_deps_condition (condition) USING GIN

Constraints:
- CHECK (source_clause_id != target_clause_id)
- UNIQUE (source_clause_id, target_clause_id, dependency_type) WHERE deleted_at IS NULL
```

### Template Clauses (Junction)

```
template_clauses
----------------
id: UUID [PK]
template_id: UUID [FK -> templates.id, NOT NULL]
template_version_id: UUID [FK -> template_versions.id, NOT NULL]
clause_id: UUID [FK -> clauses.id, NOT NULL]
is_mandatory: BOOLEAN [DEFAULT FALSE]
is_core: BOOLEAN [DEFAULT FALSE]
  - Core clauses cannot be deleted without specialist advice
display_order: INTEGER [NOT NULL]
section: VARCHAR(100)
  - e.g., "General Conditions", "Special Conditions", "Attachments"
applicability_condition: JSONB [NULL]
  - Conditions when this clause applies in this template
metadata: JSONB
created_at: TIMESTAMP WITH TIME ZONE [NOT NULL]
deleted_at: TIMESTAMP WITH TIME ZONE [NULL]

Indexes:
- idx_template_clauses_template (template_id, template_version_id)
- idx_template_clauses_clause (clause_id)
- idx_template_clauses_order (template_id, display_order)
- idx_template_clauses_mandatory (template_id, is_mandatory)

Constraints:
- UNIQUE (template_version_id, clause_id, deleted_at)
```

### Clause Parameters

```
clause_parameters
-----------------
id: UUID [PK]
clause_id: UUID [FK -> clauses.id, NOT NULL]
parameter_name: VARCHAR(100) [NOT NULL]
  - e.g., "contract_value", "classification_level", "contractor_name"
parameter_type: ENUM('TEXT', 'NUMBER', 'DATE', 'CURRENCY', 'SELECT', 'BOOLEAN')
display_label: VARCHAR(255) [NOT NULL]
help_text: TEXT
default_value: TEXT
validation_rules: JSONB
  - min, max, regex, required, etc.
options: JSONB [NULL]
  - For SELECT type, list of valid options
display_order: INTEGER
metadata: JSONB
created_at: TIMESTAMP WITH TIME ZONE [NOT NULL]
deleted_at: TIMESTAMP WITH TIME ZONE [NULL]

Indexes:
- idx_clause_params_clause (clause_id)
- idx_clause_params_name (clause_id, parameter_name)

Constraints:
- UNIQUE (clause_id, parameter_name) WHERE deleted_at IS NULL
```

### Contracts

```
contracts
---------
id: UUID [PK]
contract_number: VARCHAR(100) [UNIQUE, NULL]
  - Assigned when contract finalized
project_name: VARCHAR(500) [NOT NULL]
project_number: VARCHAR(100) [NULL]
template_id: UUID [FK -> templates.id, NOT NULL]
template_version_id: UUID [FK -> template_versions.id, NOT NULL]
contract_value: DECIMAL(20, 2)
contract_value_currency: VARCHAR(3) [DEFAULT 'AUD']
classification_level: ENUM(
  'OFFICIAL', 'OFFICIAL_SENSITIVE', 'PROTECTED', 'SECRET', 'TOP_SECRET'
) [NOT NULL]
status: ENUM(
  'PLANNING', 'REQUIREMENTS_ANALYSIS', 'DRAFT_ASSEMBLY',
  'INTERNAL_REVIEW', 'COMMERCIAL_REVIEW', 'LEGAL_REVIEW',
  'STAKEHOLDER_REVIEW', 'FINALIZATION', 'APPROVAL_WORKFLOW',
  'APPROVED', 'ACTIVE', 'AMENDMENT', 'COMPLETED', 'CANCELLED'
) [NOT NULL]
contract_type: VARCHAR(100)
  - e.g., "Acquisition", "Support", "Services"
contractor_name: VARCHAR(500) [NULL]
contract_start_date: DATE [NULL]
contract_end_date: DATE [NULL]
current_version: INTEGER [DEFAULT 1]
description: TEXT
metadata: JSONB
  - capability_sponsor
  - acquisition_category
  - program_office
  - security_requirements
  - economic_benefit_assessment
created_at: TIMESTAMP WITH TIME ZONE [NOT NULL]
updated_at: TIMESTAMP WITH TIME ZONE [NOT NULL]
created_by: UUID [FK -> stakeholders.id, NOT NULL]
updated_by: UUID [FK -> stakeholders.id]
deleted_at: TIMESTAMP WITH TIME ZONE [NULL]

Indexes:
- idx_contracts_number (contract_number) WHERE contract_number IS NOT NULL
- idx_contracts_project (project_number)
- idx_contracts_template (template_id)
- idx_contracts_status (status)
- idx_contracts_classification (classification_level)
- idx_contracts_created_by (created_by)
- idx_contracts_metadata (metadata) USING GIN

Constraints:
- CHECK (contract_end_date IS NULL OR contract_end_date > contract_start_date)
- CHECK (contract_value >= 0)
```

### Contract Versions

```
contract_versions
-----------------
id: UUID [PK]
contract_id: UUID [FK -> contracts.id, NOT NULL]
version_number: INTEGER [NOT NULL]
snapshot_data: JSONB [NOT NULL]
  - Complete snapshot of contract state including all clauses and customizations
change_summary: TEXT
is_approved: BOOLEAN [DEFAULT FALSE]
approved_by: UUID [FK -> stakeholders.id, NULL]
approved_at: TIMESTAMP WITH TIME ZONE [NULL]
created_at: TIMESTAMP WITH TIME ZONE [NOT NULL]
created_by: UUID [FK -> stakeholders.id, NOT NULL]

Indexes:
- idx_contract_versions_contract (contract_id, version_number)
- idx_contract_versions_approved (is_approved)

Constraints:
- UNIQUE (contract_id, version_number)
```

### Contract Clauses (Junction)

```
contract_clauses
----------------
id: UUID [PK]
contract_id: UUID [FK -> contracts.id, NOT NULL]
clause_id: UUID [FK -> clauses.id, NOT NULL]
clause_version_id: UUID [FK -> clause_versions.id, NOT NULL]
display_order: INTEGER [NOT NULL]
is_customized: BOOLEAN [DEFAULT FALSE]
customized_content: TEXT [NULL]
  - If clause text has been modified from template
parameter_values: JSONB [NULL]
  - Values for parameterized fields
  - e.g., {"contract_value": "5000000", "classification": "SECRET"}
inclusion_reason: TEXT
  - Why this clause was included
review_status: ENUM('PENDING', 'UNDER_REVIEW', 'APPROVED', 'REJECTED', 'MODIFIED')
section: VARCHAR(100)
subsection: VARCHAR(100)
metadata: JSONB
  - responsible_reviewer
  - last_review_date
  - comments_count
created_at: TIMESTAMP WITH TIME ZONE [NOT NULL]
updated_at: TIMESTAMP WITH TIME ZONE [NOT NULL]
created_by: UUID [FK -> stakeholders.id]
updated_by: UUID [FK -> stakeholders.id]
deleted_at: TIMESTAMP WITH TIME ZONE [NULL]

Indexes:
- idx_contract_clauses_contract (contract_id, display_order)
- idx_contract_clauses_clause (clause_id)
- idx_contract_clauses_status (contract_id, review_status)
- idx_contract_clauses_params (parameter_values) USING GIN

Constraints:
- UNIQUE (contract_id, clause_id) WHERE deleted_at IS NULL
```

### Contract Documents

```
contract_documents
------------------
id: UUID [PK]
contract_id: UUID [FK -> contracts.id, NOT NULL]
document_type: ENUM(
  'FPS', 'OCD', 'TECHNICAL_SPEC', 'VV_FRAMEWORK',
  'ILS_REQUIREMENTS', 'ASSURANCE_REQUIREMENTS', 'OTHER'
) [NOT NULL]
filename: VARCHAR(500) [NOT NULL]
file_path: VARCHAR(1000) [NOT NULL]
  - S3 path or blob storage reference
file_size: BIGINT [NOT NULL]
mime_type: VARCHAR(100)
classification_level: ENUM(
  'OFFICIAL', 'OFFICIAL_SENSITIVE', 'PROTECTED', 'SECRET', 'TOP_SECRET'
)
is_processed: BOOLEAN [DEFAULT FALSE]
processing_status: ENUM('PENDING', 'PROCESSING', 'COMPLETED', 'FAILED')
processing_error: TEXT [NULL]
extracted_text: TEXT [NULL]
metadata: JSONB
  - page_count
  - extraction_confidence
  - key_entities_extracted
uploaded_by: UUID [FK -> stakeholders.id, NOT NULL]
uploaded_at: TIMESTAMP WITH TIME ZONE [NOT NULL]
deleted_at: TIMESTAMP WITH TIME ZONE [NULL]

Indexes:
- idx_contract_docs_contract (contract_id)
- idx_contract_docs_type (document_type)
- idx_contract_docs_status (processing_status)

Constraints:
- CHECK (file_size > 0)
```

### TD/IP Categories

```
tdip_categories
---------------
id: UUID [PK]
category_code: VARCHAR(10) [UNIQUE, NOT NULL]
  - '5.2', '5.3', '5.4', '5.5', '5.6', '5.7'
category_name: VARCHAR(255) [NOT NULL]
  - e.g., "Commercial Off-The-Shelf (COTS)"
description: TEXT [NOT NULL]
default_ownership: VARCHAR(100)
  - 'CONTRACTOR', 'COMMONWEALTH', 'JOINT'
default_licensing_rights: TEXT
display_order: INTEGER [NOT NULL]
is_active: BOOLEAN [DEFAULT TRUE]
metadata: JSONB
  - typical_use_cases
  - licensing_templates
created_at: TIMESTAMP WITH TIME ZONE [NOT NULL]

Indexes:
- idx_tdip_categories_code (category_code)
- idx_tdip_categories_active (is_active)

Constraints:
- UNIQUE (category_code)
```

### TD/IP Items

```
tdip_items
----------
id: UUID [PK]
contract_id: UUID [FK -> contracts.id, NOT NULL]
tdip_category_id: UUID [FK -> tdip_categories.id, NOT NULL]
item_name: VARCHAR(500) [NOT NULL]
item_type: ENUM('TECHNICAL_DATA', 'SOFTWARE', 'DOCUMENTATION', 'OTHER')
description: TEXT
classification_level: ENUM(
  'OFFICIAL', 'OFFICIAL_SENSITIVE', 'PROTECTED', 'SECRET', 'TOP_SECRET'
)
ownership: VARCHAR(100) [NOT NULL]
  - 'CONTRACTOR', 'COMMONWEALTH', 'JOINT', 'THIRD_PARTY'
licensing_terms: TEXT
usage_rights: TEXT
sublicensing_permitted: BOOLEAN [DEFAULT FALSE]
commercial_exploitation_rights: TEXT
national_security_considerations: TEXT
metadata: JSONB
  - deliverable_schedule
  - maintenance_rights
  - source_code_access
created_at: TIMESTAMP WITH TIME ZONE [NOT NULL]
updated_at: TIMESTAMP WITH TIME ZONE [NOT NULL]
created_by: UUID [FK -> stakeholders.id]
deleted_at: TIMESTAMP WITH TIME ZONE [NULL]

Indexes:
- idx_tdip_items_contract (contract_id)
- idx_tdip_items_category (tdip_category_id)
- idx_tdip_items_type (item_type)
- idx_tdip_items_classification (classification_level)

Constraints:
- UNIQUE (contract_id, item_name) WHERE deleted_at IS NULL
```

### TD/IP Restrictions

```
tdip_restrictions
-----------------
id: UUID [PK]
tdip_item_id: UUID [FK -> tdip_items.id, NOT NULL]
restriction_type: ENUM(
  'EXPORT_CONTROL', 'USAGE_LIMITATION', 'DISTRIBUTION',
  'MODIFICATION', 'DISCLOSURE', 'TIME_LIMITATION'
) [NOT NULL]
description: TEXT [NOT NULL]
restriction_details: JSONB
  - Structured restriction data
applies_from: TIMESTAMP WITH TIME ZONE
applies_to: TIMESTAMP WITH TIME ZONE [NULL]
is_active: BOOLEAN [DEFAULT TRUE]
metadata: JSONB
created_at: TIMESTAMP WITH TIME ZONE [NOT NULL]
deleted_at: TIMESTAMP WITH TIME ZONE [NULL]

Indexes:
- idx_tdip_restrictions_item (tdip_item_id)
- idx_tdip_restrictions_type (restriction_type)
- idx_tdip_restrictions_active (is_active) WHERE deleted_at IS NULL
```

### Compliance Rules

```
compliance_rules
----------------
id: UUID [PK]
rule_code: VARCHAR(100) [UNIQUE, NOT NULL]
  - e.g., "CPR-4.5", "DCP-2.1", "THRESHOLD-2M"
rule_name: VARCHAR(255) [NOT NULL]
rule_type: ENUM(
  'THRESHOLD', 'MANDATORY_CLAUSE', 'POLICY_REQUIREMENT',
  'VALIDATION', 'PROHIBITED_ACTION', 'DOCUMENTATION'
) [NOT NULL]
description: TEXT [NOT NULL]
rule_expression: JSONB [NOT NULL]
  - JSON-based rule logic for evaluation
applicable_templates: TEXT[] [NULL]
  - Array of template types this rule applies to
applicable_contract_types: TEXT[] [NULL]
severity: ENUM('ERROR', 'WARNING', 'INFO') [NOT NULL]
error_message: TEXT [NOT NULL]
remediation_guidance: TEXT
legislative_reference: TEXT
  - Reference to CPRs, PGPA Act, etc.
is_active: BOOLEAN [DEFAULT TRUE]
effective_from: DATE [NOT NULL]
effective_to: DATE [NULL]
metadata: JSONB
  - policy_url
  - related_rules
  - exemption_criteria
created_at: TIMESTAMP WITH TIME ZONE [NOT NULL]
updated_at: TIMESTAMP WITH TIME ZONE [NOT NULL]
created_by: UUID [FK -> stakeholders.id]
deleted_at: TIMESTAMP WITH TIME ZONE [NULL]

Indexes:
- idx_compliance_rules_code (rule_code)
- idx_compliance_rules_type (rule_type)
- idx_compliance_rules_severity (severity)
- idx_compliance_rules_active (is_active) WHERE deleted_at IS NULL
- idx_compliance_rules_expression (rule_expression) USING GIN
- idx_compliance_rules_templates (applicable_templates) USING GIN
```

### Threshold Rules

```
threshold_rules
---------------
id: UUID [PK]
threshold_name: VARCHAR(255) [NOT NULL]
threshold_value: DECIMAL(20, 2) [NOT NULL]
threshold_currency: VARCHAR(3) [DEFAULT 'AUD']
description: TEXT
applicable_context: ENUM(
  'ALL', 'MATERIEL', 'SERVICES', 'CONSTRUCTION', 'ICT'
)
triggered_actions: JSONB [NOT NULL]
  - What happens when threshold is met/exceeded
  - e.g., [{"action": "require_clause", "clause_id": "xxx"},
            {"action": "require_approval", "approver_role": "yyy"}]
effective_from: DATE [NOT NULL]
effective_to: DATE [NULL]
is_active: BOOLEAN [DEFAULT TRUE]
metadata: JSONB
created_at: TIMESTAMP WITH TIME ZONE [NOT NULL]

Indexes:
- idx_threshold_rules_value (threshold_value)
- idx_threshold_rules_context (applicable_context)
- idx_threshold_rules_active (is_active) WHERE deleted_at IS NULL
```

### Validation Results

```
validation_results
------------------
id: UUID [PK]
contract_id: UUID [FK -> contracts.id, NOT NULL]
validation_run_id: UUID [NOT NULL]
  - Groups results from same validation run
rule_id: UUID [FK -> compliance_rules.id, NULL]
  - NULL for non-rule-based validations
validation_type: ENUM(
  'COMPLIANCE_CHECK', 'DEPENDENCY_CHECK', 'COMPLETENESS_CHECK',
  'THRESHOLD_CHECK', 'CUSTOM'
)
severity: ENUM('ERROR', 'WARNING', 'INFO', 'SUCCESS')
message: TEXT [NOT NULL]
details: JSONB
  - Additional context, affected clauses, remediation steps
is_resolved: BOOLEAN [DEFAULT FALSE]
resolved_by: UUID [FK -> stakeholders.id, NULL]
resolved_at: TIMESTAMP WITH TIME ZONE [NULL]
resolution_notes: TEXT
created_at: TIMESTAMP WITH TIME ZONE [NOT NULL]

Indexes:
- idx_validation_results_contract (contract_id, validation_run_id)
- idx_validation_results_rule (rule_id)
- idx_validation_results_severity (severity, is_resolved)
- idx_validation_results_run (validation_run_id)
```

### Stakeholders

```
stakeholders
------------
id: UUID [PK]
auth_provider_id: VARCHAR(255) [UNIQUE, NOT NULL]
  - External identity provider ID (e.g., Azure AD)
email: VARCHAR(255) [UNIQUE, NOT NULL]
first_name: VARCHAR(100) [NOT NULL]
last_name: VARCHAR(100) [NOT NULL]
display_name: VARCHAR(255)
phone: VARCHAR(50)
organization_unit: VARCHAR(255)
  - CASG division/branch
position_title: VARCHAR(255)
security_clearance: ENUM(
  'BASELINE', 'NV1', 'NV2', 'PV'
) [NULL]
is_active: BOOLEAN [DEFAULT TRUE]
last_login_at: TIMESTAMP WITH TIME ZONE
metadata: JSONB
  - preferences
  - notification_settings
created_at: TIMESTAMP WITH TIME ZONE [NOT NULL]
updated_at: TIMESTAMP WITH TIME ZONE [NOT NULL]
deleted_at: TIMESTAMP WITH TIME ZONE [NULL]

Indexes:
- idx_stakeholders_auth_id (auth_provider_id)
- idx_stakeholders_email (email) WHERE deleted_at IS NULL
- idx_stakeholders_active (is_active) WHERE deleted_at IS NULL
- idx_stakeholders_clearance (security_clearance)
```

### Roles

```
roles
-----
id: UUID [PK]
role_name: VARCHAR(100) [UNIQUE, NOT NULL]
  - e.g., "CONTRACT_MANAGER", "ENGINEER", "ILSM", "COMMERCIAL_REVIEWER"
display_name: VARCHAR(255) [NOT NULL]
description: TEXT
permissions: JSONB [NOT NULL]
  - Array of permission strings
  - e.g., ["contracts.read", "contracts.write", "clauses.approve"]
is_system_role: BOOLEAN [DEFAULT FALSE]
  - System roles cannot be deleted
is_active: BOOLEAN [DEFAULT TRUE]
metadata: JSONB
created_at: TIMESTAMP WITH TIME ZONE [NOT NULL]
updated_at: TIMESTAMP WITH TIME ZONE [NOT NULL]

Indexes:
- idx_roles_name (role_name)
- idx_roles_active (is_active)
```

### Contract Stakeholders (Junction)

```
contract_stakeholders
---------------------
id: UUID [PK]
contract_id: UUID [FK -> contracts.id, NOT NULL]
stakeholder_id: UUID [FK -> stakeholders.id, NOT NULL]
role_id: UUID [FK -> roles.id, NOT NULL]
assigned_at: TIMESTAMP WITH TIME ZONE [NOT NULL]
assigned_by: UUID [FK -> stakeholders.id, NOT NULL]
removed_at: TIMESTAMP WITH TIME ZONE [NULL]
removed_by: UUID [FK -> stakeholders.id, NULL]
is_active: BOOLEAN [DEFAULT TRUE]
metadata: JSONB
  - responsibilities
  - delegation_notes

Indexes:
- idx_contract_stakeholders_contract (contract_id, is_active)
- idx_contract_stakeholders_stakeholder (stakeholder_id, is_active)
- idx_contract_stakeholders_role (role_id)

Constraints:
- UNIQUE (contract_id, stakeholder_id, role_id) WHERE is_active = TRUE
```

### Reviews

```
reviews
-------
id: UUID [PK]
contract_id: UUID [FK -> contracts.id, NOT NULL]
review_type: ENUM(
  'INTERNAL', 'COMMERCIAL', 'LEGAL', 'TECHNICAL',
  'ILS', 'CAPABILITY_SPONSOR', 'APPROVAL'
) [NOT NULL]
assigned_to: UUID [FK -> stakeholders.id, NOT NULL]
assigned_by: UUID [FK -> stakeholders.id, NOT NULL]
status: ENUM('PENDING', 'IN_PROGRESS', 'COMPLETED', 'CANCELLED') [NOT NULL]
priority: ENUM('LOW', 'MEDIUM', 'HIGH', 'URGENT')
due_date: TIMESTAMP WITH TIME ZONE [NULL]
started_at: TIMESTAMP WITH TIME ZONE [NULL]
completed_at: TIMESTAMP WITH TIME ZONE [NULL]
outcome: ENUM('APPROVED', 'APPROVED_WITH_CHANGES', 'REJECTED', 'DEFERRED') [NULL]
comments: TEXT
metadata: JSONB
  - sections_to_review
  - specific_focus_areas
created_at: TIMESTAMP WITH TIME ZONE [NOT NULL]
updated_at: TIMESTAMP WITH TIME ZONE [NOT NULL]

Indexes:
- idx_reviews_contract (contract_id, status)
- idx_reviews_assigned_to (assigned_to, status)
- idx_reviews_type (review_type)
- idx_reviews_due_date (due_date) WHERE status != 'COMPLETED'
```

### Comments

```
comments
--------
id: UUID [PK]
contract_id: UUID [FK -> contracts.id, NOT NULL]
contract_clause_id: UUID [FK -> contract_clauses.id, NULL]
  - NULL for general contract comments
parent_comment_id: UUID [FK -> comments.id, NULL]
  - For threaded discussions
author_id: UUID [FK -> stakeholders.id, NOT NULL]
comment_type: ENUM('GENERAL', 'ISSUE', 'SUGGESTION', 'QUESTION', 'APPROVAL')
content: TEXT [NOT NULL]
is_resolved: BOOLEAN [DEFAULT FALSE]
resolved_by: UUID [FK -> stakeholders.id, NULL]
resolved_at: TIMESTAMP WITH TIME ZONE [NULL]
metadata: JSONB
  - mentions (array of stakeholder IDs)
  - attachments
created_at: TIMESTAMP WITH TIME ZONE [NOT NULL]
updated_at: TIMESTAMP WITH TIME ZONE [NOT NULL]
deleted_at: TIMESTAMP WITH TIME ZONE [NULL]

Indexes:
- idx_comments_contract (contract_id, created_at DESC)
- idx_comments_clause (contract_clause_id)
- idx_comments_author (author_id)
- idx_comments_parent (parent_comment_id)
- idx_comments_unresolved (is_resolved) WHERE is_resolved = FALSE
```

### Approvals

```
approvals
---------
id: UUID [PK]
contract_id: UUID [FK -> contracts.id, NOT NULL]
contract_version_id: UUID [FK -> contract_versions.id, NOT NULL]
approval_stage: ENUM(
  'INITIAL_DRAFT', 'POST_COMMERCIAL_REVIEW', 'POST_LEGAL_REVIEW',
  'FINAL_APPROVAL', 'VARIATION_APPROVAL'
) [NOT NULL]
approver_id: UUID [FK -> stakeholders.id, NOT NULL]
decision: ENUM('APPROVED', 'REJECTED', 'DEFERRED') [NOT NULL]
decision_date: TIMESTAMP WITH TIME ZONE [NOT NULL]
comments: TEXT
conditions: TEXT
  - Any conditions attached to approval
metadata: JSONB
created_at: TIMESTAMP WITH TIME ZONE [NOT NULL]

Indexes:
- idx_approvals_contract (contract_id, approval_stage)
- idx_approvals_version (contract_version_id)
- idx_approvals_approver (approver_id)
- idx_approvals_decision (decision)

Constraints:
- UNIQUE (contract_id, contract_version_id, approval_stage, approver_id)
```

### Requirements Extraction

```
requirement_extractions
-----------------------
id: UUID [PK]
contract_id: UUID [FK -> contracts.id, NOT NULL]
document_id: UUID [FK -> contract_documents.id, NOT NULL]
requirement_text: TEXT [NOT NULL]
requirement_type: ENUM(
  'DELIVERABLE', 'MILESTONE', 'PERFORMANCE', 'TECHNICAL',
  'QUALITY', 'SUSTAINMENT', 'SECURITY', 'OTHER'
)
extracted_entities: JSONB
  - Structured extraction: dates, values, references, etc.
confidence_score: DECIMAL(3, 2)
  - AI confidence 0.00 to 1.00
page_number: INTEGER [NULL]
section_reference: VARCHAR(255) [NULL]
is_verified: BOOLEAN [DEFAULT FALSE]
verified_by: UUID [FK -> stakeholders.id, NULL]
verified_at: TIMESTAMP WITH TIME ZONE [NULL]
metadata: JSONB
  - ai_model_version
  - extraction_method
created_at: TIMESTAMP WITH TIME ZONE [NOT NULL]
created_by: VARCHAR(100) [NOT NULL]
  - 'AI' or stakeholder_id

Indexes:
- idx_req_extractions_contract (contract_id)
- idx_req_extractions_document (document_id)
- idx_req_extractions_type (requirement_type)
- idx_req_extractions_confidence (confidence_score)
- idx_req_extractions_verified (is_verified)
```

### Requirement Clause Mappings

```
requirement_clause_mappings
---------------------------
id: UUID [PK]
requirement_extraction_id: UUID [FK -> requirement_extractions.id, NOT NULL]
clause_id: UUID [FK -> clauses.id, NOT NULL]
mapping_type: ENUM('DIRECT', 'INDIRECT', 'SUGGESTED', 'ALTERNATIVE')
confidence_score: DECIMAL(3, 2)
reasoning: TEXT
  - AI explanation for the mapping
is_applied: BOOLEAN [DEFAULT FALSE]
  - Whether this mapping resulted in clause inclusion
applied_by: UUID [FK -> stakeholders.id, NULL]
applied_at: TIMESTAMP WITH TIME ZONE [NULL]
metadata: JSONB
created_at: TIMESTAMP WITH TIME ZONE [NOT NULL]

Indexes:
- idx_req_clause_mappings_requirement (requirement_extraction_id)
- idx_req_clause_mappings_clause (clause_id)
- idx_req_clause_mappings_applied (is_applied)
- idx_req_clause_mappings_confidence (confidence_score)

Constraints:
- UNIQUE (requirement_extraction_id, clause_id, mapping_type)
```

### AI Recommendations

```
ai_recommendations
------------------
id: UUID [PK]
contract_id: UUID [FK -> contracts.id, NOT NULL]
recommendation_type: ENUM(
  'CLAUSE_INCLUSION', 'CLAUSE_EXCLUSION', 'TEMPLATE_SELECTION',
  'DEPENDENCY_WARNING', 'COMPLIANCE_ALERT', 'PARAMETER_VALUE'
)
clause_id: UUID [FK -> clauses.id, NULL]
  - NULL for non-clause recommendations
recommendation_text: TEXT [NOT NULL]
reasoning: TEXT [NOT NULL]
confidence_score: DECIMAL(3, 2) [NOT NULL]
supporting_data: JSONB
  - Evidence, references, similar contracts, etc.
status: ENUM('PENDING', 'ACCEPTED', 'REJECTED', 'MODIFIED') [DEFAULT 'PENDING']
acted_by: UUID [FK -> stakeholders.id, NULL]
acted_at: TIMESTAMP WITH TIME ZONE [NULL]
metadata: JSONB
  - ai_model_version
  - prompt_context
created_at: TIMESTAMP WITH TIME ZONE [NOT NULL]

Indexes:
- idx_ai_recs_contract (contract_id, status)
- idx_ai_recs_type (recommendation_type)
- idx_ai_recs_clause (clause_id)
- idx_ai_recs_confidence (confidence_score)
- idx_ai_recs_status (status)
```

### Generated Documents

```
generated_documents
-------------------
id: UUID [PK]
contract_id: UUID [FK -> contracts.id, NOT NULL]
contract_version_id: UUID [FK -> contract_versions.id, NOT NULL]
document_type: ENUM(
  'CONDITIONS_OF_TENDER', 'CONDITIONS_OF_CONTRACT',
  'STATEMENT_OF_WORK', 'TDSR_SCHEDULE', 'PRICING_WORKBOOK',
  'FULL_CONTRACT_PACKAGE'
)
filename: VARCHAR(500) [NOT NULL]
file_path: VARCHAR(1000) [NOT NULL]
  - S3 path or blob storage reference
file_size: BIGINT [NOT NULL]
mime_type: VARCHAR(100) [NOT NULL]
  - application/vnd.openxmlformats-officedocument.wordprocessingml.document
format: VARCHAR(50) [NOT NULL]
  - 'DOCX', 'PDF', 'ZIP'
generation_status: ENUM('PENDING', 'GENERATING', 'COMPLETED', 'FAILED')
generation_error: TEXT [NULL]
is_change_tracked: BOOLEAN [DEFAULT FALSE]
  - Whether document includes change tracking
metadata: JSONB
  - generation_parameters
  - template_used
  - page_count
generated_by: UUID [FK -> stakeholders.id, NOT NULL]
generated_at: TIMESTAMP WITH TIME ZONE [NOT NULL]
downloaded_count: INTEGER [DEFAULT 0]
deleted_at: TIMESTAMP WITH TIME ZONE [NULL]

Indexes:
- idx_generated_docs_contract (contract_id, generated_at DESC)
- idx_generated_docs_version (contract_version_id)
- idx_generated_docs_type (document_type)
- idx_generated_docs_status (generation_status)
```

### Notifications

```
notifications
-------------
id: UUID [PK]
recipient_id: UUID [FK -> stakeholders.id, NOT NULL]
notification_type: ENUM(
  'ASSIGNMENT', 'REVIEW_REQUEST', 'COMMENT_MENTION', 'APPROVAL_REQUIRED',
  'STATUS_CHANGE', 'DEADLINE_REMINDER', 'VALIDATION_ALERT', 'SYSTEM'
)
title: VARCHAR(500) [NOT NULL]
message: TEXT [NOT NULL]
related_entity_type: VARCHAR(100)
  - 'contract', 'review', 'comment', 'clause', etc.
related_entity_id: UUID
priority: ENUM('LOW', 'MEDIUM', 'HIGH', 'URGENT') [DEFAULT 'MEDIUM']
is_read: BOOLEAN [DEFAULT FALSE]
read_at: TIMESTAMP WITH TIME ZONE [NULL]
action_url: VARCHAR(1000) [NULL]
  - Deep link to relevant page
metadata: JSONB
created_at: TIMESTAMP WITH TIME ZONE [NOT NULL]
expires_at: TIMESTAMP WITH TIME ZONE [NULL]

Indexes:
- idx_notifications_recipient (recipient_id, is_read, created_at DESC)
- idx_notifications_type (notification_type)
- idx_notifications_unread (recipient_id, is_read) WHERE is_read = FALSE
- idx_notifications_expires (expires_at) WHERE expires_at IS NOT NULL
```

### Audit Log

```
audit_log
---------
id: UUID [PK]
entity_type: VARCHAR(100) [NOT NULL]
  - 'contract', 'clause', 'stakeholder', etc.
entity_id: UUID [NOT NULL]
action: VARCHAR(100) [NOT NULL]
  - 'CREATE', 'UPDATE', 'DELETE', 'APPROVE', 'REJECT', etc.
actor_id: UUID [FK -> stakeholders.id, NULL]
  - NULL for system actions
actor_type: VARCHAR(50) [NOT NULL]
  - 'USER', 'SYSTEM', 'AI'
old_values: JSONB [NULL]
new_values: JSONB [NULL]
change_summary: TEXT
ip_address: INET [NULL]
user_agent: TEXT [NULL]
metadata: JSONB
created_at: TIMESTAMP WITH TIME ZONE [NOT NULL]

Indexes:
- idx_audit_log_entity (entity_type, entity_id, created_at DESC)
- idx_audit_log_actor (actor_id, created_at DESC)
- idx_audit_log_action (action, created_at DESC)
- idx_audit_log_created (created_at DESC)

Partitioning:
- Partition by created_at (monthly partitions) for performance
```

## Key Relationships

### One-to-Many Relationships
- `templates` → `template_versions` (1:M)
- `clauses` → `clause_versions` (1:M)
- `contracts` → `contract_versions` (1:M)
- `contracts` → `contract_documents` (1:M)
- `contracts` → `contract_clauses` (1:M)
- `contracts` → `tdip_items` (1:M)
- `contracts` → `reviews` (1:M)
- `contracts` → `comments` (1:M)
- `contracts` → `generated_documents` (1:M)
- `tdip_items` → `tdip_restrictions` (1:M)
- `stakeholders` → `notifications` (1:M)

### Many-to-Many Relationships (via Junction Tables)
- `templates` ↔ `clauses` (via `template_clauses`)
- `contracts` ↔ `clauses` (via `contract_clauses`)
- `contracts` ↔ `stakeholders` (via `contract_stakeholders`)
- `stakeholders` ↔ `roles` (via `stakeholder_roles` - if needed)
- `requirement_extractions` ↔ `clauses` (via `requirement_clause_mappings`)

### Self-Referential Relationships
- `clause_dependencies`: `clauses` → `clauses` (graph)
- `comments`: parent_comment_id → id (threaded discussions)

### Complex Relationships
- `clause_dependencies` creates a directed graph of clause relationships
- `validation_results` links contracts to compliance rules
- `contract_workflow_states` tracks state transitions over time

## Database Features

### Full-Text Search
- `clauses.search_vector` (TSVECTOR) for efficient full-text search
- Updated via trigger on INSERT/UPDATE of clause content

### JSONB Indexes
- GIN indexes on all JSONB columns for fast querying
- Supports complex queries like: `WHERE metadata @> '{"template_type": "Strategic_Materiel"}'`

### Soft Deletes
- All major entities have `deleted_at` timestamp
- Queries filtered with `WHERE deleted_at IS NULL`
- Enables audit trail and potential recovery

### Temporal Validity
- Version tables track `effective_from` and `effective_to`
- Support for point-in-time queries
- Enable historical analysis

### Partitioning Strategy
- `audit_log` partitioned by month for performance
- Consider partitioning `contract_clauses` by contract_id for very large deployments

### Row-Level Security (RLS)
- Implement RLS policies based on security clearance
- Filter contracts based on classification level
- Ensure users only see contracts they're assigned to

## Performance Considerations

### Critical Indexes
1. **Clause Dependencies**: Multi-column index on (source_clause_id, target_clause_id, dependency_type)
2. **Contract Clauses**: Composite index on (contract_id, display_order) for efficient ordering
3. **Full-Text Search**: GIN index on clauses.search_vector
4. **JSONB Queries**: GIN indexes on all JSONB columns
5. **Time-Series Queries**: Index on created_at/updated_at with DESC for recent records

### Query Optimization
- Use EXPLAIN ANALYZE for complex queries
- Consider materialized views for dashboard statistics
- Implement caching layer (Redis) for frequently accessed data
- Use connection pooling (pgbouncer)

### Estimated Table Sizes (at scale)
- `clauses`: ~1,000 - 5,000 rows
- `clause_versions`: ~10,000 rows (10 versions per clause average)
- `contracts`: ~10,000 - 50,000 rows (5 years of contracts)
- `contract_clauses`: ~500,000 - 2,500,000 rows (50 clauses per contract average)
- `audit_log`: ~10,000,000+ rows (heavy write load, partition by month)
- `comments`: ~100,000+ rows
- `notifications`: ~500,000+ rows

## Security & Compliance

### Classification-Based Access Control
```sql
-- Example RLS policy for contracts
CREATE POLICY contract_access_policy ON contracts
FOR SELECT
USING (
  classification_level <= (
    SELECT security_clearance
    FROM stakeholders
    WHERE id = current_user_id()
  )
  AND (
    created_by = current_user_id()
    OR EXISTS (
      SELECT 1 FROM contract_stakeholders
      WHERE contract_id = contracts.id
      AND stakeholder_id = current_user_id()
      AND is_active = TRUE
    )
  )
);
```

### Audit Trail Requirements
- All changes logged to `audit_log`
- Track WHO (actor_id), WHAT (action), WHEN (created_at), WHY (change_summary)
- Store old and new values for critical fields
- Immutable audit log (no updates or deletes)

### Data Retention
- Active contracts: Indefinite retention
- Completed contracts: 7 years (Commonwealth Records Disposal Authority)
- Audit logs: 7 years minimum
- Notifications: 90 days after read

## Migration Strategy

### Phase 1: Core Schema
1. Create base tables: templates, clauses, contracts
2. Create version tables
3. Create junction tables
4. Create indexes and constraints

### Phase 2: Advanced Features
1. Add TD/IP framework tables
2. Add compliance and validation tables
3. Add collaboration tables
4. Add AI recommendation tables

### Phase 3: Optimization
1. Implement full-text search
2. Add materialized views
3. Implement partitioning for audit_log
4. Add row-level security policies

### Phase 4: Integration
1. Add document generation tables
2. Add notification system
3. Add workflow state tracking

## Future Enhancements

### Potential Additions
1. **Contract Comparison**: Dedicated tables for storing comparison results
2. **Analytics**: Materialized views for reporting and dashboards
3. **Workflow Engine**: More sophisticated workflow state machine
4. **Version Control**: Git-like branching for contract drafts
5. **AI Training**: Store user feedback on AI recommendations for model improvement
6. **Integration**: Tables for external system synchronization (SAP, financial systems)
7. **Multi-Tenancy**: Add tenant_id to all tables for SaaS deployment

### Scalability Considerations
1. **Sharding**: Shard by contract_id for horizontal scaling
2. **Read Replicas**: Use read replicas for reporting queries
3. **Caching**: Implement Redis for clause library and templates
4. **CDN**: Use CDN for generated documents
5. **Event Sourcing**: Consider event sourcing for complete audit trail

---

**Document Version**: 1.0
**Last Updated**: 2025-10-28
**Author**: Database Design Team
**Status**: Initial Design
