-- ============================================================================
-- ASDEFCON Digital Contract Assembly Platform
-- PostgreSQL Database Schema (DDL)
-- ============================================================================
-- Version: 1.0
-- Database: PostgreSQL 15+
-- Encoding: UTF8
-- Timezone: UTC
-- ============================================================================

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";        -- UUID generation
CREATE EXTENSION IF NOT EXISTS "pgcrypto";         -- Encryption functions
CREATE EXTENSION IF NOT EXISTS "pg_trgm";          -- Trigram matching for fuzzy search
CREATE EXTENSION IF NOT EXISTS "btree_gist";       -- GiST indexes for exclusion constraints

-- ============================================================================
-- CUSTOM TYPES (ENUMS)
-- ============================================================================

-- Template risk profiles
CREATE TYPE risk_profile_enum AS ENUM (
    'LOW',
    'MEDIUM',
    'HIGH',
    'STRATEGIC'
);

-- Clause categories
CREATE TYPE clause_category_enum AS ENUM (
    'MANDATORY',
    'OPTIONAL',
    'PATTERN',
    'CLAUSEBANK'
);

-- Clause types
CREATE TYPE clause_type_enum AS ENUM (
    'GENERAL_CONDITIONS',
    'SPECIAL_CONDITIONS',
    'STATEMENT_OF_WORK',
    'SCHEDULE',
    'ATTACHMENT',
    'ANNEXURE'
);

-- Dependency types
CREATE TYPE dependency_type_enum AS ENUM (
    'PREREQUISITE',
    'MUTUALLY_EXCLUSIVE',
    'CONDITIONAL',
    'REFERENCE',
    'SUPERSEDES'
);

-- Dependency strength
CREATE TYPE dependency_strength_enum AS ENUM (
    'REQUIRED',
    'RECOMMENDED',
    'OPTIONAL'
);

-- Security classification levels
CREATE TYPE classification_level_enum AS ENUM (
    'OFFICIAL',
    'OFFICIAL_SENSITIVE',
    'PROTECTED',
    'SECRET',
    'TOP_SECRET'
);

-- Contract status
CREATE TYPE contract_status_enum AS ENUM (
    'PLANNING',
    'REQUIREMENTS_ANALYSIS',
    'DRAFT_ASSEMBLY',
    'INTERNAL_REVIEW',
    'COMMERCIAL_REVIEW',
    'LEGAL_REVIEW',
    'STAKEHOLDER_REVIEW',
    'FINALIZATION',
    'APPROVAL_WORKFLOW',
    'APPROVED',
    'ACTIVE',
    'AMENDMENT',
    'COMPLETED',
    'CANCELLED'
);

-- Review status
CREATE TYPE review_status_enum AS ENUM (
    'PENDING',
    'UNDER_REVIEW',
    'APPROVED',
    'REJECTED',
    'MODIFIED'
);

-- Document types
CREATE TYPE document_type_enum AS ENUM (
    'FPS',
    'OCD',
    'TECHNICAL_SPEC',
    'VV_FRAMEWORK',
    'ILS_REQUIREMENTS',
    'ASSURANCE_REQUIREMENTS',
    'OTHER'
);

-- Processing status
CREATE TYPE processing_status_enum AS ENUM (
    'PENDING',
    'PROCESSING',
    'COMPLETED',
    'FAILED'
);

-- TD/IP item types
CREATE TYPE tdip_item_type_enum AS ENUM (
    'TECHNICAL_DATA',
    'SOFTWARE',
    'DOCUMENTATION',
    'OTHER'
);

-- TD/IP restriction types
CREATE TYPE tdip_restriction_type_enum AS ENUM (
    'EXPORT_CONTROL',
    'USAGE_LIMITATION',
    'DISTRIBUTION',
    'MODIFICATION',
    'DISCLOSURE',
    'TIME_LIMITATION'
);

-- Compliance rule types
CREATE TYPE compliance_rule_type_enum AS ENUM (
    'THRESHOLD',
    'MANDATORY_CLAUSE',
    'POLICY_REQUIREMENT',
    'VALIDATION',
    'PROHIBITED_ACTION',
    'DOCUMENTATION'
);

-- Severity levels
CREATE TYPE severity_enum AS ENUM (
    'ERROR',
    'WARNING',
    'INFO',
    'SUCCESS'
);

-- Review types
CREATE TYPE review_type_enum AS ENUM (
    'INTERNAL',
    'COMMERCIAL',
    'LEGAL',
    'TECHNICAL',
    'ILS',
    'CAPABILITY_SPONSOR',
    'APPROVAL'
);

-- Review outcome
CREATE TYPE review_outcome_enum AS ENUM (
    'APPROVED',
    'APPROVED_WITH_CHANGES',
    'REJECTED',
    'DEFERRED'
);

-- Priority levels
CREATE TYPE priority_enum AS ENUM (
    'LOW',
    'MEDIUM',
    'HIGH',
    'URGENT'
);

-- Comment types
CREATE TYPE comment_type_enum AS ENUM (
    'GENERAL',
    'ISSUE',
    'SUGGESTION',
    'QUESTION',
    'APPROVAL'
);

-- Approval stages
CREATE TYPE approval_stage_enum AS ENUM (
    'INITIAL_DRAFT',
    'POST_COMMERCIAL_REVIEW',
    'POST_LEGAL_REVIEW',
    'FINAL_APPROVAL',
    'VARIATION_APPROVAL'
);

-- Approval decisions
CREATE TYPE approval_decision_enum AS ENUM (
    'APPROVED',
    'REJECTED',
    'DEFERRED'
);

-- Requirement types
CREATE TYPE requirement_type_enum AS ENUM (
    'DELIVERABLE',
    'MILESTONE',
    'PERFORMANCE',
    'TECHNICAL',
    'QUALITY',
    'SUSTAINMENT',
    'SECURITY',
    'OTHER'
);

-- Mapping types
CREATE TYPE mapping_type_enum AS ENUM (
    'DIRECT',
    'INDIRECT',
    'SUGGESTED',
    'ALTERNATIVE'
);

-- AI recommendation types
CREATE TYPE ai_recommendation_type_enum AS ENUM (
    'CLAUSE_INCLUSION',
    'CLAUSE_EXCLUSION',
    'TEMPLATE_SELECTION',
    'DEPENDENCY_WARNING',
    'COMPLIANCE_ALERT',
    'PARAMETER_VALUE'
);

-- Recommendation status
CREATE TYPE recommendation_status_enum AS ENUM (
    'PENDING',
    'ACCEPTED',
    'REJECTED',
    'MODIFIED'
);

-- Generated document types
CREATE TYPE generated_document_type_enum AS ENUM (
    'CONDITIONS_OF_TENDER',
    'CONDITIONS_OF_CONTRACT',
    'STATEMENT_OF_WORK',
    'TDSR_SCHEDULE',
    'PRICING_WORKBOOK',
    'FULL_CONTRACT_PACKAGE'
);

-- Generation status
CREATE TYPE generation_status_enum AS ENUM (
    'PENDING',
    'GENERATING',
    'COMPLETED',
    'FAILED'
);

-- Notification types
CREATE TYPE notification_type_enum AS ENUM (
    'ASSIGNMENT',
    'REVIEW_REQUEST',
    'COMMENT_MENTION',
    'APPROVAL_REQUIRED',
    'STATUS_CHANGE',
    'DEADLINE_REMINDER',
    'VALIDATION_ALERT',
    'SYSTEM'
);

-- Security clearance levels
CREATE TYPE security_clearance_enum AS ENUM (
    'BASELINE',
    'NV1',
    'NV2',
    'PV'
);

-- Parameter types
CREATE TYPE parameter_type_enum AS ENUM (
    'TEXT',
    'NUMBER',
    'DATE',
    'CURRENCY',
    'SELECT',
    'BOOLEAN'
);

-- Actor types for audit
CREATE TYPE actor_type_enum AS ENUM (
    'USER',
    'SYSTEM',
    'AI'
);

-- Validation types
CREATE TYPE validation_type_enum AS ENUM (
    'COMPLIANCE_CHECK',
    'DEPENDENCY_CHECK',
    'COMPLETENESS_CHECK',
    'THRESHOLD_CHECK',
    'CUSTOM'
);

-- ============================================================================
-- CORE TABLES
-- ============================================================================

-- ----------------------------------------------------------------------------
-- Stakeholders (Users)
-- ----------------------------------------------------------------------------
CREATE TABLE stakeholders (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    auth_provider_id VARCHAR(255) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    display_name VARCHAR(255),
    phone VARCHAR(50),
    organization_unit VARCHAR(255),
    position_title VARCHAR(255),
    security_clearance security_clearance_enum,
    is_active BOOLEAN DEFAULT TRUE NOT NULL,
    last_login_at TIMESTAMP WITH TIME ZONE,
    metadata JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    deleted_at TIMESTAMP WITH TIME ZONE,

    CONSTRAINT stakeholders_email_check CHECK (email ~* '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$')
);

COMMENT ON TABLE stakeholders IS 'Users of the ASDEFCON platform (contract managers, reviewers, approvers)';
COMMENT ON COLUMN stakeholders.auth_provider_id IS 'External identity provider ID (e.g., Azure AD object ID)';
COMMENT ON COLUMN stakeholders.security_clearance IS 'Australian government security clearance level';

CREATE INDEX idx_stakeholders_auth_id ON stakeholders(auth_provider_id);
CREATE INDEX idx_stakeholders_email ON stakeholders(email) WHERE deleted_at IS NULL;
CREATE INDEX idx_stakeholders_active ON stakeholders(is_active) WHERE deleted_at IS NULL;
CREATE INDEX idx_stakeholders_clearance ON stakeholders(security_clearance);

-- ----------------------------------------------------------------------------
-- Roles
-- ----------------------------------------------------------------------------
CREATE TABLE roles (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    role_name VARCHAR(100) UNIQUE NOT NULL,
    display_name VARCHAR(255) NOT NULL,
    description TEXT,
    permissions JSONB NOT NULL DEFAULT '[]'::jsonb,
    is_system_role BOOLEAN DEFAULT FALSE NOT NULL,
    is_active BOOLEAN DEFAULT TRUE NOT NULL,
    metadata JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);

COMMENT ON TABLE roles IS 'User roles with associated permissions';
COMMENT ON COLUMN roles.permissions IS 'Array of permission strings, e.g., ["contracts.read", "contracts.write"]';
COMMENT ON COLUMN roles.is_system_role IS 'System roles cannot be deleted or modified';

CREATE INDEX idx_roles_name ON roles(role_name);
CREATE INDEX idx_roles_active ON roles(is_active);

-- ----------------------------------------------------------------------------
-- Templates
-- ----------------------------------------------------------------------------
CREATE TABLE templates (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    template_type VARCHAR(100) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    current_version VARCHAR(20),
    risk_profile risk_profile_enum NOT NULL,
    is_active BOOLEAN DEFAULT TRUE NOT NULL,
    metadata JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    created_by UUID REFERENCES stakeholders(id),
    updated_by UUID REFERENCES stakeholders(id),
    deleted_at TIMESTAMP WITH TIME ZONE
);

COMMENT ON TABLE templates IS 'ASDEFCON template types (Strategic Materiel, Complex Services, etc.)';
COMMENT ON COLUMN templates.metadata IS 'Usage guidance, applicability notes, typical value ranges';

CREATE INDEX idx_templates_type ON templates(template_type);
CREATE INDEX idx_templates_is_active ON templates(is_active) WHERE deleted_at IS NULL;
CREATE INDEX idx_templates_metadata ON templates USING GIN(metadata);

-- ----------------------------------------------------------------------------
-- Template Versions
-- ----------------------------------------------------------------------------
CREATE TABLE template_versions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    template_id UUID NOT NULL REFERENCES templates(id) ON DELETE CASCADE,
    version_number VARCHAR(20) NOT NULL,
    effective_from TIMESTAMP WITH TIME ZONE NOT NULL,
    effective_to TIMESTAMP WITH TIME ZONE,
    change_summary TEXT,
    change_table JSONB DEFAULT '{}'::jsonb,
    is_current BOOLEAN DEFAULT FALSE NOT NULL,
    metadata JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    created_by UUID REFERENCES stakeholders(id),

    CONSTRAINT template_versions_unique UNIQUE (template_id, version_number),
    CONSTRAINT template_versions_dates_check CHECK (effective_to IS NULL OR effective_to > effective_from)
);

COMMENT ON TABLE template_versions IS 'Version history for ASDEFCON templates';
COMMENT ON COLUMN template_versions.change_table IS 'Detailed changes from previous version';

CREATE INDEX idx_template_versions_template ON template_versions(template_id, version_number);
CREATE INDEX idx_template_versions_current ON template_versions(template_id, is_current) WHERE is_current = TRUE;
CREATE INDEX idx_template_versions_effective ON template_versions(effective_from, effective_to);

-- Ensure only one current version per template
CREATE UNIQUE INDEX idx_template_versions_one_current
ON template_versions(template_id)
WHERE is_current = TRUE;

-- ----------------------------------------------------------------------------
-- Clauses
-- ----------------------------------------------------------------------------
CREATE TABLE clauses (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    identifier VARCHAR(50) NOT NULL,
    title VARCHAR(500) NOT NULL,
    category clause_category_enum NOT NULL,
    clause_type clause_type_enum,
    current_version_id UUID,
    is_active BOOLEAN DEFAULT TRUE NOT NULL,
    search_vector TSVECTOR,
    metadata JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    created_by UUID REFERENCES stakeholders(id),
    updated_by UUID REFERENCES stakeholders(id),
    deleted_at TIMESTAMP WITH TIME ZONE
);

COMMENT ON TABLE clauses IS 'Master clause library';
COMMENT ON COLUMN clauses.identifier IS 'Clause number, e.g., "5.2", "10.3.4", "GC-01"';
COMMENT ON COLUMN clauses.search_vector IS 'Full-text search vector (auto-updated via trigger)';
COMMENT ON COLUMN clauses.metadata IS 'Drafter notes, guidance, typical parameters, related policies';

CREATE INDEX idx_clauses_identifier ON clauses(identifier);
CREATE INDEX idx_clauses_category ON clauses(category);
CREATE INDEX idx_clauses_search ON clauses USING GIN(search_vector);
CREATE INDEX idx_clauses_active ON clauses(is_active) WHERE deleted_at IS NULL;
CREATE INDEX idx_clauses_metadata ON clauses USING GIN(metadata);

CREATE UNIQUE INDEX idx_clauses_identifier_unique
ON clauses(identifier)
WHERE deleted_at IS NULL;

-- ----------------------------------------------------------------------------
-- Clause Versions
-- ----------------------------------------------------------------------------
CREATE TABLE clause_versions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    clause_id UUID NOT NULL REFERENCES clauses(id) ON DELETE CASCADE,
    version_number INTEGER NOT NULL,
    content TEXT NOT NULL,
    content_html TEXT,
    effective_from TIMESTAMP WITH TIME ZONE NOT NULL,
    effective_to TIMESTAMP WITH TIME ZONE,
    change_reason TEXT,
    is_current BOOLEAN DEFAULT FALSE NOT NULL,
    metadata JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    created_by UUID REFERENCES stakeholders(id),

    CONSTRAINT clause_versions_unique UNIQUE (clause_id, version_number),
    CONSTRAINT clause_versions_dates_check CHECK (effective_to IS NULL OR effective_to > effective_from)
);

COMMENT ON TABLE clause_versions IS 'Version history for clause content';
COMMENT ON COLUMN clause_versions.content IS 'Full clause text with parameter placeholders like {{parameter_name}}';
COMMENT ON COLUMN clause_versions.metadata IS 'Change type, policy references, affected templates';

CREATE INDEX idx_clause_versions_clause ON clause_versions(clause_id, version_number);
CREATE INDEX idx_clause_versions_current ON clause_versions(clause_id, is_current) WHERE is_current = TRUE;
CREATE INDEX idx_clause_versions_effective ON clause_versions(effective_from, effective_to);

-- Ensure only one current version per clause
CREATE UNIQUE INDEX idx_clause_versions_one_current
ON clause_versions(clause_id)
WHERE is_current = TRUE;

-- Add FK for current_version_id (must be added after clause_versions is created)
ALTER TABLE clauses
ADD CONSTRAINT fk_clauses_current_version
FOREIGN KEY (current_version_id) REFERENCES clause_versions(id);

-- ----------------------------------------------------------------------------
-- Clause Dependencies (Graph structure)
-- ----------------------------------------------------------------------------
CREATE TABLE clause_dependencies (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    source_clause_id UUID NOT NULL REFERENCES clauses(id) ON DELETE CASCADE,
    target_clause_id UUID NOT NULL REFERENCES clauses(id) ON DELETE CASCADE,
    dependency_type dependency_type_enum NOT NULL,
    condition JSONB,
    strength dependency_strength_enum NOT NULL,
    description TEXT,
    metadata JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    created_by UUID REFERENCES stakeholders(id),
    deleted_at TIMESTAMP WITH TIME ZONE,

    CONSTRAINT clause_deps_no_self_reference CHECK (source_clause_id != target_clause_id)
);

COMMENT ON TABLE clause_dependencies IS 'Directed graph of clause relationships and dependencies';
COMMENT ON COLUMN clause_dependencies.condition IS 'JSON expression defining when dependency applies';
COMMENT ON COLUMN clause_dependencies.dependency_type IS 'PREREQUISITE, MUTUALLY_EXCLUSIVE, CONDITIONAL, REFERENCE, SUPERSEDES';

CREATE INDEX idx_clause_deps_source ON clause_dependencies(source_clause_id);
CREATE INDEX idx_clause_deps_target ON clause_dependencies(target_clause_id);
CREATE INDEX idx_clause_deps_type ON clause_dependencies(dependency_type);
CREATE INDEX idx_clause_deps_condition ON clause_dependencies USING GIN(condition);

CREATE UNIQUE INDEX idx_clause_deps_unique
ON clause_dependencies(source_clause_id, target_clause_id, dependency_type)
WHERE deleted_at IS NULL;

-- ----------------------------------------------------------------------------
-- Template Clauses (Junction)
-- ----------------------------------------------------------------------------
CREATE TABLE template_clauses (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    template_id UUID NOT NULL REFERENCES templates(id) ON DELETE CASCADE,
    template_version_id UUID NOT NULL REFERENCES template_versions(id) ON DELETE CASCADE,
    clause_id UUID NOT NULL REFERENCES clauses(id) ON DELETE CASCADE,
    is_mandatory BOOLEAN DEFAULT FALSE NOT NULL,
    is_core BOOLEAN DEFAULT FALSE NOT NULL,
    display_order INTEGER NOT NULL,
    section VARCHAR(100),
    applicability_condition JSONB,
    metadata JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    deleted_at TIMESTAMP WITH TIME ZONE
);

COMMENT ON TABLE template_clauses IS 'Maps clauses to template versions';
COMMENT ON COLUMN template_clauses.is_core IS 'Core clauses cannot be deleted without specialist advice';
COMMENT ON COLUMN template_clauses.applicability_condition IS 'Conditions when this clause applies in this template';

CREATE INDEX idx_template_clauses_template ON template_clauses(template_id, template_version_id);
CREATE INDEX idx_template_clauses_clause ON template_clauses(clause_id);
CREATE INDEX idx_template_clauses_order ON template_clauses(template_id, display_order);
CREATE INDEX idx_template_clauses_mandatory ON template_clauses(template_id, is_mandatory);

-- ----------------------------------------------------------------------------
-- Clause Parameters
-- ----------------------------------------------------------------------------
CREATE TABLE clause_parameters (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    clause_id UUID NOT NULL REFERENCES clauses(id) ON DELETE CASCADE,
    parameter_name VARCHAR(100) NOT NULL,
    parameter_type parameter_type_enum NOT NULL,
    display_label VARCHAR(255) NOT NULL,
    help_text TEXT,
    default_value TEXT,
    validation_rules JSONB DEFAULT '{}'::jsonb,
    options JSONB,
    display_order INTEGER,
    metadata JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    deleted_at TIMESTAMP WITH TIME ZONE
);

COMMENT ON TABLE clause_parameters IS 'Parameterizable fields within clauses';
COMMENT ON COLUMN clause_parameters.options IS 'For SELECT type, list of valid options';
COMMENT ON COLUMN clause_parameters.validation_rules IS 'Min, max, regex, required, etc.';

CREATE INDEX idx_clause_params_clause ON clause_parameters(clause_id);
CREATE INDEX idx_clause_params_name ON clause_parameters(clause_id, parameter_name);

CREATE UNIQUE INDEX idx_clause_params_unique
ON clause_parameters(clause_id, parameter_name)
WHERE deleted_at IS NULL;

-- ----------------------------------------------------------------------------
-- Contracts
-- ----------------------------------------------------------------------------
CREATE TABLE contracts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    contract_number VARCHAR(100) UNIQUE,
    project_name VARCHAR(500) NOT NULL,
    project_number VARCHAR(100),
    template_id UUID NOT NULL REFERENCES templates(id),
    template_version_id UUID NOT NULL REFERENCES template_versions(id),
    contract_value DECIMAL(20, 2),
    contract_value_currency VARCHAR(3) DEFAULT 'AUD',
    classification_level classification_level_enum NOT NULL,
    status contract_status_enum NOT NULL DEFAULT 'PLANNING',
    contract_type VARCHAR(100),
    contractor_name VARCHAR(500),
    contract_start_date DATE,
    contract_end_date DATE,
    current_version INTEGER DEFAULT 1 NOT NULL,
    description TEXT,
    metadata JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    created_by UUID NOT NULL REFERENCES stakeholders(id),
    updated_by UUID REFERENCES stakeholders(id),
    deleted_at TIMESTAMP WITH TIME ZONE,

    CONSTRAINT contracts_value_positive CHECK (contract_value IS NULL OR contract_value >= 0),
    CONSTRAINT contracts_dates_valid CHECK (contract_end_date IS NULL OR contract_end_date > contract_start_date)
);

COMMENT ON TABLE contracts IS 'Draft and active contracts';
COMMENT ON COLUMN contracts.metadata IS 'Capability sponsor, acquisition category, program office, security requirements';

CREATE INDEX idx_contracts_number ON contracts(contract_number) WHERE contract_number IS NOT NULL;
CREATE INDEX idx_contracts_project ON contracts(project_number);
CREATE INDEX idx_contracts_template ON contracts(template_id);
CREATE INDEX idx_contracts_status ON contracts(status);
CREATE INDEX idx_contracts_classification ON contracts(classification_level);
CREATE INDEX idx_contracts_created_by ON contracts(created_by);
CREATE INDEX idx_contracts_metadata ON contracts USING GIN(metadata);

-- ----------------------------------------------------------------------------
-- Contract Versions
-- ----------------------------------------------------------------------------
CREATE TABLE contract_versions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    contract_id UUID NOT NULL REFERENCES contracts(id) ON DELETE CASCADE,
    version_number INTEGER NOT NULL,
    snapshot_data JSONB NOT NULL,
    change_summary TEXT,
    is_approved BOOLEAN DEFAULT FALSE NOT NULL,
    approved_by UUID REFERENCES stakeholders(id),
    approved_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    created_by UUID NOT NULL REFERENCES stakeholders(id),

    CONSTRAINT contract_versions_unique UNIQUE (contract_id, version_number)
);

COMMENT ON TABLE contract_versions IS 'Snapshots of contract state at each version';
COMMENT ON COLUMN contract_versions.snapshot_data IS 'Complete snapshot including all clauses and customizations';

CREATE INDEX idx_contract_versions_contract ON contract_versions(contract_id, version_number);
CREATE INDEX idx_contract_versions_approved ON contract_versions(is_approved);

-- ----------------------------------------------------------------------------
-- Contract Clauses (Junction)
-- ----------------------------------------------------------------------------
CREATE TABLE contract_clauses (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    contract_id UUID NOT NULL REFERENCES contracts(id) ON DELETE CASCADE,
    clause_id UUID NOT NULL REFERENCES clauses(id) ON DELETE CASCADE,
    clause_version_id UUID NOT NULL REFERENCES clause_versions(id),
    display_order INTEGER NOT NULL,
    is_customized BOOLEAN DEFAULT FALSE NOT NULL,
    customized_content TEXT,
    parameter_values JSONB DEFAULT '{}'::jsonb,
    inclusion_reason TEXT,
    review_status review_status_enum DEFAULT 'PENDING' NOT NULL,
    section VARCHAR(100),
    subsection VARCHAR(100),
    metadata JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    created_by UUID REFERENCES stakeholders(id),
    updated_by UUID REFERENCES stakeholders(id),
    deleted_at TIMESTAMP WITH TIME ZONE
);

COMMENT ON TABLE contract_clauses IS 'Clauses included in contracts with customizations';
COMMENT ON COLUMN contract_clauses.parameter_values IS 'Values for parameterized fields';
COMMENT ON COLUMN contract_clauses.metadata IS 'Responsible reviewer, last review date, comments count';

CREATE INDEX idx_contract_clauses_contract ON contract_clauses(contract_id, display_order);
CREATE INDEX idx_contract_clauses_clause ON contract_clauses(clause_id);
CREATE INDEX idx_contract_clauses_status ON contract_clauses(contract_id, review_status);
CREATE INDEX idx_contract_clauses_params ON contract_clauses USING GIN(parameter_values);

CREATE UNIQUE INDEX idx_contract_clauses_unique
ON contract_clauses(contract_id, clause_id)
WHERE deleted_at IS NULL;

-- ----------------------------------------------------------------------------
-- Contract Documents
-- ----------------------------------------------------------------------------
CREATE TABLE contract_documents (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    contract_id UUID NOT NULL REFERENCES contracts(id) ON DELETE CASCADE,
    document_type document_type_enum NOT NULL,
    filename VARCHAR(500) NOT NULL,
    file_path VARCHAR(1000) NOT NULL,
    file_size BIGINT NOT NULL,
    mime_type VARCHAR(100),
    classification_level classification_level_enum,
    is_processed BOOLEAN DEFAULT FALSE NOT NULL,
    processing_status processing_status_enum DEFAULT 'PENDING' NOT NULL,
    processing_error TEXT,
    extracted_text TEXT,
    metadata JSONB DEFAULT '{}'::jsonb,
    uploaded_by UUID NOT NULL REFERENCES stakeholders(id),
    uploaded_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    deleted_at TIMESTAMP WITH TIME ZONE,

    CONSTRAINT contract_docs_size_positive CHECK (file_size > 0)
);

COMMENT ON TABLE contract_documents IS 'Uploaded source documents (FPS, OCD, technical specs)';
COMMENT ON COLUMN contract_documents.metadata IS 'Page count, extraction confidence, key entities extracted';

CREATE INDEX idx_contract_docs_contract ON contract_documents(contract_id);
CREATE INDEX idx_contract_docs_type ON contract_documents(document_type);
CREATE INDEX idx_contract_docs_status ON contract_documents(processing_status);

-- ============================================================================
-- TD/IP FRAMEWORK TABLES
-- ============================================================================

-- ----------------------------------------------------------------------------
-- TD/IP Categories
-- ----------------------------------------------------------------------------
CREATE TABLE tdip_categories (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    category_code VARCHAR(10) UNIQUE NOT NULL,
    category_name VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    default_ownership VARCHAR(100),
    default_licensing_rights TEXT,
    display_order INTEGER NOT NULL,
    is_active BOOLEAN DEFAULT TRUE NOT NULL,
    metadata JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);

COMMENT ON TABLE tdip_categories IS 'The 6 mutually exclusive TD/IP categories (5.2-5.7)';
COMMENT ON COLUMN tdip_categories.metadata IS 'Typical use cases, licensing templates';

CREATE INDEX idx_tdip_categories_code ON tdip_categories(category_code);
CREATE INDEX idx_tdip_categories_active ON tdip_categories(is_active);

-- ----------------------------------------------------------------------------
-- TD/IP Items
-- ----------------------------------------------------------------------------
CREATE TABLE tdip_items (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    contract_id UUID NOT NULL REFERENCES contracts(id) ON DELETE CASCADE,
    tdip_category_id UUID NOT NULL REFERENCES tdip_categories(id),
    item_name VARCHAR(500) NOT NULL,
    item_type tdip_item_type_enum NOT NULL,
    description TEXT,
    classification_level classification_level_enum,
    ownership VARCHAR(100) NOT NULL,
    licensing_terms TEXT,
    usage_rights TEXT,
    sublicensing_permitted BOOLEAN DEFAULT FALSE NOT NULL,
    commercial_exploitation_rights TEXT,
    national_security_considerations TEXT,
    metadata JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    created_by UUID REFERENCES stakeholders(id),
    deleted_at TIMESTAMP WITH TIME ZONE
);

COMMENT ON TABLE tdip_items IS 'Technical data and software items with licensing details';
COMMENT ON COLUMN tdip_items.metadata IS 'Deliverable schedule, maintenance rights, source code access';

CREATE INDEX idx_tdip_items_contract ON tdip_items(contract_id);
CREATE INDEX idx_tdip_items_category ON tdip_items(tdip_category_id);
CREATE INDEX idx_tdip_items_type ON tdip_items(item_type);
CREATE INDEX idx_tdip_items_classification ON tdip_items(classification_level);

CREATE UNIQUE INDEX idx_tdip_items_unique
ON tdip_items(contract_id, item_name)
WHERE deleted_at IS NULL;

-- ----------------------------------------------------------------------------
-- TD/IP Restrictions
-- ----------------------------------------------------------------------------
CREATE TABLE tdip_restrictions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    tdip_item_id UUID NOT NULL REFERENCES tdip_items(id) ON DELETE CASCADE,
    restriction_type tdip_restriction_type_enum NOT NULL,
    description TEXT NOT NULL,
    restriction_details JSONB DEFAULT '{}'::jsonb,
    applies_from TIMESTAMP WITH TIME ZONE,
    applies_to TIMESTAMP WITH TIME ZONE,
    is_active BOOLEAN DEFAULT TRUE NOT NULL,
    metadata JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    deleted_at TIMESTAMP WITH TIME ZONE
);

COMMENT ON TABLE tdip_restrictions IS 'Restrictions on TD/IP items (export, usage, distribution, etc.)';
COMMENT ON COLUMN tdip_restrictions.restriction_details IS 'Structured restriction data';

CREATE INDEX idx_tdip_restrictions_item ON tdip_restrictions(tdip_item_id);
CREATE INDEX idx_tdip_restrictions_type ON tdip_restrictions(restriction_type);
CREATE INDEX idx_tdip_restrictions_active ON tdip_restrictions(is_active) WHERE deleted_at IS NULL;

-- ============================================================================
-- COMPLIANCE & VALIDATION TABLES
-- ============================================================================

-- ----------------------------------------------------------------------------
-- Compliance Rules
-- ----------------------------------------------------------------------------
CREATE TABLE compliance_rules (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    rule_code VARCHAR(100) UNIQUE NOT NULL,
    rule_name VARCHAR(255) NOT NULL,
    rule_type compliance_rule_type_enum NOT NULL,
    description TEXT NOT NULL,
    rule_expression JSONB NOT NULL,
    applicable_templates TEXT[],
    applicable_contract_types TEXT[],
    severity severity_enum NOT NULL,
    error_message TEXT NOT NULL,
    remediation_guidance TEXT,
    legislative_reference TEXT,
    is_active BOOLEAN DEFAULT TRUE NOT NULL,
    effective_from DATE NOT NULL,
    effective_to DATE,
    metadata JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    created_by UUID REFERENCES stakeholders(id),
    deleted_at TIMESTAMP WITH TIME ZONE
);

COMMENT ON TABLE compliance_rules IS 'Rules for CPRs, Defence policies, and thresholds';
COMMENT ON COLUMN compliance_rules.rule_expression IS 'JSON-based rule logic for evaluation';
COMMENT ON COLUMN compliance_rules.metadata IS 'Policy URL, related rules, exemption criteria';

CREATE INDEX idx_compliance_rules_code ON compliance_rules(rule_code);
CREATE INDEX idx_compliance_rules_type ON compliance_rules(rule_type);
CREATE INDEX idx_compliance_rules_severity ON compliance_rules(severity);
CREATE INDEX idx_compliance_rules_active ON compliance_rules(is_active) WHERE deleted_at IS NULL;
CREATE INDEX idx_compliance_rules_expression ON compliance_rules USING GIN(rule_expression);
CREATE INDEX idx_compliance_rules_templates ON compliance_rules USING GIN(applicable_templates);

-- ----------------------------------------------------------------------------
-- Threshold Rules
-- ----------------------------------------------------------------------------
CREATE TABLE threshold_rules (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    threshold_name VARCHAR(255) NOT NULL,
    threshold_value DECIMAL(20, 2) NOT NULL,
    threshold_currency VARCHAR(3) DEFAULT 'AUD',
    description TEXT,
    applicable_context VARCHAR(50),
    triggered_actions JSONB NOT NULL,
    effective_from DATE NOT NULL,
    effective_to DATE,
    is_active BOOLEAN DEFAULT TRUE NOT NULL,
    metadata JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);

COMMENT ON TABLE threshold_rules IS 'Contract value-based threshold rules';
COMMENT ON COLUMN threshold_rules.triggered_actions IS 'Actions when threshold is met/exceeded';

CREATE INDEX idx_threshold_rules_value ON threshold_rules(threshold_value);
CREATE INDEX idx_threshold_rules_context ON threshold_rules(applicable_context);
CREATE INDEX idx_threshold_rules_active ON threshold_rules(is_active) WHERE deleted_at IS NULL;

-- ----------------------------------------------------------------------------
-- Validation Results
-- ----------------------------------------------------------------------------
CREATE TABLE validation_results (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    contract_id UUID NOT NULL REFERENCES contracts(id) ON DELETE CASCADE,
    validation_run_id UUID NOT NULL,
    rule_id UUID REFERENCES compliance_rules(id),
    validation_type validation_type_enum NOT NULL,
    severity severity_enum NOT NULL,
    message TEXT NOT NULL,
    details JSONB DEFAULT '{}'::jsonb,
    is_resolved BOOLEAN DEFAULT FALSE NOT NULL,
    resolved_by UUID REFERENCES stakeholders(id),
    resolved_at TIMESTAMP WITH TIME ZONE,
    resolution_notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);

COMMENT ON TABLE validation_results IS 'Results of compliance and validation checks';
COMMENT ON COLUMN validation_results.validation_run_id IS 'Groups results from same validation run';
COMMENT ON COLUMN validation_results.details IS 'Additional context, affected clauses, remediation steps';

CREATE INDEX idx_validation_results_contract ON validation_results(contract_id, validation_run_id);
CREATE INDEX idx_validation_results_rule ON validation_results(rule_id);
CREATE INDEX idx_validation_results_severity ON validation_results(severity, is_resolved);
CREATE INDEX idx_validation_results_run ON validation_results(validation_run_id);

-- ============================================================================
-- COLLABORATION & WORKFLOW TABLES
-- ============================================================================

-- ----------------------------------------------------------------------------
-- Contract Stakeholders (Junction)
-- ----------------------------------------------------------------------------
CREATE TABLE contract_stakeholders (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    contract_id UUID NOT NULL REFERENCES contracts(id) ON DELETE CASCADE,
    stakeholder_id UUID NOT NULL REFERENCES stakeholders(id) ON DELETE CASCADE,
    role_id UUID NOT NULL REFERENCES roles(id),
    assigned_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    assigned_by UUID NOT NULL REFERENCES stakeholders(id),
    removed_at TIMESTAMP WITH TIME ZONE,
    removed_by UUID REFERENCES stakeholders(id),
    is_active BOOLEAN DEFAULT TRUE NOT NULL,
    metadata JSONB DEFAULT '{}'::jsonb
);

COMMENT ON TABLE contract_stakeholders IS 'Maps stakeholders to contracts with roles';
COMMENT ON COLUMN contract_stakeholders.metadata IS 'Responsibilities, delegation notes';

CREATE INDEX idx_contract_stakeholders_contract ON contract_stakeholders(contract_id, is_active);
CREATE INDEX idx_contract_stakeholders_stakeholder ON contract_stakeholders(stakeholder_id, is_active);
CREATE INDEX idx_contract_stakeholders_role ON contract_stakeholders(role_id);

CREATE UNIQUE INDEX idx_contract_stakeholders_unique
ON contract_stakeholders(contract_id, stakeholder_id, role_id)
WHERE is_active = TRUE;

-- ----------------------------------------------------------------------------
-- Reviews
-- ----------------------------------------------------------------------------
CREATE TABLE reviews (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    contract_id UUID NOT NULL REFERENCES contracts(id) ON DELETE CASCADE,
    review_type review_type_enum NOT NULL,
    assigned_to UUID NOT NULL REFERENCES stakeholders(id),
    assigned_by UUID NOT NULL REFERENCES stakeholders(id),
    status review_status_enum DEFAULT 'PENDING' NOT NULL,
    priority priority_enum DEFAULT 'MEDIUM',
    due_date TIMESTAMP WITH TIME ZONE,
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    outcome review_outcome_enum,
    comments TEXT,
    metadata JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);

COMMENT ON TABLE reviews IS 'Review cycles for contracts (commercial, legal, technical, etc.)';
COMMENT ON COLUMN reviews.metadata IS 'Sections to review, specific focus areas';

CREATE INDEX idx_reviews_contract ON reviews(contract_id, status);
CREATE INDEX idx_reviews_assigned_to ON reviews(assigned_to, status);
CREATE INDEX idx_reviews_type ON reviews(review_type);
CREATE INDEX idx_reviews_due_date ON reviews(due_date) WHERE status != 'APPROVED' AND status != 'REJECTED';

-- ----------------------------------------------------------------------------
-- Comments
-- ----------------------------------------------------------------------------
CREATE TABLE comments (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    contract_id UUID NOT NULL REFERENCES contracts(id) ON DELETE CASCADE,
    contract_clause_id UUID REFERENCES contract_clauses(id) ON DELETE CASCADE,
    parent_comment_id UUID REFERENCES comments(id) ON DELETE CASCADE,
    author_id UUID NOT NULL REFERENCES stakeholders(id),
    comment_type comment_type_enum DEFAULT 'GENERAL' NOT NULL,
    content TEXT NOT NULL,
    is_resolved BOOLEAN DEFAULT FALSE NOT NULL,
    resolved_by UUID REFERENCES stakeholders(id),
    resolved_at TIMESTAMP WITH TIME ZONE,
    metadata JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    deleted_at TIMESTAMP WITH TIME ZONE
);

COMMENT ON TABLE comments IS 'Comments and discussions on contracts and clauses';
COMMENT ON COLUMN comments.parent_comment_id IS 'For threaded discussions';
COMMENT ON COLUMN comments.metadata IS 'Mentions (array of stakeholder IDs), attachments';

CREATE INDEX idx_comments_contract ON comments(contract_id, created_at DESC);
CREATE INDEX idx_comments_clause ON comments(contract_clause_id);
CREATE INDEX idx_comments_author ON comments(author_id);
CREATE INDEX idx_comments_parent ON comments(parent_comment_id);
CREATE INDEX idx_comments_unresolved ON comments(is_resolved) WHERE is_resolved = FALSE;

-- ----------------------------------------------------------------------------
-- Approvals
-- ----------------------------------------------------------------------------
CREATE TABLE approvals (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    contract_id UUID NOT NULL REFERENCES contracts(id) ON DELETE CASCADE,
    contract_version_id UUID NOT NULL REFERENCES contract_versions(id),
    approval_stage approval_stage_enum NOT NULL,
    approver_id UUID NOT NULL REFERENCES stakeholders(id),
    decision approval_decision_enum NOT NULL,
    decision_date TIMESTAMP WITH TIME ZONE NOT NULL,
    comments TEXT,
    conditions TEXT,
    metadata JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,

    CONSTRAINT approvals_unique UNIQUE (contract_id, contract_version_id, approval_stage, approver_id)
);

COMMENT ON TABLE approvals IS 'Approval decisions at various stages';
COMMENT ON COLUMN approvals.conditions IS 'Any conditions attached to approval';

CREATE INDEX idx_approvals_contract ON approvals(contract_id, approval_stage);
CREATE INDEX idx_approvals_version ON approvals(contract_version_id);
CREATE INDEX idx_approvals_approver ON approvals(approver_id);
CREATE INDEX idx_approvals_decision ON approvals(decision);

-- ============================================================================
-- AI & REQUIREMENTS TABLES
-- ============================================================================

-- ----------------------------------------------------------------------------
-- Requirement Extractions
-- ----------------------------------------------------------------------------
CREATE TABLE requirement_extractions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    contract_id UUID NOT NULL REFERENCES contracts(id) ON DELETE CASCADE,
    document_id UUID NOT NULL REFERENCES contract_documents(id) ON DELETE CASCADE,
    requirement_text TEXT NOT NULL,
    requirement_type requirement_type_enum,
    extracted_entities JSONB DEFAULT '{}'::jsonb,
    confidence_score DECIMAL(3, 2),
    page_number INTEGER,
    section_reference VARCHAR(255),
    is_verified BOOLEAN DEFAULT FALSE NOT NULL,
    verified_by UUID REFERENCES stakeholders(id),
    verified_at TIMESTAMP WITH TIME ZONE,
    metadata JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    created_by VARCHAR(100) NOT NULL,

    CONSTRAINT req_extractions_confidence_range CHECK (confidence_score IS NULL OR (confidence_score >= 0 AND confidence_score <= 1))
);

COMMENT ON TABLE requirement_extractions IS 'AI-extracted requirements from source documents';
COMMENT ON COLUMN requirement_extractions.extracted_entities IS 'Structured extraction: dates, values, references';
COMMENT ON COLUMN requirement_extractions.created_by IS '"AI" or stakeholder_id';
COMMENT ON COLUMN requirement_extractions.metadata IS 'AI model version, extraction method';

CREATE INDEX idx_req_extractions_contract ON requirement_extractions(contract_id);
CREATE INDEX idx_req_extractions_document ON requirement_extractions(document_id);
CREATE INDEX idx_req_extractions_type ON requirement_extractions(requirement_type);
CREATE INDEX idx_req_extractions_confidence ON requirement_extractions(confidence_score);
CREATE INDEX idx_req_extractions_verified ON requirement_extractions(is_verified);

-- ----------------------------------------------------------------------------
-- Requirement Clause Mappings
-- ----------------------------------------------------------------------------
CREATE TABLE requirement_clause_mappings (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    requirement_extraction_id UUID NOT NULL REFERENCES requirement_extractions(id) ON DELETE CASCADE,
    clause_id UUID NOT NULL REFERENCES clauses(id) ON DELETE CASCADE,
    mapping_type mapping_type_enum NOT NULL,
    confidence_score DECIMAL(3, 2),
    reasoning TEXT,
    is_applied BOOLEAN DEFAULT FALSE NOT NULL,
    applied_by UUID REFERENCES stakeholders(id),
    applied_at TIMESTAMP WITH TIME ZONE,
    metadata JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,

    CONSTRAINT req_clause_mappings_confidence_range CHECK (confidence_score IS NULL OR (confidence_score >= 0 AND confidence_score <= 1)),
    CONSTRAINT req_clause_mappings_unique UNIQUE (requirement_extraction_id, clause_id, mapping_type)
);

COMMENT ON TABLE requirement_clause_mappings IS 'Maps extracted requirements to recommended clauses';
COMMENT ON COLUMN requirement_clause_mappings.reasoning IS 'AI explanation for the mapping';

CREATE INDEX idx_req_clause_mappings_requirement ON requirement_clause_mappings(requirement_extraction_id);
CREATE INDEX idx_req_clause_mappings_clause ON requirement_clause_mappings(clause_id);
CREATE INDEX idx_req_clause_mappings_applied ON requirement_clause_mappings(is_applied);
CREATE INDEX idx_req_clause_mappings_confidence ON requirement_clause_mappings(confidence_score);

-- ----------------------------------------------------------------------------
-- AI Recommendations
-- ----------------------------------------------------------------------------
CREATE TABLE ai_recommendations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    contract_id UUID NOT NULL REFERENCES contracts(id) ON DELETE CASCADE,
    recommendation_type ai_recommendation_type_enum NOT NULL,
    clause_id UUID REFERENCES clauses(id),
    recommendation_text TEXT NOT NULL,
    reasoning TEXT NOT NULL,
    confidence_score DECIMAL(3, 2) NOT NULL,
    supporting_data JSONB DEFAULT '{}'::jsonb,
    status recommendation_status_enum DEFAULT 'PENDING' NOT NULL,
    acted_by UUID REFERENCES stakeholders(id),
    acted_at TIMESTAMP WITH TIME ZONE,
    metadata JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,

    CONSTRAINT ai_recs_confidence_range CHECK (confidence_score >= 0 AND confidence_score <= 1)
);

COMMENT ON TABLE ai_recommendations IS 'AI-generated recommendations for contracts';
COMMENT ON COLUMN ai_recommendations.supporting_data IS 'Evidence, references, similar contracts';
COMMENT ON COLUMN ai_recommendations.metadata IS 'AI model version, prompt context';

CREATE INDEX idx_ai_recs_contract ON ai_recommendations(contract_id, status);
CREATE INDEX idx_ai_recs_type ON ai_recommendations(recommendation_type);
CREATE INDEX idx_ai_recs_clause ON ai_recommendations(clause_id);
CREATE INDEX idx_ai_recs_confidence ON ai_recommendations(confidence_score);
CREATE INDEX idx_ai_recs_status ON ai_recommendations(status);

-- ============================================================================
-- DOCUMENT GENERATION TABLES
-- ============================================================================

-- ----------------------------------------------------------------------------
-- Generated Documents
-- ----------------------------------------------------------------------------
CREATE TABLE generated_documents (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    contract_id UUID NOT NULL REFERENCES contracts(id) ON DELETE CASCADE,
    contract_version_id UUID NOT NULL REFERENCES contract_versions(id),
    document_type generated_document_type_enum NOT NULL,
    filename VARCHAR(500) NOT NULL,
    file_path VARCHAR(1000) NOT NULL,
    file_size BIGINT NOT NULL,
    mime_type VARCHAR(100) NOT NULL,
    format VARCHAR(50) NOT NULL,
    generation_status generation_status_enum DEFAULT 'PENDING' NOT NULL,
    generation_error TEXT,
    is_change_tracked BOOLEAN DEFAULT FALSE NOT NULL,
    metadata JSONB DEFAULT '{}'::jsonb,
    generated_by UUID NOT NULL REFERENCES stakeholders(id),
    generated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    downloaded_count INTEGER DEFAULT 0 NOT NULL,
    deleted_at TIMESTAMP WITH TIME ZONE,

    CONSTRAINT generated_docs_size_positive CHECK (file_size > 0)
);

COMMENT ON TABLE generated_documents IS 'Generated output documents (Word, PDF, etc.)';
COMMENT ON COLUMN generated_documents.is_change_tracked IS 'Whether document includes change tracking';
COMMENT ON COLUMN generated_documents.metadata IS 'Generation parameters, template used, page count';

CREATE INDEX idx_generated_docs_contract ON generated_documents(contract_id, generated_at DESC);
CREATE INDEX idx_generated_docs_version ON generated_documents(contract_version_id);
CREATE INDEX idx_generated_docs_type ON generated_documents(document_type);
CREATE INDEX idx_generated_docs_status ON generated_documents(generation_status);

-- ============================================================================
-- NOTIFICATION & AUDIT TABLES
-- ============================================================================

-- ----------------------------------------------------------------------------
-- Notifications
-- ----------------------------------------------------------------------------
CREATE TABLE notifications (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    recipient_id UUID NOT NULL REFERENCES stakeholders(id) ON DELETE CASCADE,
    notification_type notification_type_enum NOT NULL,
    title VARCHAR(500) NOT NULL,
    message TEXT NOT NULL,
    related_entity_type VARCHAR(100),
    related_entity_id UUID,
    priority priority_enum DEFAULT 'MEDIUM' NOT NULL,
    is_read BOOLEAN DEFAULT FALSE NOT NULL,
    read_at TIMESTAMP WITH TIME ZONE,
    action_url VARCHAR(1000),
    metadata JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    expires_at TIMESTAMP WITH TIME ZONE
);

COMMENT ON TABLE notifications IS 'User notifications for assignments, reviews, mentions, etc.';
COMMENT ON COLUMN notifications.action_url IS 'Deep link to relevant page';

CREATE INDEX idx_notifications_recipient ON notifications(recipient_id, is_read, created_at DESC);
CREATE INDEX idx_notifications_type ON notifications(notification_type);
CREATE INDEX idx_notifications_unread ON notifications(recipient_id, is_read) WHERE is_read = FALSE;
CREATE INDEX idx_notifications_expires ON notifications(expires_at) WHERE expires_at IS NOT NULL;

-- ----------------------------------------------------------------------------
-- Audit Log
-- ----------------------------------------------------------------------------
CREATE TABLE audit_log (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    entity_type VARCHAR(100) NOT NULL,
    entity_id UUID NOT NULL,
    action VARCHAR(100) NOT NULL,
    actor_id UUID REFERENCES stakeholders(id),
    actor_type actor_type_enum NOT NULL,
    old_values JSONB,
    new_values JSONB,
    change_summary TEXT,
    ip_address INET,
    user_agent TEXT,
    metadata JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);

COMMENT ON TABLE audit_log IS 'Immutable audit trail of all system changes';
COMMENT ON COLUMN audit_log.actor_id IS 'NULL for system actions';

CREATE INDEX idx_audit_log_entity ON audit_log(entity_type, entity_id, created_at DESC);
CREATE INDEX idx_audit_log_actor ON audit_log(actor_id, created_at DESC);
CREATE INDEX idx_audit_log_action ON audit_log(action, created_at DESC);
CREATE INDEX idx_audit_log_created ON audit_log(created_at DESC);

-- Partition audit_log by month for performance
-- Note: Partitioning must be set up during initial deployment
-- See migration scripts for partitioning implementation

-- ============================================================================
-- TRIGGERS & FUNCTIONS
-- ============================================================================

-- ----------------------------------------------------------------------------
-- Function: Update updated_at timestamp
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION update_updated_at_column() IS 'Automatically update updated_at timestamp on UPDATE';

-- Apply to all tables with updated_at column
CREATE TRIGGER update_stakeholders_updated_at BEFORE UPDATE ON stakeholders
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_templates_updated_at BEFORE UPDATE ON templates
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_clauses_updated_at BEFORE UPDATE ON clauses
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_contracts_updated_at BEFORE UPDATE ON contracts
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_contract_clauses_updated_at BEFORE UPDATE ON contract_clauses
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_tdip_items_updated_at BEFORE UPDATE ON tdip_items
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_compliance_rules_updated_at BEFORE UPDATE ON compliance_rules
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_reviews_updated_at BEFORE UPDATE ON reviews
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_comments_updated_at BEFORE UPDATE ON comments
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_roles_updated_at BEFORE UPDATE ON roles
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ----------------------------------------------------------------------------
-- Function: Update full-text search vector for clauses
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION update_clause_search_vector()
RETURNS TRIGGER AS $$
BEGIN
    -- Get current version content if available
    IF NEW.current_version_id IS NOT NULL THEN
        NEW.search_vector := (
            SELECT to_tsvector('english', COALESCE(NEW.title, '') || ' ' || COALESCE(NEW.identifier, '') || ' ' || COALESCE(cv.content, ''))
            FROM clause_versions cv
            WHERE cv.id = NEW.current_version_id
        );
    ELSE
        NEW.search_vector := to_tsvector('english', COALESCE(NEW.title, '') || ' ' || COALESCE(NEW.identifier, ''));
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION update_clause_search_vector() IS 'Update full-text search vector for clause';

CREATE TRIGGER update_clauses_search_vector
BEFORE INSERT OR UPDATE ON clauses
FOR EACH ROW EXECUTE FUNCTION update_clause_search_vector();

-- ----------------------------------------------------------------------------
-- Function: Prevent circular clause dependencies
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION prevent_circular_dependencies()
RETURNS TRIGGER AS $$
BEGIN
    -- Check if adding this dependency would create a cycle
    -- This is a simplified check; production should use recursive CTE
    IF EXISTS (
        SELECT 1 FROM clause_dependencies
        WHERE source_clause_id = NEW.target_clause_id
        AND target_clause_id = NEW.source_clause_id
        AND dependency_type IN ('PREREQUISITE', 'CONDITIONAL')
    ) THEN
        RAISE EXCEPTION 'Circular dependency detected between clauses % and %', NEW.source_clause_id, NEW.target_clause_id;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION prevent_circular_dependencies() IS 'Prevent circular clause dependencies';

CREATE TRIGGER check_circular_dependencies
BEFORE INSERT OR UPDATE ON clause_dependencies
FOR EACH ROW EXECUTE FUNCTION prevent_circular_dependencies();

-- ----------------------------------------------------------------------------
-- Function: Log changes to audit_log
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION log_to_audit()
RETURNS TRIGGER AS $$
DECLARE
    actor_id_val UUID;
    actor_type_val actor_type_enum;
BEGIN
    -- Get current user context (simplified - in production, use session variables)
    actor_id_val := NULLIF(current_setting('app.current_user_id', TRUE), '')::UUID;
    actor_type_val := COALESCE(current_setting('app.actor_type', TRUE)::actor_type_enum, 'SYSTEM');

    IF TG_OP = 'DELETE' THEN
        INSERT INTO audit_log (entity_type, entity_id, action, actor_id, actor_type, old_values, change_summary)
        VALUES (TG_TABLE_NAME, OLD.id, 'DELETE', actor_id_val, actor_type_val, to_jsonb(OLD), 'Record deleted');
        RETURN OLD;
    ELSIF TG_OP = 'UPDATE' THEN
        INSERT INTO audit_log (entity_type, entity_id, action, actor_id, actor_type, old_values, new_values, change_summary)
        VALUES (TG_TABLE_NAME, NEW.id, 'UPDATE', actor_id_val, actor_type_val, to_jsonb(OLD), to_jsonb(NEW), 'Record updated');
        RETURN NEW;
    ELSIF TG_OP = 'INSERT' THEN
        INSERT INTO audit_log (entity_type, entity_id, action, actor_id, actor_type, new_values, change_summary)
        VALUES (TG_TABLE_NAME, NEW.id, 'INSERT', actor_id_val, actor_type_val, to_jsonb(NEW), 'Record created');
        RETURN NEW;
    END IF;
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION log_to_audit() IS 'Automatically log changes to audit_log table';

-- Apply audit logging to critical tables
CREATE TRIGGER audit_contracts AFTER INSERT OR UPDATE OR DELETE ON contracts
    FOR EACH ROW EXECUTE FUNCTION log_to_audit();

CREATE TRIGGER audit_contract_clauses AFTER INSERT OR UPDATE OR DELETE ON contract_clauses
    FOR EACH ROW EXECUTE FUNCTION log_to_audit();

CREATE TRIGGER audit_approvals AFTER INSERT ON approvals
    FOR EACH ROW EXECUTE FUNCTION log_to_audit();

-- ============================================================================
-- HELPER FUNCTIONS FOR QUERIES
-- ============================================================================

-- ----------------------------------------------------------------------------
-- Function: Get all transitive clause dependencies
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION get_clause_dependencies(
    p_clause_id UUID,
    p_max_depth INTEGER DEFAULT 10
)
RETURNS TABLE (
    clause_id UUID,
    identifier VARCHAR(50),
    title VARCHAR(500),
    dependency_type dependency_type_enum,
    depth INTEGER,
    path UUID[]
) AS $$
BEGIN
    RETURN QUERY
    WITH RECURSIVE dep_tree AS (
        -- Base case: direct dependencies
        SELECT
            cd.target_clause_id,
            c.identifier,
            c.title,
            cd.dependency_type,
            1 AS depth,
            ARRAY[cd.target_clause_id] AS path
        FROM clause_dependencies cd
        JOIN clauses c ON c.id = cd.target_clause_id
        WHERE cd.source_clause_id = p_clause_id
          AND cd.deleted_at IS NULL

        UNION

        -- Recursive case: transitive dependencies
        SELECT
            cd.target_clause_id,
            c.identifier,
            c.title,
            cd.dependency_type,
            dt.depth + 1,
            dt.path || cd.target_clause_id
        FROM clause_dependencies cd
        JOIN clauses c ON c.id = cd.target_clause_id
        JOIN dep_tree dt ON cd.source_clause_id = dt.clause_id
        WHERE NOT cd.target_clause_id = ANY(dt.path)  -- Prevent cycles
          AND dt.depth < p_max_depth
          AND cd.deleted_at IS NULL
    )
    SELECT DISTINCT * FROM dep_tree
    ORDER BY depth, identifier;
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION get_clause_dependencies(UUID, INTEGER) IS 'Get all transitive clause dependencies up to max depth';

-- ----------------------------------------------------------------------------
-- Function: Validate contract compliance
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION validate_contract_compliance(
    p_contract_id UUID
)
RETURNS UUID AS $$
DECLARE
    v_validation_run_id UUID;
    v_contract RECORD;
    v_rule RECORD;
BEGIN
    v_validation_run_id := uuid_generate_v4();

    -- Get contract details
    SELECT * INTO v_contract FROM contracts WHERE id = p_contract_id;

    -- Check all active compliance rules
    FOR v_rule IN
        SELECT * FROM compliance_rules
        WHERE is_active = TRUE
          AND deleted_at IS NULL
          AND (applicable_templates IS NULL OR v_contract.template_id::TEXT = ANY(applicable_templates))
    LOOP
        -- This is simplified - in production, implement full rule evaluation engine
        -- Rules would be evaluated based on rule_expression JSONB

        -- Example: Check threshold rules
        IF v_rule.rule_type = 'THRESHOLD' THEN
            -- Evaluate threshold conditions
            NULL; -- Placeholder for rule evaluation logic
        END IF;
    END LOOP;

    RETURN v_validation_run_id;
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION validate_contract_compliance(UUID) IS 'Run compliance validation for a contract and return validation_run_id';

-- ============================================================================
-- SEED DATA (System Roles)
-- ============================================================================

INSERT INTO roles (role_name, display_name, description, permissions, is_system_role) VALUES
('CONTRACT_MANAGER', 'Contract Manager', 'Primary contract owner with full editing rights',
 '["contracts.read", "contracts.write", "contracts.delete", "clauses.read", "clauses.apply", "reviews.request", "documents.upload"]'::jsonb, TRUE),

('COMMERCIAL_REVIEWER', 'Commercial Reviewer', 'Reviews contracts for CPR compliance',
 '["contracts.read", "clauses.read", "comments.write", "reviews.complete"]'::jsonb, TRUE),

('LEGAL_REVIEWER', 'Legal Reviewer', 'Reviews contracts for legal compliance',
 '["contracts.read", "clauses.read", "comments.write", "reviews.complete"]'::jsonb, TRUE),

('ENGINEER', 'Engineer', 'Reviews technical requirements and specifications',
 '["contracts.read", "clauses.read", "comments.write", "technical_sections.review"]'::jsonb, TRUE),

('ILSM', 'ILS Manager', 'Reviews sustainment and support requirements',
 '["contracts.read", "clauses.read", "comments.write", "ils_sections.review"]'::jsonb, TRUE),

('CAPABILITY_SPONSOR', 'Capability Sponsor', 'Senior stakeholder with approval authority',
 '["contracts.read", "clauses.read", "comments.write", "approvals.grant"]'::jsonb, TRUE),

('APPROVER', 'Approver', 'Final approval authority for contracts',
 '["contracts.read", "clauses.read", "approvals.grant", "approvals.reject"]'::jsonb, TRUE),

('VIEWER', 'Viewer', 'Read-only access to contracts',
 '["contracts.read", "clauses.read"]'::jsonb, TRUE);

-- ============================================================================
-- SEED DATA (TD/IP Categories)
-- ============================================================================

INSERT INTO tdip_categories (category_code, category_name, description, default_ownership, default_licensing_rights, display_order) VALUES
('5.2', 'Commercial Off-The-Shelf (COTS)',
 'Commercial off-the-shelf technical data and software. Contractor retains ownership, Commonwealth receives standard commercial license.',
 'CONTRACTOR', 'Standard commercial license with usage rights for Commonwealth purposes', 1),

('5.3', 'Military Off-The-Shelf (MOTS)',
 'Military off-the-shelf technical data and software developed for Defence purposes. Ownership varies, Commonwealth typically receives broader rights.',
 'CONTRACTOR', 'Military-grade licensing with maintenance and modification rights', 2),

('5.4', 'Modified Off-The-Shelf (Modified OTS)',
 'Modified off-the-shelf technical data and software. Mixed ownership model with Commonwealth rights to modifications.',
 'JOINT', 'Commonwealth owns modifications, contractor owns base product', 3),

('5.5', 'Highly Sensitive TD/Software',
 'Highly sensitive technical data and software with restricted access and export controls.',
 'CONTRACTOR', 'Highly restricted license with national security limitations', 4),

('5.6', 'Other TD/Software',
 'Other technical data and software not falling into categories 5.2-5.5. Negotiated ownership and rights.',
 'CONTRACTOR', 'Negotiated licensing terms defined in TDSR Schedule', 5),

('5.7', 'Contract Material',
 'Reports, studies, documentation, and deliverables created specifically for the contract.',
 'COMMONWEALTH', 'Full ownership and unrestricted rights to Commonwealth', 6);

-- ============================================================================
-- VIEWS (Optional - for common queries)
-- ============================================================================

-- ----------------------------------------------------------------------------
-- View: Active contracts with current template version
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW v_active_contracts AS
SELECT
    c.id,
    c.contract_number,
    c.project_name,
    c.project_number,
    c.status,
    c.classification_level,
    c.contract_value,
    t.name AS template_name,
    t.template_type,
    tv.version_number AS template_version,
    s.display_name AS created_by_name,
    c.created_at,
    c.updated_at
FROM contracts c
JOIN templates t ON t.id = c.template_id
JOIN template_versions tv ON tv.id = c.template_version_id
JOIN stakeholders s ON s.id = c.created_by
WHERE c.deleted_at IS NULL
  AND c.status NOT IN ('CANCELLED', 'COMPLETED');

COMMENT ON VIEW v_active_contracts IS 'Active contracts with template and creator information';

-- ----------------------------------------------------------------------------
-- View: Contract clause summary
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW v_contract_clause_summary AS
SELECT
    c.id AS contract_id,
    c.project_name,
    COUNT(cc.id) AS total_clauses,
    COUNT(cc.id) FILTER (WHERE cc.review_status = 'APPROVED') AS approved_clauses,
    COUNT(cc.id) FILTER (WHERE cc.review_status = 'PENDING') AS pending_clauses,
    COUNT(cc.id) FILTER (WHERE cc.is_customized = TRUE) AS customized_clauses
FROM contracts c
LEFT JOIN contract_clauses cc ON cc.contract_id = c.id AND cc.deleted_at IS NULL
WHERE c.deleted_at IS NULL
GROUP BY c.id, c.project_name;

COMMENT ON VIEW v_contract_clause_summary IS 'Summary statistics for clauses in each contract';

-- ============================================================================
-- ROW-LEVEL SECURITY (RLS) POLICIES
-- ============================================================================
-- Note: RLS policies should be implemented based on specific security requirements
-- Example policy for contracts based on classification and assignment:

/*
ALTER TABLE contracts ENABLE ROW LEVEL SECURITY;

CREATE POLICY contract_access_policy ON contracts
FOR SELECT
USING (
    classification_level <= (
        SELECT security_clearance::TEXT::classification_level_enum
        FROM stakeholders
        WHERE id = current_setting('app.current_user_id')::UUID
    )
    AND (
        created_by = current_setting('app.current_user_id')::UUID
        OR EXISTS (
            SELECT 1 FROM contract_stakeholders
            WHERE contract_id = contracts.id
            AND stakeholder_id = current_setting('app.current_user_id')::UUID
            AND is_active = TRUE
        )
    )
);
*/

-- ============================================================================
-- PERFORMANCE OPTIMIZATION NOTES
-- ============================================================================
-- 1. Consider partitioning audit_log by created_at (monthly partitions)
-- 2. Consider materialized views for reporting dashboards
-- 3. Implement connection pooling (pgbouncer) for production
-- 4. Configure PostgreSQL shared_buffers, work_mem based on server resources
-- 5. Regular VACUUM ANALYZE on high-write tables
-- 6. Monitor slow queries with pg_stat_statements extension

-- ============================================================================
-- SCHEMA VERSION
-- ============================================================================
CREATE TABLE schema_version (
    version VARCHAR(20) PRIMARY KEY,
    description TEXT,
    applied_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);

INSERT INTO schema_version (version, description) VALUES
('1.0.0', 'Initial ASDEFCON platform schema');

-- ============================================================================
-- END OF SCHEMA
-- ============================================================================
