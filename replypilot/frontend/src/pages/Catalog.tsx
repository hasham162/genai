import { useEffect, useState } from 'react';
import { productsAPI } from '../services/api';
import { Product } from '../types';
import { Plus, Edit, Trash2 } from 'lucide-react';

export default function Catalog() {
  const [products, setProducts] = useState<Product[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchProducts();
  }, []);

  const fetchProducts = async () => {
    try {
      const data = await productsAPI.getAll();
      setProducts(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load products');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="p-8 flex items-center justify-center h-full">
        <div className="text-center">
          <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500"></div>
          <p className="mt-4 text-gray-600">Loading catalog...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="p-8">
      <div className="flex justify-between items-center mb-8">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Product Catalog</h1>
          <p className="text-gray-600 mt-2">{products.length} products</p>
        </div>
        <button className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 flex items-center gap-2">
          <Plus size={18} />
          Add Product
        </button>
      </div>

      {error && (
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded mb-6">
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {products.map((product) => (
          <div key={product.id} className="bg-white border border-gray-200 rounded-lg overflow-hidden hover:shadow-lg transition-shadow">
            <div className="p-6">
              <h3 className="font-bold text-lg text-gray-900">{product.name}</h3>
              <p className="text-sm text-gray-600 mb-4">{product.category}</p>

              <div className="mb-4">
                <p className="text-2xl font-bold text-blue-600">PKR {product.price.toLocaleString()}</p>
              </div>

              {product.description && (
                <p className="text-sm text-gray-700 mb-4">{product.description}</p>
              )}

              <div className="mb-4 space-y-2">
                <p className="text-sm text-gray-600">
                  <strong>Sizes:</strong> {product.sizes.join(', ')}
                </p>
                <p className="text-sm text-gray-600">
                  <strong>Colors:</strong> {product.colors.join(', ')}
                </p>
              </div>

              <div className="mb-4 p-3 bg-gray-50 rounded">
                <p className="text-xs text-gray-600 font-medium mb-2">Stock by Size:</p>
                <div className="text-xs text-gray-700">
                  {Object.entries(product.stock_by_size).map(([size, stock]) => (
                    <p key={size}>{size}: {stock} units</p>
                  ))}
                </div>
              </div>

              <div className="flex gap-2">
                <button className="flex-1 px-3 py-2 bg-blue-100 text-blue-600 rounded hover:bg-blue-200 flex items-center justify-center gap-1">
                  <Edit size={16} />
                  <span>Edit</span>
                </button>
                <button className="px-3 py-2 bg-red-100 text-red-600 rounded hover:bg-red-200">
                  <Trash2 size={16} />
                </button>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
