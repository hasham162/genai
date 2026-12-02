import axios from 'axios';
import { ChatResponse, Product, DashboardMetrics, EvaluationMetrics } from '../types';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const chatAPI = {
  // Send a message and get AI response
  sendMessage: async (message: string): Promise<ChatResponse> => {
    const response = await api.post('/chat', { message });
    return response.data;
  },

  // Approve the generated response
  approveResponse: async (conversationId: string, responseText: string) => {
    const response = await api.post('/chat/approve', null, {
      params: { conversation_id: conversationId, response_text: responseText },
    });
    return response.data;
  },

  // Edit the response
  editResponse: async (conversationId: string, editedResponse: string) => {
    const response = await api.post('/chat/edit', null, {
      params: { conversation_id: conversationId, edited_response: editedResponse },
    });
    return response.data;
  },

  // Escalate conversation
  escalateResponse: async (conversationId: string, reason: string = '') => {
    const response = await api.post('/chat/escalate', null, {
      params: { conversation_id: conversationId, reason },
    });
    return response.data;
  },
};

export const productsAPI = {
  // Get all products
  getAll: async (): Promise<Product[]> => {
    const response = await api.get('/products');
    return response.data;
  },

  // Get a single product
  getById: async (productId: string): Promise<Product> => {
    const response = await api.get(`/products/${productId}`);
    return response.data;
  },

  // Create a new product
  create: async (product: Omit<Product, 'id'>): Promise<Product> => {
    const response = await api.post('/products', product);
    return response.data;
  },

  // Update a product
  update: async (productId: string, updates: Partial<Product>): Promise<Product> => {
    const response = await api.put(`/products/${productId}`, updates);
    return response.data;
  },

  // Delete a product
  delete: async (productId: string) => {
    const response = await api.delete(`/products/${productId}`);
    return response.data;
  },
};

export const policiesAPI = {
  // Get policies
  get: async () => {
    const response = await api.get('/policies');
    return response.data;
  },

  // Update policies
  update: async (policies: any) => {
    const response = await api.put('/policies', policies);
    return response.data;
  },
};

export const conversationsAPI = {
  // Get all conversations
  getAll: async () => {
    const response = await api.get('/conversations');
    return response.data;
  },

  // Get a conversation
  getById: async (conversationId: string) => {
    const response = await api.get(`/conversations/${conversationId}`);
    return response.data;
  },

  // Get conversations by status
  getByStatus: async (status: string) => {
    const response = await api.get(`/conversations/status/${status}`);
    return response.data;
  },
};

export const ordersAPI = {
  // Get all orders
  getAll: async () => {
    const response = await api.get('/orders');
    return response.data;
  },

  // Get a single order
  getById: async (orderId: string) => {
    const response = await api.get(`/orders/${orderId}`);
    return response.data;
  },

  // Update order status
  updateStatus: async (orderId: string, status: string) => {
    const response = await api.put(`/orders/${orderId}/status`, null, {
      params: { status },
    });
    return response.data;
  },
};

export const dashboardAPI = {
  // Get dashboard metrics
  getMetrics: async (): Promise<DashboardMetrics> => {
    const response = await api.get('/dashboard/metrics');
    return response.data;
  },
};

export const evaluationAPI = {
  // Get evaluation metrics
  getMetrics: async (): Promise<EvaluationMetrics> => {
    const response = await api.get('/evaluation/metrics');
    return response.data;
  },

  // Run evaluation
  run: async () => {
    const response = await api.post('/evaluation/run');
    return response.data;
  },
};
