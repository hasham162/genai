import { useEffect, useState } from 'react';
import { dashboardAPI } from '../services/api';
import { DashboardMetrics } from '../types';

export default function Dashboard() {
  const [metrics, setMetrics] = useState<DashboardMetrics | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchMetrics = async () => {
      try {
        const data = await dashboardAPI.getMetrics();
        setMetrics(data);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to load metrics');
      } finally {
        setLoading(false);
      }
    };

    fetchMetrics();
  }, []);

  if (loading) {
    return (
      <div className="p-8 flex items-center justify-center h-full">
        <div className="text-center">
          <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500"></div>
          <p className="mt-4 text-gray-600">Loading dashboard...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="p-8">
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded">
          Error: {error}
        </div>
      </div>
    );
  }

  if (!metrics) {
    return <div className="p-8">No data available</div>;
  }

  const cards = [
    {
      title: 'Total Conversations',
      value: metrics.total_conversations,
      color: 'blue',
      icon: '💬',
    },
    {
      title: 'Pending Approvals',
      value: metrics.pending_approvals,
      color: 'yellow',
      icon: '⏳',
    },
    {
      title: 'Auto-Sent Replies',
      value: metrics.auto_sent_replies,
      color: 'green',
      icon: '✅',
    },
    {
      title: 'Escalated',
      value: metrics.escalated_conversations,
      color: 'red',
      icon: '⚠️',
    },
    {
      title: 'Total Orders',
      value: metrics.total_orders,
      color: 'purple',
      icon: '🛒',
    },
  ];

  const colorClasses = {
    blue: 'bg-blue-50 border-blue-200',
    yellow: 'bg-yellow-50 border-yellow-200',
    green: 'bg-green-50 border-green-200',
    red: 'bg-red-50 border-red-200',
    purple: 'bg-purple-50 border-purple-200',
  };

  const textClasses = {
    blue: 'text-blue-700',
    yellow: 'text-yellow-700',
    green: 'text-green-700',
    red: 'text-red-700',
    purple: 'text-purple-700',
  };

  return (
    <div className="p-8">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-600 mt-2">AI-powered replies for your everyday customer chats</p>
      </div>

      {/* Metrics Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4 mb-8">
        {cards.map((card, index) => (
          <div
            key={index}
            className={`border rounded-lg p-6 ${colorClasses[card.color as keyof typeof colorClasses]}`}
          >
            <div className="flex items-start justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">{card.title}</p>
                <p className={`text-3xl font-bold mt-2 ${textClasses[card.color as keyof typeof textClasses]}`}>
                  {card.value}
                </p>
              </div>
              <span className="text-3xl">{card.icon}</span>
            </div>
          </div>
        ))}
      </div>

      {/* Welcome Section */}
      <div className="bg-white border border-gray-200 rounded-lg p-8">
        <h2 className="text-xl font-bold text-gray-900 mb-4">Welcome to ReplyPilot</h2>
        <div className="space-y-3 text-gray-600">
          <p>
            ReplyPilot is an AI-powered customer chat copilot designed for Pakistani online sellers. Here's how to get started:
          </p>
          <ol className="list-decimal list-inside space-y-2">
            <li><strong>Customer Chat:</strong> Try sending customer messages to see the AI pipeline in action</li>
            <li><strong>Catalog:</strong> Manage your products, prices, sizes, and stock</li>
            <li><strong>Policies:</strong> Configure delivery charges, payment methods, and return policies</li>
            <li><strong>Orders:</strong> Track all customer orders and their statuses</li>
            <li><strong>AI Metrics:</strong> View performance metrics for the AI system</li>
          </ol>
        </div>
      </div>

      {/* Features Section */}
      <div className="mt-8 grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-white border border-gray-200 rounded-lg p-6">
          <h3 className="font-bold text-gray-900 mb-2">🌐 Code-Mixed Understanding</h3>
          <p className="text-sm text-gray-600">
            Understands Roman Urdu, Urdu+English, and mixed language customer messages
          </p>
        </div>
        <div className="bg-white border border-gray-200 rounded-lg p-6">
          <h3 className="font-bold text-gray-900 mb-2">✅ Grounded Generation</h3>
          <p className="text-sm text-gray-600">
            All responses verified against your catalog and policies - no hallucinations
          </p>
        </div>
        <div className="bg-white border border-gray-200 rounded-lg p-6">
          <h3 className="font-bold text-gray-900 mb-2">🛡️ Smart Escalation</h3>
          <p className="text-sm text-gray-600">
            Automatically escalates complaints, refunds, and negotiation requests to you
          </p>
        </div>
      </div>
    </div>
  );
}
