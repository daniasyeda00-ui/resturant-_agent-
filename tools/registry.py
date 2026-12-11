from tools.customer_tools import (
    add_customer, find_customer, show_customers, update_customer, delete_customer
)
from tools.product_tools import make_product_tools
from tools.order_tools import (
    place_order, get_order_status, show_customer_orders,
    update_tracking_status, cancel_order
)
from tools.policy_tools import make_policy_tool

def build_tools(policy_store, product_store):
    return [
        add_customer, find_customer, show_customers, update_customer, delete_customer,
        *make_product_tools(product_store),
        place_order, get_order_status, show_customer_orders,
        update_tracking_status, cancel_order,
        make_policy_tool(policy_store),
    ]
