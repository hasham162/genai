import { useEffect, useState } from 'react';
import { evaluationAPI } from '../services/api';
import { EvaluationMetrics } from '../types';

export default function Evaluation() {
  const [metrics, setMetrics] = useState<EvaluationMetrics | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchMetrics();
  }, []);

  const fetchMetrics = async () => {
    try {
      const data = await evaluationAPI.getMetrics();
      setMetrics(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load metrics');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="p-8 flex items-center justify-center h-full">
        <div className="text-center">
          <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500"></div>
          <p className="mt-4 text-gray-600">Loading metrics...</p>
        </div>
      </div>
    );
  }

  if (!metrics) {
    return (
      <div className="p-8">
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded">
          No metrics available
        </div>
      </div>
    );
  }

  const metricCards = [
    {
      title: 'Intent Classification',
      subtitle: 'Macro-F1 Score',
      value: metrics.intent_macro_f1.toFixed(2),
      target: 0.85,
      unit: '',
    },
    {
      title: 'Slot Extraction',
      subtitle: 'Exact Match',
      value: metrics.slot_exact_match.toFixed(2),
      target: 0.80,
      unit: '',
    },
    {
      title: 'Retrieval Quality',
      subtitle: 'Recall@3',
      value: metrics.retrieval_recall_at_3.toFixed(2),
      target: 0.90,
      unit: '',
    },
    {
      title: 'Grounding',
      subtitle: 'No Hallucinations',
      value: metrics.grounding_percentage.toFixed(1),
      target: 95,
      unit: '%',
    },
    {
      title: 'Escalation',
      subtitle: 'Recall',
      value: metrics.escalation_recall.toFixed(1),
      target: 95,
      unit: '%',
    },
    {
      title: 'Reply Quality',
      subtitle: 'Average Rating',
      value: metrics.reply_quality_average.toFixed(1),
      target: 4.0,
      unit: '/5',
    },
  ];

  const getStatusColor = (value: number, target: number) => {
    if (value >= target) return 'bg-green-50 border-green-200 text-green-700';
    if (value >= target * 0.9) return 'bg-yellow-50 border-yellow-200 text-yellow-700';
    return 'bg-red-50 border-red-200 text-red-700';
  };

  return (
    <div className="p-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">AI Evaluation Metrics</h1>
        <p className="text-gray-600 mt-2">Performance evaluation on test dataset</p>
      </div>

      {error && (
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded mb-6">
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-8">
        {metricCards.map((card, index) => (
          <div
            key={index}
            className={`border rounded-lg p-6 ${getStatusColor(
              parseFloat(card.value),
              card.target
            )}`}
          >
            <p className="text-sm font-medium opacity-75">{card.title}</p>
            <p className="text-xs opacity-60 mt-1">{card.subtitle}</p>
            <div className="mt-3 flex items-baseline gap-1">
              <span className="text-3xl font-bold">{card.value}</span>
              <span className="text-sm opacity-75">{card.unit}</span>
            </div>
            <p className="text-xs opacity-60 mt-2">Target: {card.target}{card.unit}</p>
          </div>
        ))}
      </div>

      {/* Explanation */}
      <div className="bg-white border border-gray-200 rounded-lg p-6 space-y-4">
        <h2 className="font-bold text-lg text-gray-900">Metric Definitions</h2>
        
        <div className="space-y-3 text-sm">
          <div>
            <p className="font-medium text-gray-900">Intent Macro-F1</p>
            <p className="text-gray-600">Average F1 score across all intent categories</p>
          </div>

          <div>
            <p className="font-medium text-gray-900">Slot Exact Match</p>
            <p className="text-gray-600">Exact match accuracy for product, size, quantity, city extraction</p>
          </div>

          <div>
            <p className="font-medium text-gray-900">Retrieval Recall@3</p>
            <p className="text-gray-600">Percentage of relevant documents retrieved in top-3 results</p>
          </div>

          <div>
            <p className="font-medium text-gray-900">Grounding</p>
            <p className="text-gray-600">Percentage of responses with no fabricated prices, stock, or policies</p>
          </div>

          <div>
            <p className="font-medium text-gray-900">Escalation Recall</p>
            <p className="text-gray-600">Percentage of high-risk cases correctly escalated to seller</p>
          </div>

          <div>
            <p className="font-medium text-gray-900">Reply Quality</p>
            <p className="text-gray-600">Average human rating of response correctness and naturalness (1-5)</p>
          </div>
        </div>
      </div>
    </div>
  );
}
