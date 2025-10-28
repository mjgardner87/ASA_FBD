"""
SQLAlchemy models for the ASDEFCON Platform.

This package contains all database models following the schema design.
Models are organized by domain area for better maintainability.
"""

from .base import Base, BaseModel
from .mixins import TimestampMixin, SoftDeleteMixin, AuditMixin
from .enums import *
from .stakeholder import Stakeholder, Role, ContractStakeholder
from .template import Template, TemplateVersion, TemplateClause
from .clause import Clause, ClauseVersion, ClauseDependency, ClauseParameter
from .contract import Contract, ContractVersion, ContractClause, ContractDocument
from .tdip import TDIPCategory, TDIPItem, TDIPRestriction
from .compliance import ComplianceRule, ThresholdRule, ValidationResult
from .collaboration import Review, Comment, Approval, Notification
from .ai import RequirementExtraction, RequirementClauseMapping, AIRecommendation
from .document_generation import GeneratedDocument
from .audit import AuditLog

__all__ = [
    # Base
    "Base",
    "BaseModel",
    # Mixins
    "TimestampMixin",
    "SoftDeleteMixin",
    "AuditMixin",
    # Stakeholders
    "Stakeholder",
    "Role",
    "ContractStakeholder",
    # Templates
    "Template",
    "TemplateVersion",
    "TemplateClause",
    # Clauses
    "Clause",
    "ClauseVersion",
    "ClauseDependency",
    "ClauseParameter",
    # Contracts
    "Contract",
    "ContractVersion",
    "ContractClause",
    "ContractDocument",
    # TD/IP
    "TDIPCategory",
    "TDIPItem",
    "TDIPRestriction",
    # Compliance
    "ComplianceRule",
    "ThresholdRule",
    "ValidationResult",
    # Collaboration
    "Review",
    "Comment",
    "Approval",
    "Notification",
    # AI
    "RequirementExtraction",
    "RequirementClauseMapping",
    "AIRecommendation",
    # Document Generation
    "GeneratedDocument",
    # Audit
    "AuditLog",
]
