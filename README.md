# AI Restaurant Order Assistant

Python project jo Gemini LLM, Google GenAI embeddings, FAISS, SQLite, LangGraph aur LangSmith (tracing, guardrails, evaluation) use karta hai. Customer menu dekh sakta hai, food order kar sakta hai, order status check kar sakta hai aur restaurant policies puch sakta hai.

## Folder architecture

```text
restaurant_ai_agent/
├── main.py                 # app startup, process_question (guardrails + agent), terminal chat
├── config.py
├── .env.example
├── requirements.txt
├── guardrails.py           # input / output guardrails (LangSmith traceable)
├── evaluators.py           # LangSmith evaluators
├── create_dataset.py       # restaurant-support-tests dataset banata hai
├── run_evaluation.py       # dataset par agent ki evaluation chalata hai
├── test_guardrails.py      # guardrail quick test
├── database/
│   └── db.py               # SQLite schema, connection helper, sample menu
├── llm/
│   ├── gemini_client.py
│   └── embeddings.py
├── tools/
│   ├── customer_tools.py
│   ├── product_tools.py    # menu search / recommendations / dish details
│   ├── order_tools.py
│   ├── policy_tools.py
│   └── registry.py
├── rag/
│   ├── policy_rag.py       # restaurant policies ka FAISS index
│   └── product_rag.py      # menu items ka FAISS index
├── memory/
│   └── checkpointer.py
├── langgraph_agent/
│   └── agent.py            # StateGraph: agent -> tools -> agent
└── data/
    └── ecommerce.db        # pehli run par automatically create hoti hai
```

## 1. Virtual environment (Windows PowerShell)

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 2. API keys

`.env.example` ki copy bana kar file ka naam `.env` rakhein:

- `GOOGLE_API_KEY`: Google AI Studio se (zaroori)
- `GEMINI_MODEL`: chat model (optional)
- `LANGSMITH_API_KEY`, `LANGSMITH_TRACING=true`, `LANGSMITH_PROJECT`: LangSmith tracing ke liye (optional lekin recommended)

## 3. Run

Project root folder mein:

```powershell
python main.py
```

Pehli run par SQLite database, tables aur sample menu create honge. Agar purani `data/ecommerce.db` file (ecommerce products wali) majood ho to usay delete kar dein, warna purane products rahenge.

## 4. LangSmith evaluation

```powershell
python create_dataset.py     # ek dafa dataset banayein
python run_evaluation.py     # agent ki evaluation chalayein; results smith.langchain.com par dikhenge
python test_guardrails.py    # guardrail ka quick test
```

Guardrails har message se pehle input check karte hain (empty, bohot lamba message, prompt-injection patterns) aur jawab ke baad output check karte hain (API keys / passwords jaisi sensitive cheezein). Blocked messages `blocked: True` ke saath return hote hain.

## 5. Example prompts

```text
Show me vegetarian dishes
Recommend something spicy for dinner
Tell me about the Chicken Biryani
Do you have anything without nuts?
Add customer Ali with email ali@example.com and phone 123456789
Find customer Ali
Place an order for Ali: Beef Burger, quantity 2
Check order 1
Show Ali's orders
Update order 1 tracking to Out for Delivery
Cancel order 1
What is your refund policy?
Do you offer free delivery?
```

## Important design notes

- `database/db.py`: SQLite schema, connection helper aur sample menu. Table ka naam `products` menu items ke liye use hota hai.
- `rag/`: FAISS indexes restaurant policies aur menu items ke liye.
- `tools/`: customer, menu, order aur policy functions LangChain tools ke taur par.
- `memory/`: LangGraph `MemorySaver` `thread_id` ke hisaab se chat history rakhta hai, jo process chalne tak rehti hai.
- `langgraph_agent/`: StateGraph agent -> tools -> agent loop.
- `main.py`: `build_app()` agent banata hai, `process_question()` guardrails + agent + output check chalata hai.

### Memory limitation
`MemorySaver` sirf memory mein rakhta hai. App band hone par chat history khatam ho jati hai. Production ke liye SQLite ya kisi aur persistent LangGraph checkpointer ka use karein.

### Production notes
Yeh learning/demo project hai. Customer tools, order cancellation aur tracking updates kisi real user ko dene se pehle authentication aur authorization add karein. Koi bhi customer kisi aur ka order status update na kar sake. Payment processing, audit logs, input validation aur customer/order ownership checks production se pehle zaroori hain.

Sample menu, prices aur policies sirf demo ke liye hain. Apne restaurant ke asal data se replace karein (`database/db.py` aur `rag/policy_rag.py`).
