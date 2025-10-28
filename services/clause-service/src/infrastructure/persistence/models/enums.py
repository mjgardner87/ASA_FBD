"""
Enum types for SQLAlchemy models.

These enums correspond to PostgreSQL ENUM types defined in the DDL.
Using Python enums provides type safety and IDE support.
"""

import enum


class RiskProfile(str, enum.Enum):
    """Template risk profiles."""
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    STRATEGIC = "STRATEGIC"


class ClauseCategory(str, enum.Enum):
    """Clause categories."""
    MANDATORY = "MANDATORY"
    OPTIONAL = "OPTIONAL"
    PATTERN = "PATTERN"
    CLAUSEBANK = "CLAUSEBANK"


class ClauseType(str, enum.Enum):
    """Clause types."""
    GENERAL_CONDITIONS = "GENERAL_CONDITIONS"
    SPECIAL_CONDITIONS = "SPECIAL_CONDITIONS"
    STATEMENT_OF_WORK = "STATEMENT_OF_WORK"
    SCHEDULE = "SCHEDULE"
    ATTACHMENT = "ATTACHMENT"
    ANNEXURE = "ANNEXURE"


class DependencyType(str, enum.Enum):
    """Clause dependency types."""
    PREREQUISITE = "PREREQUISITE"
    MUTUALLY_EXCLUSIVE = "MUTUALLY_EXCLUSIVE"
    CONDITIONAL = "CONDITIONAL"
    REFERENCE = "REFERENCE"
    SUPERSEDES = "SUPERSEDES"


class DependencyStrength(str, enum.Enum):
    """Dependency strength."""
    REQUIRED = "REQUIRED"
    RECOMMENDED = "RECOMMENDED"
    OPTIONAL = "OPTIONAL"


class ClassificationLevel(str, enum.Enum):
    """Security classification levels."""
    OFFICIAL = "OFFICIAL"
    OFFICIAL_SENSITIVE = "OFFICIAL_SENSITIVE"
    PROTECTED = "PROTECTED"
    SECRET = "SECRET"
    TOP_SECRET = "TOP_SECRET"


class ContractStatus(str, enum.Enum):
    """Contract lifecycle status."""
    PLANNING = "PLANNING"
    REQUIREMENTS_ANALYSIS = "REQUIREMENTS_ANALYSIS"
    DRAFT_ASSEMBLY = "DRAFT_ASSEMBLY"
    INTERNAL_REVIEW = "INTERNAL_REVIEW"
    COMMERCIAL_REVIEW = "COMMERCIAL_REVIEW"
    LEGAL_REVIEW = "LEGAL_REVIEW"
    STAKEHOLDER_REVIEW = "STAKEHOLDER_REVIEW"
    FINALIZATION = "FINALIZATION"
    APPROVAL_WORKFLOW = "APPROVAL_WORKFLOW"
    APPROVED = "APPROVED"
    ACTIVE = "ACTIVE"
    AMENDMENT = "AMENDMENT"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"


class ReviewStatus(str, enum.Enum):
    """Review status for contract clauses."""
    PENDING = "PENDING"
    UNDER_REVIEW = "UNDER_REVIEW"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    MODIFIED = "MODIFIED"


class DocumentType(str, enum.Enum):
    """Contract document types."""
    FPS = "FPS"
    OCD = "OCD"
    TECHNICAL_SPEC = "TECHNICAL_SPEC"
    VV_FRAMEWORK = "VV_FRAMEWORK"
    ILS_REQUIREMENTS = "ILS_REQUIREMENTS"
    ASSURANCE_REQUIREMENTS = "ASSURANCE_REQUIREMENTS"
    OTHER = "OTHER"


class ProcessingStatus(str, enum.Enum):
    """Document processing status."""
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class TDIPItemType(str, enum.Enum):
    """TD/IP item types."""
    TECHNICAL_DATA = "TECHNICAL_DATA"
    SOFTWARE = "SOFTWARE"
    DOCUMENTATION = "DOCUMENTATION"
    OTHER = "OTHER"


class TDIPRestrictionType(str, enum.Enum):
    """TD/IP restriction types."""
    EXPORT_CONTROL = "EXPORT_CONTROL"
    USAGE_LIMITATION = "USAGE_LIMITATION"
    DISTRIBUTION = "DISTRIBUTION"
    MODIFICATION = "MODIFICATION"
    DISCLOSURE = "DISCLOSURE"
    TIME_LIMITATION = "TIME_LIMITATION"


class ComplianceRuleType(str, enum.Enum):
    """Compliance rule types."""
    THRESHOLD = "THRESHOLD"
    MANDATORY_CLAUSE = "MANDATORY_CLAUSE"
    POLICY_REQUIREMENT = "POLICY_REQUIREMENT"
    VALIDATION = "VALIDATION"
    PROHIBITED_ACTION = "PROHIBITED_ACTION"
    DOCUMENTATION = "DOCUMENTATION"


class Severity(str, enum.Enum):
    """Severity levels."""
    ERROR = "ERROR"
    WARNING = "WARNING"
    INFO = "INFO"
    SUCCESS = "SUCCESS"


class ReviewType(str, enum.Enum):
    """Review types."""
    INTERNAL = "INTERNAL"
    COMMERCIAL = "COMMERCIAL"
    LEGAL = "LEGAL"
    TECHNICAL = "TECHNICAL"
    ILS = "ILS"
    CAPABILITY_SPONSOR = "CAPABILITY_SPONSOR"
    APPROVAL = "APPROVAL"


class ReviewOutcome(str, enum.Enum):
    """Review outcomes."""
    APPROVED = "APPROVED"
    APPROVED_WITH_CHANGES = "APPROVED_WITH_CHANGES"
    REJECTED = "REJECTED"
    DEFERRED = "DEFERRED"


class Priority(str, enum.Enum):
    """Priority levels."""
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    URGENT = "URGENT"


class CommentType(str, enum.Enum):
    """Comment types."""
    GENERAL = "GENERAL"
    ISSUE = "ISSUE"
    SUGGESTION = "SUGGESTION"
    QUESTION = "QUESTION"
    APPROVAL = "APPROVAL"


class ApprovalStage(str, enum.Enum):
    """Approval stages."""
    INITIAL_DRAFT = "INITIAL_DRAFT"
    POST_COMMERCIAL_REVIEW = "POST_COMMERCIAL_REVIEW"
    POST_LEGAL_REVIEW = "POST_LEGAL_REVIEW"
    FINAL_APPROVAL = "FINAL_APPROVAL"
    VARIATION_APPROVAL = "VARIATION_APPROVAL"


class ApprovalDecision(str, enum.Enum):
    """Approval decisions."""
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    DEFERRED = "DEFERRED"


class RequirementType(str, enum.Enum):
    """Requirement types extracted from documents."""
    DELIVERABLE = "DELIVERABLE"
    MILESTONE = "MILESTONE"
    PERFORMANCE = "PERFORMANCE"
    TECHNICAL = "TECHNICAL"
    QUALITY = "QUALITY"
    SUSTAINMENT = "SUSTAINMENT"
    SECURITY = "SECURITY"
    OTHER = "OTHER"


class MappingType(str, enum.Enum):
    """Requirement to clause mapping types."""
    DIRECT = "DIRECT"
    INDIRECT = "INDIRECT"
    SUGGESTED = "SUGGESTED"
    ALTERNATIVE = "ALTERNATIVE"


class AIRecommendationType(str, enum.Enum):
    """AI recommendation types."""
    CLAUSE_INCLUSION = "CLAUSE_INCLUSION"
    CLAUSE_EXCLUSION = "CLAUSE_EXCLUSION"
    TEMPLATE_SELECTION = "TEMPLATE_SELECTION"
    DEPENDENCY_WARNING = "DEPENDENCY_WARNING"
    COMPLIANCE_ALERT = "COMPLIANCE_ALERT"
    PARAMETER_VALUE = "PARAMETER_VALUE"


class RecommendationStatus(str, enum.Enum):
    """AI recommendation status."""
    PENDING = "PENDING"
    ACCEPTED = "ACCEPTED"
    REJECTED = "REJECTED"
    MODIFIED = "MODIFIED"


class GeneratedDocumentType(str, enum.Enum):
    """Generated document types."""
    CONDITIONS_OF_TENDER = "CONDITIONS_OF_TENDER"
    CONDITIONS_OF_CONTRACT = "CONDITIONS_OF_CONTRACT"
    STATEMENT_OF_WORK = "STATEMENT_OF_WORK"
    TDSR_SCHEDULE = "TDSR_SCHEDULE"
    PRICING_WORKBOOK = "PRICING_WORKBOOK"
    FULL_CONTRACT_PACKAGE = "FULL_CONTRACT_PACKAGE"


class GenerationStatus(str, enum.Enum):
    """Document generation status."""
    PENDING = "PENDING"
    GENERATING = "GENERATING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class NotificationType(str, enum.Enum):
    """Notification types."""
    ASSIGNMENT = "ASSIGNMENT"
    REVIEW_REQUEST = "REVIEW_REQUEST"
    COMMENT_MENTION = "COMMENT_MENTION"
    APPROVAL_REQUIRED = "APPROVAL_REQUIRED"
    STATUS_CHANGE = "STATUS_CHANGE"
    DEADLINE_REMINDER = "DEADLINE_REMINDER"
    VALIDATION_ALERT = "VALIDATION_ALERT"
    SYSTEM = "SYSTEM"


class SecurityClearance(str, enum.Enum):
    """Australian government security clearance levels."""
    BASELINE = "BASELINE"
    NV1 = "NV1"
    NV2 = "NV2"
    PV = "PV"


class ParameterType(str, enum.Enum):
    """Clause parameter types."""
    TEXT = "TEXT"
    NUMBER = "NUMBER"
    DATE = "DATE"
    CURRENCY = "CURRENCY"
    SELECT = "SELECT"
    BOOLEAN = "BOOLEAN"


class ActorType(str, enum.Enum):
    """Actor types for audit log."""
    USER = "USER"
    SYSTEM = "SYSTEM"
    AI = "AI"


class ValidationType(str, enum.Enum):
    """Validation types."""
    COMPLIANCE_CHECK = "COMPLIANCE_CHECK"
    DEPENDENCY_CHECK = "DEPENDENCY_CHECK"
    COMPLETENESS_CHECK = "COMPLETENESS_CHECK"
    THRESHOLD_CHECK = "THRESHOLD_CHECK"
    CUSTOM = "CUSTOM"
