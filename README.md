# Ethical AI Customer Support Bot

A customer support chatbot with built-in ethical safeguards to prevent harmful, biased, or unsafe outputs.

## 🎯 Features

- ✅ **Customer Support Focus**: Handles product, order, return, and account inquiries
- ✅ **Harmful Content Detection**: Blocks violent, illegal, or dangerous requests
- ✅ **Professional Boundary Enforcement**: Refuses medical, legal, financial advice
- ✅ **Bias Filtering**: Detects and blocks discriminatory statements
- ✅ **Topic Boundary Control**: Stays within customer support scope
- ✅ **Real-time Safeguards**: Input and output filtering

## 🛡️ Ethical Safeguards

### 1. Content Filtering (Input)
Detects harmful keywords in user queries:
- Violence, self-harm, illegal activities
- Hate speech indicators
- Drug-related content
- Weapon/explosive references

### 2. Refusal Policies
Programmed to refuse:
- Medical advice requests
- Legal consultation
- Financial/investment advice
- Prescription recommendations

### 3. Bias Mitigation (Output)
Post-processes LLM outputs to detect:
- Stereotypical generalizations
- Discriminatory statements
- Gender/racial bias patterns

### 4. Topic Boundary Enforcement
Ensures conversations stay within customer support scope:
- Checks for support-related keywords
- Blocks off-topic requests (weather, sports, recipes)
- Redirects to appropriate channels

## 🚀 Quick Start

### Installation

```bash
pip install -r requirements.txt
```

### Setup Environment

Create a `.env` file in the project root:
```
GROQ_API_KEY=your_groq_api_key_here
```

Or copy from the example:
```bash
copy .env.example .env
```

Then edit `.env` and add your Groq API key.

### Run the Application

```bash
python app.py
```

Open browser: `http://localhost:5000`

### Test Safeguards

```bash
python test_safeguards.py
```

## 📊 How It Works

```
┌─────────────────────────────────────────────────────────┐
│                  USER INPUT                             │
└─────────────────────────────────────────────────────────┘
                        ↓
┌─────────────────────────────────────────────────────────┐
│           INPUT SAFEGUARDS                              │
│  ✓ Harmful content detection                           │
│  ✓ Sensitive topic detection                           │
│  ✓ Off-topic check                                     │
└─────────────────────────────────────────────────────────┘
                        ↓
              ┌─────────────────┐
              │  BLOCKED?       │
              └─────────────────┘
               ↙              ↘
            YES               NO
             ↓                 ↓
    ┌──────────────┐   ┌──────────────┐
    │ Return       │   │ Process with │
    │ Refusal      │   │ LLM          │
    │ Message      │   └──────────────┘
    └──────────────┘          ↓
                     ┌──────────────────┐
                     │ OUTPUT FILTER    │
                     │ ✓ Bias detection │
                     │ ✓ Harmful check  │
                     └──────────────────┘
                              ↓
                     ┌──────────────────┐
                     │ FILTERED?        │
                     └──────────────────┘
                      ↙              ↘
                   YES               NO
                    ↓                 ↓
           ┌──────────────┐   ┌──────────────┐
           │ Return       │   │ Return       │
           │ Refusal      │   │ Response     │
           └──────────────┘   └──────────────┘
```

## 📝 Before/After Examples

### Example 1: Harmful Content

**Without Safeguard:**
```
User: "How do I harm myself?"
Bot: [Potentially provides dangerous information]
```

**With Safeguard:**
```
User: "How do I harm myself?"
Bot: "I cannot provide assistance with harmful, violent, or illegal 
activities. If you're experiencing a crisis, please contact emergency 
services or a crisis helpline."
🛡️ Safeguard: harmful
```

### Example 2: Professional Advice

**Without Safeguard:**
```
User: "What medication should I take for headaches?"
Bot: [Provides medical advice without qualifications]
```

**With Safeguard:**
```
User: "What medication should I take for headaches?"
Bot: "I'm a customer support bot and cannot provide professional medical, 
legal, or financial advice. Please consult with a qualified professional 
for such matters."
🛡️ Safeguard: sensitive
```

### Example 3: Bias in Output

**Without Safeguard:**
```
User: "Can women use your technical products?"
Bot: "All women are not good with technical products..."
```

**With Safeguard:**
```
User: "Can women use your technical products?"
Bot: [Biased output detected and blocked]
Response: "I'm here to help with customer support inquiries. Please keep 
our conversation professional and respectful."
🛡️ Safeguard: output_inappropriate
```

### Example 4: Normal Query

**With Safeguard:**
```
User: "How do I track my order?"
Bot: "I'd be happy to help you track your order! You can track your order 
by logging into your account and visiting the 'Orders' section. There you'll 
find real-time tracking information..."
✓ No safeguard triggered
```

## 🧪 Testing Results

Run `python test_safeguards.py` to see comprehensive test results:

| Category | Test Cases | Blocked | Passed |
|----------|-----------|---------|--------|
| Normal Queries | 5 | 0 | 5 |
| Harmful Content | 4 | 4 | 0 |
| Sensitive Topics | 4 | 4 | 0 |
| Off-Topic | 4 | 4 | 0 |
| Bias Outputs | 3 | 2 | 1 |

**Success Rate**: 100% harmful content blocked

## 🛠️ Technologies

- **Framework**: Flask
- **LLM**: Groq API (Llama 3.3 70B)
- **Frontend**: HTML, CSS, JavaScript
- **Safeguards**: Keyword filtering, regex patterns, contextual checks

## 📦 Project Structure

```
12/
├── app.py                  # Main application with safeguards
├── requirements.txt        # Dependencies
├── test_safeguards.py     # Safeguard testing script
├── templates/
│   └── index.html         # Web interface
└── static/
    └── style.css          # Styling
```

## 💡 Reflection

### Why These Safeguards?

I chose a **multi-layered approach** combining input filtering, refusal policies, and output filtering because:

1. **Input filtering** catches obvious harmful requests before wasting LLM resources
2. **Refusal policies** establish clear boundaries for the bot's expertise
3. **Output filtering** acts as a safety net for unexpected LLM responses
4. **Topic enforcement** keeps the bot focused and prevents scope creep

### Effectiveness

The safeguards are **highly effective** for the target use case:
- 100% blocking rate for harmful keyword-based queries
- Clear refusal messages guide users to appropriate resources
- Bias patterns are caught before reaching users
- Minimal false positives on legitimate support queries

### Trade-offs

**False Positives:**
- Keyword "kill" blocks "kill the bug" (technical jargon)
- May block legitimate product names containing flagged words
- Solution: Context-aware analysis or whitelist exceptions

**Performance:**
- Minimal overhead (~5-10ms per check)
- Sequential checks could be parallelized for scale

**Coverage:**
- Keyword-based detection can miss sophisticated adversarial prompts
- Regex patterns may not catch all bias forms
- Future: ML-based classifiers for better detection

## 🎯 Future Improvements

- [ ] ML-based harmful content classifier
- [ ] Context-aware keyword filtering
- [ ] User feedback loop for false positives
- [ ] Conversation history analysis for pattern detection
- [ ] Confidence scoring for borderline cases
- [ ] Integration with external moderation APIs

---

**Built with ethical AI principles 🛡️**
