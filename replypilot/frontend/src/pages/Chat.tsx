import { useState } from 'react';
import { Send, Loader, AlertCircle } from 'lucide-react';
import { chatAPI } from '../services/api';
import { ChatResponse } from '../types';

export default function Chat() {
  const [message, setMessage] = useState('');
  const [response, setResponse] = useState<ChatResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [showApprovalSection, setShowApprovalSection] = useState(false);

  const handleSendMessage = async () => {
    if (!message.trim()) return;

    setLoading(true);
    setError(null);
    setResponse(null);
    setShowApprovalSection(false);

    try {
      const result = await chatAPI.sendMessage(message);
      setResponse(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to process message');
    } finally {
      setLoading(false);
    }
  };

  const handleApprove = async () => {
    if (!response) return;
    try {
      await chatAPI.approveResponse(response.conversation_id, response.ai_draft);
      setMessage('');
      setResponse(null);
      setShowApprovalSection(false);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to approve response');
    }
  };

  const handleEscalate = async () => {
    if (!response) return;
    try {
      await chatAPI.escalateResponse(response.conversation_id, `High risk: ${response.risk_assessment.reason}`);
      setMessage('');
      setResponse(null);
      setShowApprovalSection(false);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to escalate');
    }
  };

  const decisionColor = {
    auto_send: 'bg-green-50 border-green-200 text-green-700',
    approval_required: 'bg-yellow-50 border-yellow-200 text-yellow-700',
    escalated: 'bg-red-50 border-red-200 text-red-700',
  };

  return (
    <div className="p-8 max-w-4xl mx-auto">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Customer Chat Simulator</h1>
        <p className="text-gray-600 mt-2">Test the AI pipeline with realistic customer messages</p>
      </div>

      {/* Example Messages */}
      <div className="mb-6 bg-blue-50 border border-blue-200 rounded-lg p-4">
        <p className="text-sm font-medium text-blue-900 mb-2">Try these messages:</p>
        <div className="text-sm text-blue-800 space-y-1">
          <p>• "bhai black wali shirt M available hai?"</p>
          <p>• "2 black shirts M chahiye Islamabad mein"</p>
          <p>• "Islamabad delivery kitni hai?"</p>
          <p>• "2 le raha hun 50% discount krdo"</p>
        </div>
      </div>

      {/* Input Section */}
      <div className="mb-8">
        <div className="flex gap-2">
          <input
            type="text"
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && handleSendMessage()}
            placeholder="Type a customer message..."
            className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            disabled={loading}
          />
          <button
            onClick={handleSendMessage}
            disabled={loading || !message.trim()}
            className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-300 flex items-center gap-2"
          >
            {loading ? <Loader size={18} className="animate-spin" /> : <Send size={18} />}
            {!loading && 'Send'}
          </button>
        </div>
      </div>

      {/* Error */}
      {error && (
        <div className="mb-6 bg-red-50 border border-red-200 rounded-lg p-4 flex gap-2">
          <AlertCircle size={20} className="text-red-600 flex-shrink-0 mt-0.5" />
          <p className="text-red-700">{error}</p>
        </div>
      )}

      {/* Response Sections */}
      {response && (
        <div className="space-y-4">
          {/* System Messages - FIRST, AT TOP */}
          {response.system_messages && response.system_messages.length > 0 && (
            <div className="bg-yellow-50 border-2 border-yellow-400 rounded-lg p-4">
              <h2 className="font-bold text-yellow-900 mb-2 text-lg">⚠️ SYSTEM MESSAGES</h2>
              <div className="space-y-1">
                {response.system_messages.map((msg, idx) => (
                  <p key={idx} className="text-sm text-yellow-800 font-medium">{msg}</p>
                ))}
              </div>
            </div>
          )}

          {/* Customer Message */}
          <div className="bg-white border border-gray-200 rounded-lg p-6">
            <h2 className="font-bold text-gray-900 mb-2">👤 Customer Message</h2>
            <p className="text-gray-700 italic">"{response.customer_message}"</p>
          </div>

          {/* Understanding */}
          <div className="bg-white border border-gray-200 rounded-lg p-6">
            <h2 className="font-bold text-gray-900 mb-4">🧠 Understanding</h2>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <p className="text-sm text-gray-600">Intent</p>
                <p className="font-medium text-gray-900">{response.intent}</p>
              </div>
              <div>
                <p className="text-sm text-gray-600">Language</p>
                <p className="font-medium text-gray-900">{response.language_style}</p>
              </div>
              {response.slots.product && (
                <div>
                  <p className="text-sm text-gray-600">Product</p>
                  <p className="font-medium text-gray-900">{response.slots.product}</p>
                </div>
              )}
              {response.slots.size && (
                <div>
                  <p className="text-sm text-gray-600">Size</p>
                  <p className="font-medium text-gray-900">{response.slots.size}</p>
                </div>
              )}
              {response.slots.quantity && (
                <div>
                  <p className="text-sm text-gray-600">Quantity</p>
                  <p className="font-medium text-gray-900">{response.slots.quantity}</p>
                </div>
              )}
              {response.slots.city && (
                <div>
                  <p className="text-sm text-gray-600">City</p>
                  <p className="font-medium text-gray-900">{response.slots.city}</p>
                </div>
              )}
            </div>
          </div>

          {/* Retrieved Information */}
          {response.retrieved_content.length > 0 && (
            <div className="bg-white border border-gray-200 rounded-lg p-6">
              <h2 className="font-bold text-gray-900 mb-4">📚 Retrieved Information</h2>
              <div className="space-y-2">
                {response.retrieved_content.map((content, idx) => (
                  <div key={idx} className="p-3 bg-gray-50 rounded">
                    <p className="text-sm text-gray-600">
                      <strong>{content.source_type}</strong> (relevance: {(content.relevance_score * 100).toFixed(0)}%)
                    </p>
                    <p className="text-sm text-gray-700 mt-1">{content.content}</p>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Tool Results */}
          {response.tool_results.length > 0 && (
            <div className="bg-white border border-gray-200 rounded-lg p-6">
              <h2 className="font-bold text-gray-900 mb-4">🔧 Tool Results</h2>
              <div className="space-y-2">
                {response.tool_results.map((result, idx) => (
                  <div key={idx} className="p-3 bg-gray-50 rounded">
                    <p className="text-sm font-medium text-gray-900">{result.tool_name}</p>
                    <p className="text-sm text-gray-700 mt-1">
                      {result.success ? '✅' : '❌'} {JSON.stringify(result.result)}
                    </p>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* AI Draft */}
          <div className="bg-white border border-gray-200 rounded-lg p-6">
            <h2 className="font-bold text-gray-900 mb-2">✍️ AI Draft</h2>
            <p className="text-gray-700 italic">"{response.ai_draft}"</p>
          </div>

          {/* Verification */}
          <div className="bg-white border border-gray-200 rounded-lg p-6">
            <h2 className="font-bold text-gray-900 mb-4">✔️ Verification</h2>
            <div className="space-y-2">
              <div className="flex items-center gap-2">
                <span>{response.verification.supported ? '✅' : '❌'}</span>
                <span className="text-gray-700">
                  {response.verification.supported ? 'Supported' : 'Contains unsupported claims'}
                </span>
              </div>
              <div>
                <p className="text-sm text-gray-600">Confidence: <strong>{(response.verification.confidence * 100).toFixed(0)}%</strong></p>
              </div>
              {response.verification.unsupported_claims.length > 0 && (
                <div>
                  <p className="text-sm text-red-600">Unsupported claims:</p>
                  <ul className="text-sm text-red-500 list-disc list-inside">
                    {response.verification.unsupported_claims.map((claim, idx) => (
                      <li key={idx}>{claim}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          </div>

          {/* Decision */}
          <div className={`border rounded-lg p-6 ${decisionColor[response.decision as keyof typeof decisionColor]}`}>
            <h2 className="font-bold mb-2">📌 Decision</h2>
            <div className="space-y-2">
              <p className="font-medium uppercase">{response.decision.replace('_', ' ')}</p>
              <p className="text-sm">{response.decision_reason}</p>
              <p className="text-sm">Risk Level: <strong>{response.risk_assessment.risk_level.toUpperCase()}</strong></p>
            </div>
          </div>

          {/* Action Buttons */}
          {!showApprovalSection ? (
            <div className="flex gap-2">
              {response.decision === 'approval_required' && (
                <button
                  onClick={() => setShowApprovalSection(true)}
                  className="flex-1 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
                >
                  ✅ Approve & Send
                </button>
              )}
              <button
                onClick={handleEscalate}
                className="flex-1 px-4 py-2 bg-orange-600 text-white rounded-lg hover:bg-orange-700"
              >
                ⚠️ Escalate
              </button>
            </div>
          ) : (
            <div className="bg-white border border-gray-200 rounded-lg p-6">
              <p className="font-medium text-gray-900 mb-3">Send this response?</p>
              <div className="bg-gray-50 p-3 rounded mb-4 text-gray-700">
                "{response.ai_draft}"
              </div>
              <div className="flex gap-2">
                <button
                  onClick={handleApprove}
                  className="flex-1 px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700"
                >
                  ✅ Confirm Send
                </button>
                <button
                  onClick={() => setShowApprovalSection(false)}
                  className="flex-1 px-4 py-2 bg-gray-300 text-gray-900 rounded-lg hover:bg-gray-400"
                >
                  Cancel
                </button>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
