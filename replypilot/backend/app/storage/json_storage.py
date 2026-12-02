"""JSON file storage layer for all persistent data."""

import json
import os
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime
import uuid


class JsonStorage:
    """Manages all JSON file operations for the application."""

    def __init__(self, data_dir: str = "data"):
        """Initialize storage with data directory."""
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)

        # Define file paths
        self.products_file = self.data_dir / "products.json"
        self.policies_file = self.data_dir / "policies.json"
        self.conversations_file = self.data_dir / "conversations.json"
        self.orders_file = self.data_dir / "orders.json"
        self.feedback_file = self.data_dir / "feedback.json"

        # Initialize files if they don't exist
        self._ensure_files_exist()

    def _ensure_files_exist(self):
        """Create data files with empty structures if they don't exist."""
        defaults = {
            self.products_file: [],
            self.policies_file: {
                "payment_methods": [],
                "delivery_cities": [],
                "return_policy": "",
                "refund_policy": "",
            },
            self.conversations_file: [],
            self.orders_file: [],
            self.feedback_file: [],
        }

        for file_path, default_content in defaults.items():
            if not file_path.exists():
                with open(file_path, "w", encoding="utf-8") as f:
                    json.dump(default_content, f, indent=2, ensure_ascii=False)

    def _read_json(self, file_path: Path) -> Any:
        """Read JSON file safely."""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return [] if file_path.name.endswith("_file") else {}

    def _write_json(self, file_path: Path, data: Any):
        """Write JSON file safely."""
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    # ===== PRODUCTS =====

    def read_products(self) -> List[Dict[str, Any]]:
        """Read all products."""
        return self._read_json(self.products_file)

    def write_products(self, products: List[Dict[str, Any]]):
        """Write all products."""
        self._write_json(self.products_file, products)

    def get_product(self, product_id: str) -> Optional[Dict[str, Any]]:
        """Get a single product by ID."""
        products = self.read_products()
        for product in products:
            if product.get("id") == product_id:
                return product
        return None

    def add_product(self, product: Dict[str, Any]):
        """Add a new product."""
        products = self.read_products()
        if not product.get("id"):
            product["id"] = f"PROD-{uuid.uuid4().hex[:8].upper()}"
        products.append(product)
        self.write_products(products)
        return product

    def update_product(self, product_id: str, updates: Dict[str, Any]):
        """Update a product."""
        products = self.read_products()
        for i, product in enumerate(products):
            if product.get("id") == product_id:
                products[i].update(updates)
                self.write_products(products)
                return products[i]
        return None

    def delete_product(self, product_id: str):
        """Delete a product."""
        products = self.read_products()
        products = [p for p in products if p.get("id") != product_id]
        self.write_products(products)

    # ===== POLICIES =====

    def read_policies(self) -> Dict[str, Any]:
        """Read store policies."""
        return self._read_json(self.policies_file)

    def write_policies(self, policies: Dict[str, Any]):
        """Write store policies."""
        self._write_json(self.policies_file, policies)

    def update_policies(self, updates: Dict[str, Any]):
        """Update specific policy fields."""
        policies = self.read_policies()
        policies.update(updates)
        self.write_policies(policies)
        return policies

    # ===== CONVERSATIONS =====

    def read_conversations(self) -> List[Dict[str, Any]]:
        """Read all conversations."""
        return self._read_json(self.conversations_file)

    def write_conversations(self, conversations: List[Dict[str, Any]]):
        """Write all conversations."""
        self._write_json(self.conversations_file, conversations)

    def get_conversation(self, conversation_id: str) -> Optional[Dict[str, Any]]:
        """Get a single conversation by ID."""
        conversations = self.read_conversations()
        for conv in conversations:
            if conv.get("id") == conversation_id:
                return conv
        return None

    def add_conversation(self, conversation: Dict[str, Any]) -> Dict[str, Any]:
        """Add a new conversation."""
        conversations = self.read_conversations()
        if not conversation.get("id"):
            conversation["id"] = f"CONV-{uuid.uuid4().hex[:8].upper()}"
        if not conversation.get("created_at"):
            conversation["created_at"] = datetime.utcnow().isoformat()
        conversation["updated_at"] = datetime.utcnow().isoformat()
        conversations.append(conversation)
        self.write_conversations(conversations)
        return conversation

    def update_conversation(
        self, conversation_id: str, updates: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """Update a conversation."""
        conversations = self.read_conversations()
        for i, conv in enumerate(conversations):
            if conv.get("id") == conversation_id:
                updates["updated_at"] = datetime.utcnow().isoformat()
                conversations[i].update(updates)
                self.write_conversations(conversations)
                return conversations[i]
        return None

    # ===== ORDERS =====

    def read_orders(self) -> List[Dict[str, Any]]:
        """Read all orders."""
        return self._read_json(self.orders_file)

    def write_orders(self, orders: List[Dict[str, Any]]):
        """Write all orders."""
        self._write_json(self.orders_file, orders)

    def get_order(self, order_id: str) -> Optional[Dict[str, Any]]:
        """Get a single order by ID."""
        orders = self.read_orders()
        for order in orders:
            if order.get("id") == order_id:
                return order
        return None

    def add_order(self, order: Dict[str, Any]) -> Dict[str, Any]:
        """Add a new order."""
        orders = self.read_orders()
        if not order.get("id"):
            order["id"] = f"ORD-{uuid.uuid4().hex[:8].upper()}"
        if not order.get("created_at"):
            order["created_at"] = datetime.utcnow().isoformat()
        order["updated_at"] = datetime.utcnow().isoformat()
        orders.append(order)
        self.write_orders(orders)
        return order

    def update_order(self, order_id: str, updates: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Update an order."""
        orders = self.read_orders()
        for i, order in enumerate(orders):
            if order.get("id") == order_id:
                updates["updated_at"] = datetime.utcnow().isoformat()
                orders[i].update(updates)
                self.write_orders(orders)
                return orders[i]
        return None

    # ===== FEEDBACK =====

    def read_feedback(self) -> List[Dict[str, Any]]:
        """Read all feedback entries."""
        return self._read_json(self.feedback_file)

    def write_feedback(self, feedback: List[Dict[str, Any]]):
        """Write all feedback entries."""
        self._write_json(self.feedback_file, feedback)

    def add_feedback(self, feedback: Dict[str, Any]) -> Dict[str, Any]:
        """Add a feedback entry."""
        feedback_list = self.read_feedback()
        if not feedback.get("id"):
            feedback["id"] = f"FB-{uuid.uuid4().hex[:8].upper()}"
        if not feedback.get("created_at"):
            feedback["created_at"] = datetime.utcnow().isoformat()
        feedback_list.append(feedback)
        self.write_feedback(feedback_list)
        return feedback

    # ===== UTILITY =====

    def search_conversations_by_status(self, status: str) -> List[Dict[str, Any]]:
        """Search conversations by status."""
        conversations = self.read_conversations()
        return [c for c in conversations if c.get("status") == status]

    def get_dashboard_metrics(self) -> Dict[str, Any]:
        """Get dashboard metrics."""
        conversations = self.read_conversations()
        orders = self.read_orders()

        return {
            "total_conversations": len(conversations),
            "pending_approvals": len(
                [c for c in conversations if c.get("status") == "awaiting_approval"]
            ),
            "auto_sent_replies": len(
                [c for c in conversations if c.get("status") == "resolved"]
            ),
            "escalated_conversations": len(
                [c for c in conversations if c.get("status") == "escalated"]
            ),
            "total_orders": len(orders),
        }
