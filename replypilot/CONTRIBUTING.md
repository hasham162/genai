# Contributing to ReplyPilot

## Code Standards

### Python Backend

**Style**: PEP 8 + Black
```bash
# Format code
black app/

# Check style
flake8 app/
```

**Conventions**:
- Type hints required for all functions
- Docstrings for all public classes/functions
- Async/await for I/O operations
- Error handling with try/except

**Example**:
```python
async def classify_intent(self, message: str) -> tuple[IntentEnum, float]:
    """
    Classify the intent of a customer message.
    
    Args:
        message: The customer message
        
    Returns:
        Tuple of (intent, confidence_score)
        
    Raises:
        ValueError: If message is empty
    """
    if not message:
        raise ValueError("Message cannot be empty")
    
    try:
        # Classification logic
        return intent, confidence
    except Exception as e:
        logger.error(f"Classification failed: {e}")
        raise
```

### React/TypeScript Frontend

**Style**: ESLint + Prettier
```bash
# Format code
npm run lint

# Type check
npm run type-check
```

**Conventions**:
- Functional components with hooks
- Props interface for each component
- Proper error handling
- Loading states for async operations

**Example**:
```typescript
interface ChatProps {
  conversationId: string;
  onSend: (message: string) => Promise<void>;
}

export default function Chat({ conversationId, onSend }: ChatProps) {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSend = async (message: string) => {
    try {
      setLoading(true);
      setError(null);
      await onSend(message);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    // JSX
  );
}
```

---

## Git Workflow

### Branching

- Main branch: `main` (always stable)
- Feature branches: `feature/phase-X-description`
- Bug fixes: `fix/issue-description`
- Docs: `docs/description`

**Example**:
```bash
git checkout -b feature/phase-4-intent-classification
git checkout -b fix/json-storage-bug
git checkout -b docs/api-reference
```

### Commits

**Format**: `[Phase N] Task - Brief description`

**Examples**:
```bash
git commit -m "[Phase 4] Intent classification - Implement LLMIntentClassifier"
git commit -m "[Phase 5] RAG - Add hybrid retrieval with BM25"
git commit -m "[Phase 2] Product - Add product CRUD endpoints"
```

**Guidelines**:
- Commit often (after small working changes)
- Keep commits focused (one feature per commit)
- Write clear commit messages
- Reference phase number

### Pull Requests

Before pushing:
1. Run tests/linting
2. Update documentation
3. Test changes locally
4. Create descriptive PR title

```bash
# Example PR title
[Phase 4] Implement Intent Classification with LLM

## Description
Implements LLMIntentClassifier using OpenAI API for intent detection
and slot extraction from customer messages.

## Changes
- Add LLMIntentClassifier class
- Design system prompt and JSON schema
- Add intent extraction logic
- Test on 25 test messages

## Metrics
- Intent Macro-F1: 0.87
- Slot Exact Match: 0.85
```

---

## Testing

### Backend Testing

```python
# tests/test_intent_classifier.py
import pytest
from app.ai.intent import LLMIntentClassifier

@pytest.mark.asyncio
async def test_classify_availability():
    classifier = LLMIntentClassifier()
    intent, conf = await classifier.classify(
        "bhai black wali shirt M available hai?"
    )
    assert intent == IntentEnum.AVAILABILITY
    assert conf >= 0.80

@pytest.mark.asyncio
async def test_classify_all_intents():
    """Test all 9 intent types"""
    # Test each intent
    pass
```

### Frontend Testing

```typescript
// src/__tests__/Chat.test.tsx
import { render, screen } from '@testing-library/react';
import Chat from '../pages/Chat';

test('renders chat input', () => {
  render(<Chat />);
  const input = screen.getByPlaceholderText('Type a customer message...');
  expect(input).toBeInTheDocument();
});

test('sends message on button click', async () => {
  // Test message sending
});
```

**Run tests**:
```bash
# Backend
pytest app/

# Frontend
npm test
```

---

## Documentation

### Code Comments

**When to comment**:
- Complex algorithms
- Unusual patterns
- Business logic
- LLM prompt design

**When NOT to comment**:
- Obvious code (don't state what code does)
- Self-documenting variable names

**Good examples**:
```python
# Bad
x = y + 1  # Add one to y

# Good
# LLM might confuse "black" color with "dark" tone
# so we normalize common color variations
color = normalize_color_names(color)
```

### Docstrings

All public functions and classes need docstrings:

```python
def calculate_delivery_fee(city: str) -> float:
    """
    Calculate delivery fee for a city.
    
    Args:
        city: City name (case-insensitive)
        
    Returns:
        Delivery fee in PKR
        
    Raises:
        ValueError: If city not in delivery coverage
        
    Example:
        >>> calculate_delivery_fee("Islamabad")
        200.0
    """
    pass
```

### README/Documentation

- Update README.md when adding features
- Document API endpoints with examples
- Document new configuration options
- Update ROADMAP.md with phase progress

---

## LLM Integration

### System Prompts

**Guidelines**:
- Clear, specific instructions
- JSON output schema when needed
- Few-shot examples
- Error handling instructions

**Template**:
```python
SYSTEM_PROMPT = """
You are ReplyPilot, an AI assistant for Pakistani online sellers.

Your task: Classify the intent of a customer message.

Instructions:
1. Analyze the customer message carefully
2. Return a JSON object with intent and confidence
3. If uncertain, return confidence < 0.5
4. Never make up products or prices

Output format:
{
  "intent": "availability|price|delivery|payment|order|complaint|refund|negotiation|other",
  "confidence": 0.0-1.0,
  "slots": {
    "product": "product name or null",
    "size": "size or null",
    "quantity": 1,
    "city": "city name or null",
    "color": "color or null"
  }
}
"""
```

### Error Handling

```python
async def call_llm(prompt: str) -> dict:
    """Call LLM with error handling."""
    try:
        response = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            json_schema=...
        )
        return json.loads(response.choices[0].message.content)
    except json.JSONDecodeError:
        logger.error("Invalid JSON from LLM")
        raise ValueError("Failed to parse LLM response")
    except openai.APIError as e:
        logger.error(f"OpenAI API error: {e}")
        raise
```

---

## Common Pitfalls

### ❌ Don't

- **Hardcode data**: Use config/environment variables
- **Skip error handling**: Always handle exceptions
- **Fabricate data**: If not found, return "not available"
- **Ignore edge cases**: Empty strings, None values, timeouts
- **Mix concerns**: Keep AI logic separate from storage
- **Ignore types**: Use TypeScript/type hints
- **Commit secrets**: Use .env files, never hardcode API keys

### ✅ Do

- **Validate input**: Check data before using it
- **Log errors**: Help future debugging
- **Write modular code**: Easy to test and replace
- **Document decisions**: Comment on why, not what
- **Test incrementally**: After each phase
- **Handle async properly**: Use async/await, not callbacks
- **Persist changes**: Always save to JSON files

---

## Performance Tips

### Python
- Use `async/await` for I/O
- Cache embeddings (don't re-embed)
- Batch LLM calls when possible
- Use list comprehensions over loops

### React
- Use `React.memo` for expensive components
- Lazy load pages with `React.lazy`
- Use `useCallback` for event handlers
- Avoid inline objects in props

---

## Debugging

### Backend
```python
# Add logging
import logging
logger = logging.getLogger(__name__)

logger.debug("Debug info")
logger.info("Important info")
logger.error("Error occurred")

# Use debugger
import pdb; pdb.set_trace()
```

### Frontend
```typescript
// Use browser DevTools
console.log("Debug:", variable);
console.error("Error:", error);
console.table(data);  // Pretty print tables

// Use debugger
debugger;  // Pauses execution
```

---

## Code Review Checklist

Before submitting PR:

- [ ] Code follows style guide
- [ ] All type hints present (Python)
- [ ] All types defined (TypeScript)
- [ ] Error handling added
- [ ] Tests written
- [ ] Documentation updated
- [ ] No hardcoded secrets
- [ ] No console.log/print left in code
- [ ] Tested locally
- [ ] Commit messages clear
- [ ] Related to exactly one phase/task

---

## Resources

- **Python Style**: https://pep8.org/
- **TypeScript**: https://www.typescriptlang.org/docs/
- **FastAPI**: https://fastapi.tiangolo.com/
- **React**: https://react.dev/
- **Git**: https://git-scm.com/book/en/v2

---

## Questions?

Refer to:
1. README.md - Project overview
2. ROADMAP.md - Phase details
3. Code comments - Implementation details
4. API docs - http://localhost:8000/docs

---

**Happy coding!** 🚀
