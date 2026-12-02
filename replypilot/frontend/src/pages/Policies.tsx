export default function Policies() {
  return (
    <div className="p-8 max-w-4xl">
      <h1 className="text-3xl font-bold text-gray-900 mb-8">Store Policies</h1>

      <div className="bg-blue-50 border border-blue-200 text-blue-700 px-4 py-3 rounded mb-8">
        <p className="text-sm">Coming soon: Edit store policies directly from the console</p>
      </div>

      <div className="space-y-6">
        <div className="bg-white border border-gray-200 rounded-lg p-6">
          <h2 className="font-bold text-lg text-gray-900 mb-4">Delivery Charges</h2>
          <div className="space-y-2 text-sm">
            <p>Islamabad/Rawalpindi: <strong>PKR 200</strong></p>
            <p>Lahore: <strong>PKR 250</strong></p>
            <p>Karachi: <strong>PKR 300</strong></p>
            <p>Peshawar: <strong>PKR 350</strong></p>
            <p>Quetta: <strong>PKR 400</strong></p>
          </div>
        </div>

        <div className="bg-white border border-gray-200 rounded-lg p-6">
          <h2 className="font-bold text-lg text-gray-900 mb-4">Payment Methods</h2>
          <ul className="list-disc list-inside text-sm space-y-1">
            <li>Cash on Delivery (COD)</li>
            <li>Bank Transfer</li>
            <li>Jazz Cash</li>
            <li>EasyPaisa</li>
          </ul>
        </div>

        <div className="bg-white border border-gray-200 rounded-lg p-6">
          <h2 className="font-bold text-lg text-gray-900 mb-4">Return Policy</h2>
          <p className="text-sm text-gray-700">
            7 days return policy for eligible items. Sale items and customized products are non-returnable. Item must be unused and in original condition with packaging.
          </p>
        </div>

        <div className="bg-white border border-gray-200 rounded-lg p-6">
          <h2 className="font-bold text-lg text-gray-900 mb-4">Refund Policy</h2>
          <p className="text-sm text-gray-700">
            Refunds will be processed within 5-7 business days after receiving the item back. Refund will be credited to the original payment method.
          </p>
        </div>
      </div>
    </div>
  );
}
