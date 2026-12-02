"""Pydantic schemas for request/response validation."""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum


class IntentEnum(str, Enum):
    """Customer message intents."""
    PRICE = "price"
    AVAILABILITY = "availability"
    DELIVERY = "delivery"
    PAYMENT = "payment"
    ORDER = "order"
    COMPLAINT = "complaint"
    REFUND = "refund"
    NEGOTIATION = "negotiation"
    OTHER = "other"


class LanguageStyleEnum(str, Enum):
    """Language style of the customer message."""
    ROMAN_URDU = "roman_urdu"
    ROMAN_URDU_ENGLISH = "roman_urdu_english"
    ENGLISH = "english"
    MIXED = "mixed"


# --- Understanding Stage ---

class UnderstandingRequest(BaseModel):
    """Request to understand a customer message."""
    message: str = Field(..., description="Raw customer message")


class SlotExtraction(BaseModel):
    """Extracted slots from customer message."""
    product: Optional[str] = None
    size: Optional[str] = None
    quantity: Optional[int] = None
    city: Optional[str] = None
    color: Optional[str] = None


class UnderstandingResponse(BaseModel):
    """Response from understanding stage."""
    language_style: LanguageStyleEnum
    intent: IntentEnum
    slots: SlotExtraction
    original_message: str


# --- Chat/Reply Generation ---

class ChatRequest(BaseModel):
    """Request to generate a reply for a customer message."""
    message: str = Field(..., description="Customer message")
    conversation_id: Optional[str] = None


class RetrievedContent(BaseModel):
    """Retrieved content from RAG."""
    source_id: str
    source_type: str  # "product", "policy", "example"
    content: str
    relevance_score: float


class ToolResult(BaseModel):
    """Result from tool execution."""
    tool_name: str
    success: bool
    result: Any
    error: Optional[str] = None


class GeneratedResponse(BaseModel):
    """Generated AI response."""
    text: str
    language_style: LanguageStyleEnum


class VerificationResult(BaseModel):
    """Response verification result."""
    supported: bool
    confidence: float
    unsupported_claims: List[str]
    verified_facts: List[str]


class RiskAssessment(BaseModel):
    """Risk assessment result."""
    risk_level: str  # "low", "medium", "high"
    confidence: float
    should_escalate: bool
    reason: str


class DecisionEnum(str, Enum):
    """Final decision on how to handle the response."""
    AUTO_SEND = "auto_send"
    APPROVAL_REQUIRED = "approval_required"
    ESCALATED = "escalated"


class ChatResponse(BaseModel):
    """Full chat pipeline response."""
    conversation_id: str
    customer_message: str
    
    # Understanding
    intent: IntentEnum
    language_style: LanguageStyleEnum
    slots: SlotExtraction
    
    # Retrieval
    retrieved_content: List[RetrievedContent]
    
    # Tools
    tool_results: List[ToolResult]
    
    # Generation
    ai_draft: str
    ai_draft_language_style: LanguageStyleEnum
    
    # Verification
    verification: VerificationResult
    
    # Risk Assessment
    risk_assessment: RiskAssessment
    
    # Decision
    decision: DecisionEnum
    decision_reason: str
    
    # System Messages (for debugging/transparency)
    system_messages: List[str] = Field(default_factory=list, description="System warnings/info messages")


# --- Product Management ---

class ProductSize(BaseModel):
    """Product size information."""
    size: str
    stock: int


class Product(BaseModel):
    """Product catalog entry."""
    id: str
    name: str
    category: str
    description: Optional[str] = None
    price: float
    sizes: List[str]
    colors: List[str]
    stock_by_size: Dict[str, int]  # e.g., {"S": 5, "M": 7, "L": 2}
    stock_by_color: Dict[str, int]  # e.g., {"Black": 10, "White": 4}


class CreateProductRequest(BaseModel):
    """Request to create a new product."""
    name: str
    category: str
    description: Optional[str] = None
    price: float
    sizes: List[str]
    colors: List[str]
    stock_by_size: Dict[str, int]
    stock_by_color: Dict[str, int]


class UpdateProductRequest(BaseModel):
    """Request to update a product."""
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    sizes: Optional[List[str]] = None
    colors: Optional[List[str]] = None
    stock_by_size: Optional[Dict[str, int]] = None
    stock_by_color: Optional[Dict[str, int]] = None


# --- Policies ---

class DeliveryPolicy(BaseModel):
    """Delivery charge by city."""
    city: str
    charge: float
    days: int  # Estimated delivery days


class PolicyDocument(BaseModel):
    """Store policies."""
    payment_methods: List[str]  # e.g., ["COD", "Bank Transfer"]
    delivery_cities: List[DeliveryPolicy]
    return_policy: str
    refund_policy: str


class UpdatePoliciesRequest(BaseModel):
    """Request to update policies."""
    payment_methods: Optional[List[str]] = None
    delivery_cities: Optional[List[DeliveryPolicy]] = None
    return_policy: Optional[str] = None
    refund_policy: Optional[str] = None


# --- Conversations ---

class ConversationMessage(BaseModel):
    """Single message in a conversation."""
    role: str  # "customer" or "assistant"
    content: str
    timestamp: str


class ConversationStatus(str, Enum):
    """Conversation status."""
    ACTIVE = "active"
    AWAITING_APPROVAL = "awaiting_approval"
    ESCALATED = "escalated"
    RESOLVED = "resolved"


class Conversation(BaseModel):
    """Customer conversation record."""
    id: str
    customer_id: str
    messages: List[ConversationMessage]
    status: ConversationStatus
    latest_ai_decision: Optional[DecisionEnum] = None
    latest_ai_draft: Optional[str] = None
    seller_response: Optional[str] = None
    created_at: str
    updated_at: str


# --- Orders ---

class OrderStatus(str, Enum):
    """Order status."""
    PENDING_CONFIRMATION = "pending_confirmation"
    CONFIRMED = "confirmed"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


class Order(BaseModel):
    """Customer order."""
    id: str
    conversation_id: str
    product_id: str
    product_name: str
    size: str
    color: Optional[str] = None
    quantity: int
    city: str
    delivery_fee: float
    total: float
    status: OrderStatus
    created_at: str
    updated_at: str


class CreateOrderRequest(BaseModel):
    """Request to create an order."""
    product_id: str
    size: str
    color: Optional[str] = None
    quantity: int
    city: str


# --- Feedback ---

class Feedback(BaseModel):
    """Seller feedback on AI response."""
    id: str
    conversation_id: str
    customer_message: str
    ai_draft: str
    seller_response: str
    intent: IntentEnum
    correct: bool  # Did the seller approve or modify?
    created_at: str


# --- Dashboard ---

class DashboardMetrics(BaseModel):
    """Seller dashboard metrics."""
    total_conversations: int
    pending_approvals: int
    auto_sent_replies: int
    escalated_conversations: int
    total_orders: int
    recent_activity: List[Dict[str, Any]]


# --- Evaluation ---

class EvaluationMetrics(BaseModel):
    """Evaluation results."""
    intent_macro_f1: float
    slot_exact_match: float
    retrieval_recall_at_3: float
    grounding_percentage: float
    escalation_recall: float
    reply_quality_average: float
