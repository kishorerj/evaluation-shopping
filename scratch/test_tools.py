import json
from fk_agent_python.tools.discovery_tools import search_products, find_similar_products as find_similar_discovery, web_search
from fk_agent_python.tools.product_tools import get_location_based_details, get_general_product_details, get_product_specifications, resolve_product_id, web_product_lookup, find_similar_products as find_similar_product_details
from fk_agent_python.tools.personalization_tool import get_user_preferences

def test():
    print("Testing personalization tool...")
    res = get_user_preferences("user_123")
    print(res)
    
    print("\nTesting search_products...")
    res = search_products(["shirts"], "cotton shirts", 5, 1000, 5000, True)
    print(res)
    
    print("\nTesting find_similar_discovery...")
    res = find_similar_discovery(["SHOE_1"])
    print(res)
    
    print("\nTesting resolve_product_id...")
    res = resolve_product_id("Nike Pegasus")
    print(res)

if __name__ == "__main__":
    test()
