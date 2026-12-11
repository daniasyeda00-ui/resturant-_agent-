from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document

POLICY_TEXTS = [
    ("refunds", "Refund and Complaint Policy: If your food is missing, wrong, cold or damaged, contact us within 30 minutes of delivery. We will remake the item or refund it. Refunds are returned to the original payment method within 5 to 7 business days."),
    ("delivery", "Delivery Policy: Delivery usually takes 30-45 minutes. The delivery fee is $2. Orders above $25 get free delivery. Pickup orders are always free and are ready in about 15 minutes. Order tracking: customers receive a tracking link by SMS when the order leaves the kitchen."),
    ("allergies", "Allergy and Dietary Policy: Dishes are prepared in a shared kitchen, so cross-contact with nuts, gluten and dairy is possible. Tell our staff about any allergy before ordering. Vegetarian dishes are marked on the menu."),
    ("payment", "Payment Methods: We accept cash, debit cards, credit cards and mobile payment apps. Cash is accepted on delivery and at pickup."),
    ("cancellation", "Cancellation Policy: Orders can be cancelled any time before the kitchen starts preparing them. Once cooking has started, the order cannot be cancelled, but you can use the refund policy if there is a problem with it."),
    ("contact", "Restaurant Hours and Reservations: We are open daily from 11 AM to 11 PM. Reservations are required for parties of 6 or more. Phone: 1-800-555-0199. Email: hello@yourrestaurant.example."),
]

def build_policy_store(embeddings):
    docs = [Document(page_content=content, metadata={"topic": topic})
            for topic, content in POLICY_TEXTS]
    return FAISS.from_documents(docs, embeddings)
