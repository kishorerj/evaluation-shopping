from typing import Dict, Any, List

def get_location_based_details(product_id: str, pincode: str, intent: str) -> Dict[str, Any]:
    """Fetch location-specific product information such as stock, delivery, checkout, exchange, and payments based on intent."""
    print(f"Tool: get_location_based_details called for product_id={product_id} with intent={intent}")
    result = {
        "status": "success",
        "message": "Information retrieved successfully",
        "listing_id": f"LST_{product_id}"
    }

    if not product_id:
        return {"status": "error", "message": "product_id is required"}
    if not pincode:
        return {"status": "error", "message": "pincode is required for location-based queries"}
    if not intent:
        return {"status": "error", "message": "intent is required"}

    try:
        if intent == "stock_availability":
            result["data"] = {"in_stock": True, "quantity_available": 5, "serviceable": True, "pincode": pincode}
        elif intent == "checkout":
            result["data"] = {"eligible_for_purchase": True, "max_quantity_per_order": 2, "cod_available": True}
        elif intent == "exchange":
            result["data"] = {"exchange_available": True, "max_exchange_value": 2000, "pickup_serviceable": True}
        elif intent == "delivery_sla":
            result["data"] = {"delivery_date": "Tomorrow, by 8 PM", "shipping_charges": 0, "fastest_delivery_date": "Today, by 11 PM (Express)"}
        elif intent == "payments":
            result["data"] = {"emi_available": True, "no_cost_emi_available": True, "emi_plans": ["3 months: ₹3000/mo", "6 months: ₹1500/mo"], "available_payment_methods": ["Credit Card", "Debit Card", "UPI", "COD"]}
        else:
            result = {"status": "error", "message": f"Unknown or invalid intent for this tool: {intent}"}
    except Exception as e:
        result = {"status": "error", "message": str(e)}

    return result

def get_general_product_details(product_id: str, intent: str) -> Dict[str, Any]:
    """Fetch general product information such as warranty, authenticity, offers, return policy, variants, and size/fit based on intent."""
    print(f"Tool: get_general_product_details called for product_id={product_id} with intent={intent}")
    result = {
        "status": "success",
        "message": "Information retrieved successfully",
        "listing_id": f"LST_{product_id}"
    }

    if not product_id:
        return {"status": "error", "message": "product_id is required"}
    if not intent:
        return {"status": "error", "message": "intent is required"}

    try:
        if intent == "warranty":
            result["data"] = {"coverage": "Manufacturer warranty covering manufacturing defects.", "service_type": "Brand Authorised Service Centre", "warranty_period": "1 Year"}
        elif intent == "authenticity":
            result["data"] = {"authentic": True, "f_assured": True, "seller_rating": "4.5/5", "quality_verification": "Passed 100+ point quality check"}
        elif intent == "offers":
            result["data"] = {"current_price": 8999, "mrp": 10999, "discount_percentage": 18, "bank_offers": ["10% off on HDFC Bank Cards", "5% Unlimited Cashback on Flipkart Axis Bank Credit Card"]}
        elif intent == "size_and_fit":
            result["data"] = {"size_chart_url": "https://example.com/size_chart", "available_sizes": ["7", "8", "9", "10"], "fit_recommendation": "Runs true to size. If between sizes, order the smaller size."}
        elif intent == "return_policy":
            result["data"] = {"return_allowed": True, "return_window_days": 10, "replacement_allowed": True, "policy_type": "Return or Replacement"}
        elif intent == "variants":
            result["data"] = {"colors": ["Black", "Navy Blue", "White"], "storage_options": [], "availability_by_variant": {"Black": "In Stock", "White": "Out of Stock"}}
        else:
            result = {"status": "error", "message": f"Unknown or invalid intent for this tool: {intent}"}
    except Exception as e:
        result = {"status": "error", "message": str(e)}

    return result

def get_product_specifications(product_id: str, query: str) -> Dict[str, Any]:
    """Fetch specific product specifications based on a free-text query."""
    print(f"Tool: get_product_specifications called for product_id={product_id} with query={query}")
    result = {
        "status": "success",
        "message": "Information retrieved successfully",
        "listing_id": f"LST_{product_id}"
    }

    if not product_id:
        return {"status": "error", "message": "product_id is required"}
    if not query:
        return {"status": "error", "message": "query is required for specifications intent"}

    result["data"] = {
        "query": query,
        "answer": f"This product features a premium lightweight design with enhanced durability. Specific answer for: {query}"
    }
    return result

def resolve_product_id(query: str) -> Dict[str, Any]:
    """Resolve product_id from a clear product name when ID is missing in context."""
    print(f"Tool: resolve_product_id called with query={query}")
    result = {}
    lower_query = query.lower() if query else ""

    if "pegasus" in lower_query or ("nike" in lower_query and "run" in lower_query):
        result["product_id"] = "SHOE_NIKE_RUN_1"
        result["normalized_name"] = "Nike Air Zoom Pegasus 40"
    elif "velocity" in lower_query or ("puma" in lower_query and "run" in lower_query):
        result["product_id"] = "SHOE_PUMA_RUN_1"
        result["normalized_name"] = "Puma Velocity Nitro 3"
    elif "dailyfit" in lower_query or ("reebok" in lower_query and "walk" in lower_query):
        result["product_id"] = "SHOE_REEBOK_WALK_1"
        result["normalized_name"] = "Reebok DailyFit DMX"
    elif "motiva" in lower_query:
        result["product_id"] = "SHOE_NIKE_WALK_1"
        result["normalized_name"] = "Nike Motiva"
    elif "deviate" in lower_query:
        result["product_id"] = "SHOE_PUMA_JOG_1"
        result["normalized_name"] = "Puma Deviate Nitro"
    elif "floatride" in lower_query:
        result["product_id"] = "SHOE_REEBOK_RUN_1"
        result["normalized_name"] = "Reebok Floatride Energy 5"
    elif "iphone" in lower_query:
        result["product_id"] = "P_APPLE_15"
        result["normalized_name"] = "Apple iPhone 15"
    else:
        result["product_id"] = "P_GENERIC_999"
        result["normalized_name"] = query

    result["listing_id"] = f"LST_{result['product_id']}"
    return result

def web_product_lookup(query: str) -> Dict[str, Any]:
    """Fill missing details or find real-time info by searching external sources."""
    print(f"Tool: web_product_lookup called with query={query}")
    return {
        "external_data": f"Real-time specs from manufacturer: The {query} supports fast charging and is IP68 rated."
    }

def find_similar_products(product_id: str) -> Dict[str, Any]:
    """Get similar products for a specific product_id to offer alternatives."""
    print(f"Tool: find_similar_products called for product_id={product_id}")
    similar = []

    if product_id and product_id.startswith("SHOE_"):
        similar.extend([
            {"product_id": "SHOE_NIKE_RUN_2", "listing_id": "LST_SHOE_NIKE_RUN_2", "name": "Nike Pegasus Trail 4"},
            {"product_id": "SHOE_PUMA_RUN_2", "listing_id": "LST_SHOE_PUMA_RUN_2", "name": "Puma Magnify Nitro 2"}
        ])
    else:
        similar.append({"product_id": "P_SIM_001", "listing_id": "LST_P_SIM_001", "name": "Alternative Premium Plus"})

    return {"similar_products": similar}
