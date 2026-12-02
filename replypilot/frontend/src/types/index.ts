export type IntentType = 'price' | 'availability' | 'delivery' | 'payment' | 'order' | 'complaint' | 'refund' | 'negotiation' | 'other';

export type LanguageStyle = 'roman_urdu' | 'roman_urdu_english' | 'english' | 'mixed';

export type DecisionType = 'auto_send' | 'approval_required' | 'escalated';

export interface SlotExtraction {
  product?: string;
  size?: string;
  quantity?: number;
  city?: string;
  color?: string;
}

export interface RetrievedContent {
  source_id: string;
  source_type: string;
  content: string;
  relevance_score: number;
}

export interface ToolResult {
  tool_name: string;
  success: boolean;
  result: Record<string, unknown>;
  error?: string;
}

export interface VerificationResult {
  supported: boolean;
  confidence: number;
  unsupported_claims: string[];
  verified_facts: string[];
}

export interface RiskAssessment {
  risk_level: 'low' | 'medium' | 'high';
  confidence: number;
  should_escalate: boolean;
  reason: string;
}

export interface ChatResponse {
  conversation_id: string;
  customer_message: string;
  intent: IntentType;
  language_style: LanguageStyle;
  slots: SlotExtraction;
  retrieved_content: RetrievedContent[];
  tool_results: ToolResult[];
  ai_draft: string;
  ai_draft_language_style: LanguageStyle;
  verification: VerificationResult;
  risk_assessment: RiskAssessment;
  decision: DecisionType;
  decision_reason: string;
  system_messages?: string[];
}

export interface Product {
  id: string;
  name: string;
  category: string;
  description?: string;
  price: number;
  sizes: string[];
  colors: string[];
  stock_by_size: Record<string, number>;
  stock_by_color: Record<string, number>;
}

export interface DashboardMetrics {
  total_conversations: number;
  pending_approvals: number;
  auto_sent_replies: number;
  escalated_conversations: number;
  total_orders: number;
  recent_activity: Record<string, unknown>[];
}

export interface EvaluationMetrics {
  intent_macro_f1: number;
  slot_exact_match: number;
  retrieval_recall_at_3: number;
  grounding_percentage: number;
  escalation_recall: number;
  reply_quality_average: number;
}
