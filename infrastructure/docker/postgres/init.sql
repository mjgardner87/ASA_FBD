-- PostgreSQL initialization script for ASDEFCON platform
-- Creates schemas for each microservice

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create schemas for each service
CREATE SCHEMA IF NOT EXISTS document_schema;
CREATE SCHEMA IF NOT EXISTS clause_schema;
CREATE SCHEMA IF NOT EXISTS compliance_schema;
CREATE SCHEMA IF NOT EXISTS collaboration_schema;
CREATE SCHEMA IF NOT EXISTS export_schema;

-- Create tenants table (shared across services)
CREATE TABLE IF NOT EXISTS tenants (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name TEXT NOT NULL,
    slug TEXT UNIQUE NOT NULL,
    organization_type TEXT NOT NULL,
    max_users INTEGER NOT NULL DEFAULT 100,
    max_storage_gb INTEGER NOT NULL DEFAULT 1000,
    security_clearance TEXT NOT NULL,
    enabled BOOLEAN NOT NULL DEFAULT true,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Create index on tenant slug
CREATE INDEX IF NOT EXISTS idx_tenants_slug ON tenants(slug);

-- Grant permissions
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO asdefcon;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA document_schema TO asdefcon;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA clause_schema TO asdefcon;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA compliance_schema TO asdefcon;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA collaboration_schema TO asdefcon;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA export_schema TO asdefcon;

-- Insert sample tenant for development
INSERT INTO tenants (name, slug, organization_type, security_clearance)
VALUES ('Defence Development', 'defence-dev', 'DEVELOPMENT', 'OFFICIAL')
ON CONFLICT (slug) DO NOTHING;

-- Output success message
DO $$
BEGIN
    RAISE NOTICE 'ASDEFCON database initialized successfully';
    RAISE NOTICE 'Created schemas: document_schema, clause_schema, compliance_schema, collaboration_schema, export_schema';
    RAISE NOTICE 'Created sample tenant: defence-dev';
END $$;
